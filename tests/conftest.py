"""Make `src` importable when running pytest from the repo root.

All tests run offline -- nothing here (or in the tests) touches the network.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
