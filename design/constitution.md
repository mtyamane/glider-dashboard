# Design Constitution

Non-negotiables for design in this repo.

- all documentation should be human reviewed
- declare when LLMs are used and what they were used for
- follow the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) for docstrings and documentation

## Main README Style

Inspired by:

- https://github.com/holoviz/panel
- https://github.com/puikinsh/Adminator-admin-dashboard
- https://github.com/dbader/readme-template/blob/master/README.md
- https://github.com/numpy/numpy

## Docstring Style Guide

- Short, one-sentence summary must start on same line as “””
- Summary line must end in ., ?, or !
- Exactly one blank line between summary and description
- No blank line right after a function docstring
- Section headers need a colon (e.g., Args:, Returns:)
- Sort imports (ruff check --fix can sort them)
    - Section grouping:
        1.	future
        2.	built-in python (standard)
        3.	third-party (pip or conda installed)
        4.	first-party (project modules)
        5.	local (relative imports, from . import *)
    - Within sections:
        1.	Standalone `import <pkg>` before `from <pkg> import <funcs>`
        2.	Alphabetically

Example:
```
from __future__ import annotations

import os
import sys
from typing import Dict, List

import requests

from my_project import models

from . import helpers
```

- Module (file) needs a docstring (can be one-sentence summary)