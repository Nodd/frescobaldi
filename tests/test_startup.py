import pathlib
import subprocess
import sys
import time

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_startup_in_subprocess():
    """Smoke test: run the real program and check that it does not crash."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "frescobaldi", "--new"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        time.sleep(10)  # give time for imports and window creation
        if proc.poll() is not None:
            _, stderr = proc.communicate()
            err = stderr.decode(errors="replace")
            pytest.fail(f"The program exited prematurely:\n{err}")
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)
