"""Run the same read-only helper distributed in the optional agent skill."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    script = Path(__file__).resolve().parent / "skills" / "toss-front-check" / "scripts" / "front.py"
    runpy.run_path(str(script), run_name="__main__")
