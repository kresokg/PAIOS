"""Shared runtime constants and validation."""
import re
from pathlib import Path
from datetime import datetime, timezone
VERSION = '7.0.0'
ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ('projects','knowledge','library','templates','research','content','portfolio','business','archive')
LAYOUTS = {
    'minimal': ('src',),
    'standard': ('src','tests','docs','architecture/decisions'),
    'agentic': ('src','tests','docs','architecture/decisions','traces'),
    'commercial': ('src','tests','docs','architecture/decisions','business','portfolio','content','reusable'),
    'research': ('research','learning','docs'),
}
RESERVED = {'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))}



class Error(Exception):
    pass

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def slug(value):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,62}', value) or value in RESERVED:
        raise Error('Use a lowercase project slug (1–63 letters, digits, underscores or hyphens; no reserved names).')
    return value

def safe(base, relative):
    """Reject symlinks in managed paths, and absolute/traversal paths."""
    rel = Path(relative)
    if rel.is_absolute() or rel.anchor or '..' in rel.parts:
        raise Error(f'Unsafe relative path: {relative}')
    path = base
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise Error(f'Symlink not supported in managed path: {path}')
    return path

def seed(path, text):
    if path.exists():
        if not path.is_file():
            raise Error(f'Expected a file: {path}')
        return False
    with path.open('x', encoding='utf-8') as f:
        f.write(text)
    return True
