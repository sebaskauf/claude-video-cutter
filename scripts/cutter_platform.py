"""Cross-platform helpers for the cutter (macOS, Linux, Windows).

The production runtime is developed on macOS. Everything that differs on
Windows lives here, so a sync from production only has to keep these imports:

- IS_WINDOWS
- file_lock(path, blocking=True)      fcntl.flock / msvcrt.locking
- detached_process_options()          start_new_session / DETACHED_PROCESS
- pid_alive(pid)                      os.kill(pid, 0) is NOT safe on Windows
                                      (it terminates the process there)
- open_path(path, reveal=False)       open / explorer / xdg-open
- port_in_use_hint(port)              how to free a blocked port
- hardware_encoders()                 VideoToolbox only exists on macOS
"""
from contextlib import contextmanager
import errno
import os
from pathlib import Path
import subprocess
import sys
import time

IS_WINDOWS = os.name == "nt"
IS_MACOS = sys.platform == "darwin"

if IS_WINDOWS:
    import msvcrt
else:
    import fcntl


@contextmanager
def file_lock(path, blocking=True):
    """Exclusive advisory lock. Nonblocking contention raises BlockingIOError.

    Windows locks the first byte of the lock file. LK_NBLCK plus retry avoids
    the ten-second cap of LK_LOCK. Lock files stay in place.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(fd, "r+b") as stream:
        if IS_WINDOWS:
            while True:
                stream.seek(0)
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    if not blocking:
                        raise BlockingIOError(errno.EAGAIN, "File lock is held", str(path)) from error
                    time.sleep(0.05)
        else:
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        try:
            yield stream
        finally:
            if IS_WINDOWS:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def detached_process_options():
    """Popen kwargs for a background worker that outlives the cockpit."""
    if IS_WINDOWS:
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS}
    return {"start_new_session": True}


def pid_alive(pid):
    """True if the process exists. Never sends a signal on Windows."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    if IS_WINDOWS:
        import ctypes
        from ctypes import wintypes
        process_query_limited_information = 0x1000
        still_active = 259
        error_access_denied = 5
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        handle = kernel32.OpenProcess(process_query_limited_information, False, pid)
        if not handle:
            return ctypes.get_last_error() == error_access_denied
        try:
            code = wintypes.DWORD()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == still_active
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def open_path(path, reveal=False):
    """Open a file with its default app, or show it in the file manager."""
    path = str(path)
    try:
        if IS_WINDOWS:
            if reveal:
                # explorer.exe returns 1 even on success, so do not check it.
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            else:
                os.startfile(path)  # type: ignore[attr-defined]
            return True
        if IS_MACOS:
            args = ["open"] + (["-R"] if reveal else []) + [path]
        else:
            args = ["xdg-open", os.path.dirname(path) if reveal else path]
        return subprocess.run(args, capture_output=True, text=True).returncode == 0
    except OSError:
        return False


def port_in_use_hint(port):
    if IS_WINDOWS:
        return ("netstat -ano | findstr :%d  (dann: taskkill /PID <pid> /F)" % port)
    return "lsof -ti :%d | xargs kill" % port


def hardware_encoders():
    """VideoToolbox (h264/hevc) is macOS only. Elsewhere use libx264."""
    return IS_MACOS
