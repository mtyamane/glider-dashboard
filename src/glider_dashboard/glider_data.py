"""Load Slocum glider real-time files (.sbd / .tbd) as xarray Datasets.

NOTE: This module only serves data.

Example:
    ::

        from glider_data import load_glider
        data = load_glider("data", start="2025-04-17 18:00")

        data.eng      # flight-computer variables (m_battery, m_depth, m_gps_lat, ...)
        data.sci      # science-computer variables, QC'd, plus "salinity" and "sigma0",
                      #   with a "depth" coordinate
        data.get("m_battery")     # one variable, from whichever dataset holds it
        data.latest_dive(end)     # (start, end) of the last complete science profile before `end`
        data.dives()              # every science profile: DataFrame of start, end
        data.missions             # when each mission started: DataFrame of start, mission
        data.echo                 # echosounder Sv by ping and range bin (None without echogram files)
        data.window(start, end)   # the same data cut to a time window

Attributes:
    MAX_DEPTH_GAP (pandas.Timedelta): Longest gap between m_depth samples that
        is filled by interpolation; longer gaps (e.g. at the surface) get NaN
        depths.
    DIVE_GAP (pandas.Timedelta): A gap longer than this between science
        samples with a depth starts a new dive.
    ECHOGRAM_PATTERN (str): File names of the echogram netCDF files
        (``*_echogram.nc``), searched for anywhere under the data folder.
"""
import logging
from dataclasses import dataclass
from pathlib import Path

import dbdreader
import gsw
import netCDF4
import numpy as np
import pandas as pd
import xarray as xr

logging.getLogger("dbdreader").setLevel(logging.ERROR)   # missing-sensor warnings are normal

MAX_DEPTH_GAP = pd.Timedelta("2min")
DIVE_GAP = pd.Timedelta("10min")
ECHOGRAM_PATTERN = "*_echogram.nc"     # e.g. data/netcdf/unit_1151_..._rt_echogram.nc

@dataclass
class GliderData:
    """The data from one glider deployment, as returned by ``load_glider``.

    Attributes:
        eng (xarray.Dataset): Flight-computer variables on the flight
            computer's clock, with a "depth" coordinate.
        sci (xarray.Dataset): Science-computer variables on the science
            computer's clock: QC'd CTD and oxygen, plus "salinity" and
            "sigma0", with a "depth" coordinate.
        glider (str): The glider's name
        start_time (pandas.Timestamp): First flight-computer time between
            ``start`` and ``end``. ``window`` doesn't change it.
        last_time (pandas.Timestamp): Last flight-computer time between
            ``start`` and ``end``. ``window`` doesn't change it.
        missions (pandas.DataFrame): When each mission started, with columns
            "start" and "mission".
        echo (xarray.Dataset or None): Echosounder data with dimensions
            "time" (one per ping) and "bin" (range bin, 0 nearest the
            glider): "sv" (volume backscattering strength, dB) and "depth"
            (depth of each bin, m). None if there are no echogram files.
    """

    eng: xr.Dataset      # flight computer, on its own clock
    sci: xr.Dataset      # science computer: QC'd CTD and oxygen, on its own clock
    glider: str          # e.g. "unit_1151"
    start_time: pd.Timestamp = None
    last_time: pd.Timestamp = None
    missions: pd.DataFrame = None    # when each mission started: columns "start", "mission"
    echo: xr.Dataset = None          # echosounder Sv by ping ("time") and range bin ("bin")

    def window(self, start=None, end=None):
        """Cut the data to a time window.

        Args:
            start (str or pandas.Timestamp, optional): Start of the window.
                None means from the beginning.
            end (str or pandas.Timestamp, optional): End of the window
                (included). None means to the end.

        Returns:
            GliderData: A new GliderData with ``eng`` and ``sci`` cut to the
            window. The other attributes are unchanged.
        """
        echo = None if self.echo is None else self.echo.sel(time=slice(start, end))
        return GliderData(self.eng.sel(time=slice(start, end)),
                          self.sci.sel(time=slice(start, end)), self.glider, self.start_time, self.last_time,
                          self.missions, echo)

    def get(self, name):
        """Get one variable from whichever dataset holds it.

        Args:
            name (str): The variable's original name, e.g. "m_battery".

        Returns:
            xarray.DataArray: The variable from ``sci`` if it is there,
            otherwise from ``eng``.

        Raises:
            KeyError: If neither dataset has the variable.
        """
        return self.sci[name] if name in self.sci else self.eng[name]

    def dives(self):
        """Find every science profile (dive or climb).

        Profiles are runs of science samples with a depth; a gap of more than
        DIVE_GAP between samples starts a new one.

        Returns:
            pandas.DataFrame: One row per profile, with columns "start" and
            "end" (times). Empty if no science sample has a depth.
        """
        t = self.sci.time.where(self.sci.depth.notnull(), drop=True).values
        if t.size == 0:
            return pd.DataFrame({"start": pd.to_datetime([]), "end": pd.to_datetime([])})
        breaks = np.where(np.diff(t) > np.timedelta64(DIVE_GAP))[0]
        return pd.DataFrame({"start": t[np.r_[0, breaks + 1]], "end": t[np.r_[breaks, t.size - 1]]})

    def latest_dive(self, end=None):
        """Find the last complete science profile that finished by ``end``.

        Args:
            end (str or pandas.Timestamp, optional): Latest time the profile
                may finish. None means the last profile in the data.

        Returns:
            tuple of pandas.Timestamp or None: The profile's (start, end)
            times, or None if no profile finished by ``end``.
        """
        dives = self.dives()
        if end is not None:
            dives = dives[dives.end <= pd.Timestamp(end)]
        if dives.empty:
            return None
        return dives.start.iloc[-1], dives.end.iloc[-1]


