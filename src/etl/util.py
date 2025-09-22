from pathlib import Path
import os

def project_root() -> Path:
    return Path(__file__).resolve().parents[2]

def resolve_path_from_env(key: str, default_rel: str) -> Path:
    val = os.getenv(key)
    if val:
        return Path(val)
    return project_root() / default_rel
