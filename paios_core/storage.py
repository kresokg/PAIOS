"""JSON object persistence boundary; a future database adapter requires an explicit migration."""
import json
import os
import tempfile
from pathlib import Path
from typing import Protocol
from .common import Error

class ObjectStore(Protocol):
    def read(self, path: Path) -> dict: ...
    def write(self, path: Path, data: dict) -> None: ...

class JsonStore:
    """Filesystem-backed schema-agnostic object store."""



    def read(self, path):
        try:
            with path.open(encoding='utf-8') as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            raise Error(f'Cannot read {path}: {e}') from e
        if not isinstance(data, dict):
            raise Error(f'Expected a JSON object in {path}')
        return data

    def write(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
                temp = Path(f.name)
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.write('\n')
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, path)
        finally:
            if temp is not None and temp.exists():
                temp.unlink()

STORE: ObjectStore = JsonStore()

def load(path):
    return STORE.read(path)

def atomic_json(path, data):
    STORE.write(path, data)