def load_glider(data_dir, start=None, end=None):
    """Read every non-empty .sbd/.tbd file under a folder.

    Files are found in ``data_dir`` and all its subfolders. The decoding
    (cache) files must be in ``data_dir/cache``. Science data are QC'd and
    get salinity and sigma0; both datasets get a "depth" coordinate from
    m_depth. Echogram netCDF files (``*_echogram.nc``), if there are any,
    are read into ``echo``.

    Args:
        data_dir (str or pathlib.Path): Folder holding the glider files.
        start (str or pandas.Timestamp, optional): Drop data before this
            time. None keeps everything from the start.
        end (str or pandas.Timestamp, optional): Drop data after this time.
            None keeps everything to the end. 

    Returns:
        GliderData: The glider's data between ``start`` and ``end``.

    Raises:
        FileNotFoundError: If there are no non-empty .sbd/.tbd files under
            ``data_dir``.
    """
    data_dir = Path(data_dir)
    files = sorted(str(p) for p in data_dir.rglob("*")
                   if p.suffix.lower() in (".sbd", ".tbd") and p.stat().st_size > 0)

    if not files:
        raise FileNotFoundError(
            f"No .sbd/.tbd files found in {data_dir}\n"
            f"Check that the data folder (with sbd/, tbd/ and cache/ inside) is in the "
            f"dashboard folder, next to app.py.")
    reader = dbdreader.MultiDBD(filenames=files, cacheDir=str(data_dir / "cache"),
                                complemented_files_only=False)

    eng = _to_xarray(reader, reader.parameterNames["eng"], "m_present_time")
    sci = _to_xarray(reader, reader.parameterNames["sci"], "sci_m_present_time")
    glider = reader.dbds["eng"][0].headerInfo["full_filename"].split("-")[0]
    missions = _missions(reader, start)
    reader.close()

    eng, sci = eng.sel(time=slice(start, end)), sci.sel(time=slice(start, end))
    start_time = pd.to_datetime(eng.time.min().values)      # after the cut, so files from
    last_time = pd.to_datetime(eng.time.max().values)       #   before `start` don't count
    sci = _add_water_column(sci, eng)

    eng = eng.assign_coords(depth=_depth_from_m_depth(eng.time, eng))
    sci = sci.assign_coords(depth=_depth_from_m_depth(sci.time, eng))
    echo = _load_echograms(data_dir, start, end)
    return GliderData(eng, sci, glider, start_time, last_time, missions, echo)


