from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("etl_pipeline.py")

if __name__ == "__main__":
    subprocess.run([sys.executable, str(SCRIPT), "--live"], check=True)
