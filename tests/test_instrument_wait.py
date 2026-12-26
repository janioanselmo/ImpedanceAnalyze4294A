"""Tests for the wait during a sweep. The instrument is always simulated."""

import os
import sys
import threading
import time

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pytest
from PyQt5 import QtCore, QtWidgets

import script

# Everything run_analysis() sends, in order
SWEEP_COMMANDS = [
    '*CLS', 'DCO OFF', 'SWPP FREQ', 'STAR 100', 'STOP 1000', 'POIN 2', 'POWMOD VOLT', 'POWE 0.5', 'SWPT LIN', 'BWFACT 5',
    'PAVERFACT 2', 'PAVER OFF', 'MEAS IMPH', 'TRGS INT', 'ESNB 1',
    '*SRE 4', 'OUTPERRO?', '*CLS', 'SING', '*WAI', '*OPC?', 'TRAC A', 'AUTO', 'TRAC B', 'AUTO', 'FORM4', 'TRAC A',
    'POIN?', 'POWE?', 'OUTPDTRC?', 'TRAC B', 'OUTPDTRC?', 'OUTPSWPRM?', 'OUTPERRO?',
]


class SlowInstrument:
    """*OPC? answers after 'delay' seconds, or never if delay is None."""

    def __init__(self, delay, error=None):
        self.delay = delay
        self.error = error
        self.timeout = 10000
        self.wait_timeout = 'not asked'
        self.commands = []
        self.closed = threading.Event()

    def write(self, command):
        self.commands.append(command)

    def query(self, command):
        self.commands.append(command)
        if command == '*OPC?':
            self.wait_timeout = self.timeout
            if self.closed.wait(self.delay):
                raise RuntimeError('closed')
            if self.error:
                raise self.error
        return '0,"No error"' if command == 'OUTPERRO?' else '2'

    def query_ascii_values(self, command):
        self.commands.append(command)
        return [100.0, 1000.0] if command == 'OUTPSWPRM?' else [1000.0, 0.0, 2000.0, 0.0]

    def close(self):
        self.closed.set()


@pytest.fixture(scope='session')
def app():
    yield QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app, tmp_path, monkeypatch):
    window = script.StartQT4()
    window.errors = []
    monkeypatch.setattr(window, 'show_error', lambda *args: window.errors.append(args))
    ui = window.ui
    ui.LineEdit_SavePath.setText(str(tmp_path))
    ui.amostra_id.setText('A1')
    ui.spin_freq_inicial.setValue(100)
    ui.spin_freq_final.setValue(1000)
    ui.num_pontos.setValue(2)
    ui.spinbox_tensao.setValue(0.5)
    ui.spinbox_banda.setValue(5)
    ui.var_lin.setChecked(True)
    window.ticks = 0

    def tick():
        window.ticks += 1

    timer = QtCore.QTimer()
    timer.timeout.connect(tick)
    timer.start(50)
    yield window
    timer.stop()
    window.close()


def dialogs():
    return [w for w in QtWidgets.QApplication.topLevelWidgets()
            if isinstance(w, script.WaitDialog) and w.isVisible()]


def test_window_stays_alive_and_commands_do_not_change(window, tmp_path, monkeypatch):
    slow = SlowInstrument(1.5)
    monkeypatch.setattr(script, 'instrument', slow)
    seen = []

    def esc():
        seen.append(len(dialogs()))
        dialogs()[0].close()
        dialogs()[0].reject()

    QtCore.QTimer.singleShot(700, esc)
    window.run_analysis()
    assert window.errors == []
    assert window.ticks >= 10
    assert seen == [1]
    assert not dialogs()
    assert slow.commands == SWEEP_COMMANDS
    assert slow.wait_timeout is None
    assert slow.timeout == 10000
    assert (tmp_path / 'A1.txt').exists()


def test_quick_answer_shows_no_dialog(window, monkeypatch):
    shown = []
    monkeypatch.setattr(script.WaitDialog, 'show', lambda self: shown.append(self))
    monkeypatch.setattr(script, 'instrument', SlowInstrument(0))
    window.run_analysis()
    assert window.errors == [] and shown == []


def test_wait_without_answer_ends_at_the_limit(window, tmp_path, monkeypatch):
    slow = SlowInstrument(None)
    monkeypatch.setattr(script, 'instrument', slow)
    monkeypatch.setattr(script, 'wait_time_limit', lambda points, averages: 1)
    start = time.monotonic()
    window.run_analysis()
    assert time.monotonic() - start < 5
    assert [error[0] for error in window.errors] == ['Acquisition stopped']
    assert slow.closed.wait(2)
    assert script.instrument is None
    assert window.ui.label_inst_name.text() == 'Disconnected'
    assert slow.commands == SWEEP_COMMANDS[:SWEEP_COMMANDS.index('*OPC?') + 1]
    assert list(tmp_path.glob('*.txt')) == []


@pytest.mark.parametrize('answer, saved', [('Yes', False), ('No', True)])
def test_stop_button_asks_first(window, tmp_path, monkeypatch, answer, saved):
    monkeypatch.setattr(script, 'instrument', SlowInstrument(1.5))
    monkeypatch.setattr(script.QtGui.QMessageBox, 'question',
                        lambda *args: getattr(QtWidgets.QMessageBox, answer))
    QtCore.QTimer.singleShot(600, lambda: dialogs()[0].button.click())
    window.run_analysis()
    assert (tmp_path / 'A1.txt').exists() is saved
    assert len(window.errors) == (0 if saved else 1)


def test_instrument_error_is_still_reported(window, monkeypatch):
    slow = SlowInstrument(0.5, RuntimeError('VI_ERROR_CONN_LOST'))
    monkeypatch.setattr(script, 'instrument', slow)
    window.run_analysis()
    assert window.errors[0][0] == 'Acquisition error'
    assert 'VI_ERROR_CONN_LOST' in window.errors[0][2]
    assert slow.timeout == 10000


def test_limit_grows_with_points_and_averages():
    assert script.wait_time_limit(2, 1) >= 2*3600
    assert script.wait_time_limit(801, 256) > 24*3600