def _missions(reader, start):
    """Find when each mission started, from the flight files' headers.

    Args:
        reader (dbdreader.MultiDBD): The open reader for the glider files.
        start (str or pandas.Timestamp or None): If given, keep only the
            mission already running at this time and the ones after it, with
            the first one's start moved up to ``start``.

    Returns:
        pandas.DataFrame: One row per mission, in time order, with columns
        "start" (time) and "mission" (mission file name).
    """
    rows = []
    for dbd in reader.dbds["eng"]:
        opened = dbd.headerInfo["fileopen_time"].replace("_", " ")      # "Tue Apr  1 23:15:32 2025"
        rows.append({"start": pd.to_datetime(opened, format="%a %b %d %H:%M:%S %Y"),
                     "mission": dbd.headerInfo["mission_name"]})
    missions = pd.DataFrame(rows).sort_values("start")
    missions = missions[missions.mission != missions.mission.shift()]   # rows where the mission changes
    if start is not None:
        # keep the mission already running at `start`, and everything after
        start = pd.Timestamp(start)
        before = missions[missions.start <= start]
        missions = pd.concat([before.tail(1), missions[missions.start > start]])
        missions["start"] = missions.start.clip(lower=start)
    return missions.reset_index(drop=True)


def _to_xarray(reader, names, time_name):
    """Put all sensors of one computer on a shared time axis.

    Args:
        reader (dbdreader.MultiDBD): The open reader for the glider files.
        names (list of str): Sensor names to read.
        time_name (str): That computer's time sensor, e.g. "m_present_time"
            or "sci_m_present_time". It becomes the "time" coordinate.

    Returns:
        xarray.Dataset: One variable per sensor, with "units" attributes, NaN
        where a sensor wasn't logged. Repeated times are dropped.
    """
    names = [n for n in names if n != time_name]
    results = reader.get(time_name, *names, return_nans=True)
    time = pd.to_datetime(results[0][0], unit="s")
    ds = xr.Dataset({n: ("time", v, {"units": reader.parameterUnits.get(n, "")})
                     for n, (_, v) in zip(names, results[1:])}, coords={"time": time})
    _, unique = np.unique(ds.time, return_index=True)        # drop repeated timestamps
    return ds.isel(time=unique)

def _load_echograms(data_dir, start, end):
    """Read the echogram netCDF files into one Sv grid of pings and range bins.

    Each file holds one profile, with one row per range bin: every ping
    repeats its time once for each of its (up to 20) bins, nearest the
    glider first. The rows of each ping are numbered 0, 1, 2, ... in that
    order to give the bin.

    Args:
        data_dir (pathlib.Path): Folder searched, with its subfolders, for
            ``ECHOGRAM_PATTERN`` files.
        start (str or pandas.Timestamp or None): Drop pings before this time.
        end (str or pandas.Timestamp or None): Drop pings after this time.

    Returns:
        xarray.Dataset or None: "sv" (dB) and "depth" (m) with dimensions
        "time" and "bin", NaN where a ping has fewer bins. None if there are
        no echogram files.
    """
    files = sorted(data_dir.rglob(ECHOGRAM_PATTERN))
    if not files:
        return None
    tables = []
    for path in files:
        with netCDF4.Dataset(path) as nc:
            seconds = nc["time"]                    # e.g. "seconds since 1990-01-01T00:00:00Z"
            time = netCDF4.num2date(seconds[:], seconds.units,
                                    getattr(seconds, "calendar", "standard"),
                                    only_use_cftime_datetimes=False,
                                    only_use_python_datetimes=True)
            tables.append(pd.DataFrame({
                "time": pd.to_datetime(time).as_unit("ns"),         # same resolution as eng/sci
                "depth": np.ma.filled(nc["depth"][:], np.nan),      # fill values (-9999.9) -> NaN
                "sv": np.ma.filled(nc["echogram_sv"][:], np.nan),
            }))
    df = pd.concat(tables).sort_values("time", kind="stable")    # keep bin order within a ping
    df["bin"] = df.groupby("time").cumcount()
    echo = df.set_index(["time", "bin"]).to_xarray().sel(time=slice(start, end))
    echo.sv.attrs.update(units="dB re 1 m-1", long_name="Volume backscattering strength")
    echo.depth.attrs.update(units="m", long_name="depth of the range bin")
    return echo

