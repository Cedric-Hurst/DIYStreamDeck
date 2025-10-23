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


def save_env(updates: dict, path: str | os.PathLike | None = None) -> Path:
    """Persist provided key/value pairs into a .env file.
    - Updates existing keys in place; appends new keys at end.
    - Returns the path to the .env file used.
    """
    env_path = Path(path) if path else (_find_dotenv() or (Path(__file__).resolve().parent.parent / ".env"))
    lines = []
    existing = {}
    if env_path.exists():
        try:
            raw = env_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            raw = []
        # keep original lines for formatting, but track keys
        for ln in raw:
            lines.append(ln)
            ln_stripped = ln.strip()
            if ln_stripped and not ln_stripped.startswith('#') and '=' in ln_stripped:
                k = ln_stripped.split('=', 1)[0].strip()
                existing[k] = True
    else:
        env_path.parent.mkdir(parents=True, exist_ok=True)

    # write updates into lines: replace if exists, else append
    out_lines = []
    replaced = set()
    for ln in lines:
        ln_stripped = ln.strip()
        if ln_stripped and not ln_stripped.startswith('#') and '=' in ln_stripped:
            k = ln_stripped.split('=', 1)[0].strip()
            if k in updates:
                out_lines.append(f"{k}={updates[k]}")
                replaced.add(k)
                continue
        out_lines.append(ln)
    for k, v in updates.items():
        if k not in replaced and k not in existing:
            out_lines.append(f"{k}={v}")

    env_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    # reflect into process env
    for k, v in updates.items():
        os.environ[k] = str(v)
    return env_path
