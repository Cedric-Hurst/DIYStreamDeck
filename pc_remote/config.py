import os
from pathlib import Path


def _parse_env_lines(lines):
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if '#' in line:
            # allow inline comments: KEY=VALUE # comment
            line = line.split('#', 1)[0].strip()
        if '=' not in line:
            continue
        key, val = line.split('=', 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        yield key, val


def _find_dotenv(start: Path | None = None) -> Path | None:
    here = (start or Path(__file__).resolve()).parent
    # search current dir and up to 3 parents
    for p in [here, *list(here.parents)[:3]]:
        candidate = p / '.env'
        if candidate.exists():
            return candidate
    return None


def load_env(path: str | os.PathLike | None = None) -> None:
    """Load KEY=VALUE pairs from a .env file into os.environ (non-destructive)."""
    env_path = Path(path) if path else _find_dotenv()
    if not env_path or not env_path.exists():
        return
    try:
        content = env_path.read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception:
        return
    for key, val in _parse_env_lines(content):
        if key not in os.environ:
            os.environ[key] = val