def _depth_from_m_depth(times, eng):
    """Interpolate m_depth in time onto other times.

    Args:
        times (xarray.DataArray): The times to give depths to, e.g.
            ``sci.time``.
        eng (xarray.Dataset): Flight-computer data, which holds m_depth.

    Returns:
        xarray.DataArray: Depth in meters at each time. NaN outside the
        m_depth record and across gaps longer than MAX_DEPTH_GAP, unless a
        time matches an m_depth sample exactly.
    """
    z = eng.m_depth.dropna("time")
    src = z.time.values.astype("int64")                     # nanoseconds
    t = times.values.astype("int64")
    depth = np.interp(t, src, z.values, left=np.nan, right=np.nan)

    after = np.clip(np.searchsorted(src, t), 1, len(src) - 1)
    gap = src[after] - src[after - 1]                        # spacing of the two m_depth samples around t
    exact = (src[after] == t) | (src[after - 1] == t)
    depth[(gap > MAX_DEPTH_GAP.value) & ~exact] = np.nan
    return xr.DataArray(depth, coords={"time": times}, dims="time",
                        attrs={"units": "m", "long_name": "glider depth from m_depth"})


def _add_water_column(sci, eng):
    """QC the CTD and oxygen, then add salinity and sigma0 to the science data.

    Out-of-range temperature, conductivity, pressure and oxygen values become
    NaN. Practical salinity and potential density anomaly (sigma0) are
    computed with TEOS-10 (gsw), using the deployment's mean position.

    Args:
        sci (xarray.Dataset): Science-computer data. Not changed.
        eng (xarray.Dataset): Flight-computer data, used for m_lat and m_lon.

    Returns:
        xarray.Dataset: A copy of ``sci``, with QC'd variables and new
        "salinity" (PSU) and "sigma0" (kg m-3) variables.
    """
    sci = sci.copy()                                        # leave the caller's dataset unchanged
    T, C, P = sci.sci_water_temp, sci.sci_water_cond, sci.sci_water_pressure

    # Basic QC: remove obviously bad values, and one known bad combination of T/C
    good = ((T > -2) & (T < 20) & (C > 2) & (C < 5) & (P > 0)
            & ~((T == 10) & (C == 3)))                      # 10 °C / 3 S/m = "CTD not sampling"
    sci["sci_water_temp"] = T.where(good)
    sci["sci_water_cond"] = C.where(good)
    sci["sci_water_pressure"] = P.where(good)
    O2 = sci.sci_rinkoii_do
    sci["sci_rinkoii_do"] = O2.where((O2 > 1) & (O2 < 150))

    # Compute salinity and density (sigma0) from the CTD, using TEOS-10 (gsw)
    T = sci.sci_water_temp
    C = sci.sci_water_cond * 10                             # S/m -> mS/cm
    p = sci.sci_water_pressure * 10                         # bar -> dbar
    lat, lon = float(eng.m_lat.mean()), float(eng.m_lon.mean())   # mean position is fine here
    
    SP = gsw.SP_from_C(C, T, p)
    SA = gsw.SA_from_SP(SP, p, lon, lat)
    sci["salinity"] = SP.assign_attrs(units="PSU")
    sci["sigma0"] = gsw.sigma0(SA, gsw.CT_from_t(SA, T, p)).assign_attrs(units="kg m-3")
    return sci
