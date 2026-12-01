"""Make the backend importable no matter where pytest is launched from.

Running `python -m pytest` from backend/ already works, but this also lets a bare
`pytest` from the repo root resolve `import app.algorithms`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
