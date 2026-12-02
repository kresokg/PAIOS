"""Cooperative, process-scoped workspace writer lock for local filesystems."""
import errno
import os
import stat
import time
from contextlib import contextmanager
from .common import Error, safe

@contextmanager
def workspace_lock(workspace, timeout=10.0):
    """Hold an OS advisory lock across the entire mutating CLI operation.

    Never unlink the lock file: another process may hold its inode. The OS
    releases the lock on close/process death. Other tools must cooperate.
    """
    path = safe(workspace, '.paios/runtime.lock')
    flags = os.O_RDWR | os.O_CREAT | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    fd = os.open(path, flags, 0o600)
    acquired = False
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise Error('Workspace lock must be a regular file.')
        if os.name == 'nt':
            import msvcrt
            # Windows byte-range locks can extend beyond EOF.
            def take():
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            def release():
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        elif os.name == 'posix':
            import fcntl
            def take():
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            def release():
                fcntl.flock(fd, fcntl.LOCK_UN)
        else:
            raise Error('No supported workspace locking backend for this OS.')
        deadline = time.monotonic() + timeout
        while True:
            try:
                take()
                acquired = True
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise
                if time.monotonic() >= deadline:
                    raise Error('Workspace is busy; write lock timed out. Retry after the other writer finishes.') from exc
                time.sleep(min(0.05, max(0, deadline-time.monotonic())))
        yield
    finally:
        try:
            if acquired:
                release()
        finally:
            os.close(fd)
