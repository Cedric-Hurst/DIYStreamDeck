import os
from pathlib import Path


def load_env_from_file():
    """Simple .env loader for the server script (non-destructive)."""
    def parse(lines):
        for raw in lines:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if '#' in line:
                line = line.split('#', 1)[0].strip()
            if '=' not in line:
                continue
            k, v = line.split('=', 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            yield k, v

    here = Path(__file__).resolve().parent.parent  # project root
    for p in [here, *list(here.parents)[:2]]:
        candidate = p / '.env'
        if candidate.exists():
            try:
                for k, v in parse(candidate.read_text(encoding='utf-8', errors='ignore').splitlines()):
                    if k not in os.environ:
                        os.environ[k] = v
            except Exception:
                pass
            break


def host_port():
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "9999"))
    return host, port

