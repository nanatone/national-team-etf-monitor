"""Zero-dependency .env file loader."""

import os
from pathlib import Path
from typing import Dict, Optional


def load_dotenv(env_path: Optional[Path] = None, override: bool = False) -> Dict[str, str]:
    """Loads KEY=VALUE pairs from a .env file into os.environ without overwriting existing vars by default."""
    loaded: Dict[str, str] = {}
    if env_path is None:
        env_path = Path(__file__).resolve().parent.parent / ".env"
    path = Path(env_path)
    if not path.exists() or not path.is_file():
        return loaded

    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        elif " #" in val:
            val = val.split(" #", 1)[0].rstrip()

        if override or key not in os.environ or not os.environ.get(key):
            os.environ[key] = val
            loaded[key] = val

    return loaded
