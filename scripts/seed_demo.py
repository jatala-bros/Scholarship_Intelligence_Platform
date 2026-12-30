"""Run the backend demo-data seeder from the repository root."""
from pathlib import Path
import subprocess
import sys

backend = Path(__file__).resolve().parents[1] / "backend"
raise SystemExit(subprocess.call([sys.executable, str(backend / "scripts_seed_demo.py")], cwd=backend))
