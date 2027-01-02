import pathlib
import subprocess
import sys

import pytest
from PyQt6.QtCore import QCoreApplication, QEvent
from PyQt6.QtWidgets import QApplication

ROOT = pathlib.Path(__file__).resolve().parent.parent

@pytest.fixture
def frescobaldi_shutdown():
    """Shut Frescobaldi down after a test, as app.run() does at exit."""
    yield
    import app

    # Close the windows created by the test
    for window in list(app.windows):
        window.close()
        window.deleteLater()
    app.windows.clear()
    app.documents.clear()

    # Run the pending events (including the deleteLater calls and the
    # QTimer.singleShot(0) of remote.setup)
    QApplication.processEvents()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    # Emit the same signal as app.run() after the event loop ends
    app.aboutToQuit()


def test_main_window_starts(monkeypatch, frescobaldi_shutdown):
    # Simulates the command line "frescobaldi --new".
    # --new skips the IPC check with an already running instance.
    # parse_commandline() reads QApplication.arguments() when main() creates it.
    monkeypatch.setattr(QApplication, "arguments",
                        staticmethod(lambda: ["frescobaldi", "--new"]))
    # Frescobaldi's excepthook opens a modal bug report window, which blocks
    # the test forever. main() copies app.excepthook into sys.excepthook,
    # so we replace it in the "app" module before calling main().
    # Using sys.__excepthook__ prints the traceback in the console instead.
    import app
    monkeypatch.setattr(app, "excepthook", sys.__excepthook__)

    import frescobaldi.__main__ as frescobaldi_main

    # debug=True: creates the window but does not start app.run()
    frescobaldi_main.main(debug=True)
    QApplication.processEvents()

    import mainwindow
    windows = [w for w in QApplication.topLevelWidgets()
               if isinstance(w, mainwindow.MainWindow)]

    assert windows, "aucune fenêtre principale n'a été créée"
    assert windows[0].isVisible(), "la fenêtre principale n'est pas affichée"


def test_startup_in_subprocess():
    """Smoke test: the real command must start without crashing."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "frescobaldi", "--new"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        proc.wait(timeout=10)  # exits early only if startup failed
        running = False
    except subprocess.TimeoutExpired:
        running = True  # still alive after 10 s: startup went through
        proc.terminate()
    _, stderr = proc.communicate(timeout=10)
    text = stderr.decode(errors="replace")

    if "Traceback" in text:
        # Don't print previous warnings, only the error
        text = text[text.index("Traceback"):]
        pytest.fail("The program raised an exception at startup\n" + text)
    assert running, f"The program exited during startup (code {proc.returncode})"
