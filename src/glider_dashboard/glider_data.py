"""
glider_data.py: load Slocum glider real-time files (.sbd / .tbd) as xarray.

    from glider_data import load_glider
    data = load_glider("data", start="2025-04-17 18:00")

    data.eng      # flight-computer variables (m_battery, m_depth, m_gps_lat, ...)
    data.sci      # water-column variables (temperature, salinity, sigma0, oxygen)
                  #   with a "depth" coordinate
    data.window(start, end)   # the same data cut to a time window
"""
import logging
from dataclasses import dataclass
from pathlib import Path

import dbdreader
import gsw
import numpy as np
import pandas as pd
import xarray as xr

logging.getLogger("dbdreader").setLevel(logging.ERROR)   # missing-sensor warnings are normal

MAX_DEPTH_GAP = pd.Timedelta("2min")   # m_depth is logged every ~20 s underwater
DIVE_GAP = pd.Timedelta("10min")       # science samples are ~9 s apart within a dive, hours between dives

@dataclass
class GliderData:
    eng: xr.Dataset      # flight computer, on its own clock
    sci: xr.Dataset      # science computer: QC'd CTD and oxygen, on its own clock
    glider: str          # e.g. "unit_1151"
    start_time: pd.Timestamp = None
    last_time: pd.Timestamp = None

    def window(self, start=None, end=None):
        """Return the data between start and end (either can be None)."""
        return GliderData(self.eng.sel(time=slice(start, end)),
                          self.sci.sel(time=slice(start, end)), self.glider, self.start_time, self.last_time)

    def get(self, name):
        """One variable by its data name, from whichever dataset holds it."""
        return self.sci[name] if name in self.sci else self.eng[name]

    def dives(self):
        """Every science profile, as a DataFrame with columns "start" and "end".

        Profiles are runs of science samples with a depth; a gap of more than
        DIVE_GAP between samples starts a new one.
        """
        t = self.sci.time.where(self.sci.depth.notnull(), drop=True).values
        if t.size == 0:
            return pd.DataFrame({"start": pd.to_datetime([]), "end": pd.to_datetime([])})
        breaks = np.where(np.diff(t) > np.timedelta64(DIVE_GAP))[0]
        return pd.DataFrame({"start": t[np.r_[0, breaks + 1]], "end": t[np.r_[breaks, t.size - 1]]})

    def latest_dive(self, end=None):
        """(start, end) times of the last complete science profile that finished by `end`, or None."""
        dives = self.dives()
        if end is not None:
            dives = dives[dives.end <= pd.Timestamp(end)]
        if dives.empty:
            return None
        return dives.start.iloc[-1], dives.end.iloc[-1]


def load_glider(data_dir, start=None, end=None):
    """Read every non-empty .sbd/.tbd file under data_dir (cache files in data_dir/cache)."""
    data_dir = Path(data_dir)
    files = sorted(str(p) for p in data_dir.rglob("*")
                   if p.suffix.lower() in (".sbd", ".tbd") and p.stat().st_size > 0)

    if not files:
        raise FileNotFoundError(
            f"No .sbd/.tbd files found in {data_dir}\n"
            f"Check that the glider_rt folder (with sbd/, tbd/ and cache/ inside) is in the "
            f"dashboard folder, next to app.py.")
    reader = dbdreader.MultiDBD(filenames=files, cacheDir=str(data_dir / "cache"),
                                complemented_files_only=False)

    eng = _to_xarray(reader, reader.parameterNames["eng"], "m_present_time")
    sci = _to_xarray(reader, reader.parameterNames["sci"], "sci_m_present_time")
    glider = reader.dbds["eng"][0].headerInfo["full_filename"].split("-")[0]
    start_time = pd.to_datetime(eng.time.min().values)
    last_time = pd.to_datetime(eng.time.max().values)
    reader.close()

    eng, sci = eng.sel(time=slice(start, end)), sci.sel(time=slice(start, end))
    sci = _add_water_column(sci, eng)

    eng = eng.assign_coords(depth=_depth_from_m_depth(eng.time, eng))
    sci = sci.assign_coords(depth=_depth_from_m_depth(sci.time, eng))
    return GliderData(eng, sci, glider, start_time, last_time)


def _to_xarray(reader, names, time_name):
    """All sensors of one computer on a shared time axis (NaN where not logged)."""
    names = [n for n in names if n != time_name]
    results = reader.get(time_name, *names, return_nans=True)
    time = pd.to_datetime(results[0][0], unit="s")
    ds = xr.Dataset({n: ("time", v, {"units": reader.parameterUnits.get(n, "")})
                     for n, (_, v) in zip(names, results[1:])}, coords={"time": time})
    _, unique = np.unique(ds.time, return_index=True)        # drop repeated timestamps
    return ds.isel(time=unique)

def _depth_from_m_depth(times, eng):
    """m_depth interpolated in time onto `times`, NaN across gaps longer than MAX_DEPTH_GAP."""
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
    """QC the CTD and oxygen in place, then add salinity and sigma0 (TEOS-10, gsw) to sci."""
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
