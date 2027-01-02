"""`conftest.py` configures the environment for all unit tests."""
import builtins
import os
import pathlib
import sys

# Don't require a screen for the tests, to do before any Qt import
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Make the content of "frescobaldi" importable
ROOT = pathlib.Path(__file__).resolve().parent.parent / "frescobaldi"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Fake translation equivalent to:
#     import i18n
#     i18n.install("C")
def _translate(*args):
    nargs = len(args)
    if nargs in (1, 2):
        return args[-1]
    if nargs in (3, 4):
        count = args[-1]
        return args[-2] if count > 1 else args[-3]

builtins._ = _translate
del _translate
