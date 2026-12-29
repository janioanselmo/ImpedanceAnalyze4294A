"""Error queue of the instrument, with a simulated 4294A.

Programming Manual 04294-90061: OUTPERRO? reads and removes the oldest error of a
queue of 10 and answers 0,"No error" when it is empty (page 380); *CLS clears the
queue (page 258).
"""

import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pytest
from PyQt5 import QtWidgets

import script

REFUSED = '-113,"Undefined header"'
OVERLOAD = '135,"ADC OVERLOAD"'
ABNORMAL = '19,"UNEXPECTED DATA DETECTED"'


class Faulty4294A:
    """'faults' maps a command to the error it puts in the queue."""

    def __init__(self, faults=()):
        self.timeout = 1000
        self.faults = dict(faults)
        self.queue = []
        self.commands = []
        self.reads = 0
        self.broken_queue = False
        self.endless = False

    def write(self, command):
        self.commands.append(command)
        if command == '*CLS':
            self.queue = []
        name = command.split(' ')[0]
        if name in self.faults and len(self.queue) < 10:
            self.queue.append(self.faults[name])

    def query(self, command):
        self.commands.append(command)
        if command == 'OUTPERRO?':
            self.reads += 1
            if self.broken_queue and 'SING' in self.commands:
                raise RuntimeError('VI_ERROR_TMO')
            if self.endless:
                return OVERLOAD
            return self.queue.pop(0) if self.queue else '0,"No error"'
        return {'POIN?': '2', 'POWE?': '5.00000E-01'}.get(command, '1')

    def query_ascii_values(self, command):
        return [100.0, 1000.0] if command == 'OUTPSWPRM?' else [1000.0, 0.0, 2000.0, 0.0]


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = script.StartQT4()
    window.errors = []
    window.boxes = []
    window.answer = 'Continue'
    monkeypatch.setattr(window, 'show_error', lambda *args: window.errors.append(args))
    monkeypatch.setattr(script.QtGui.QMessageBox, 'exec_', lambda box: window.boxes.append(box.text()))
    monkeypatch.setattr(script.QtGui.QMessageBox, 'clickedButton', lambda box: next(
        button for button in box.buttons() if button.text() == window.answer))
    window.ui.LineEdit_SavePath.setText(str(tmp_path))
    window.ui.amostra_id.setText('A1')
    window.ui.spin_freq_inicial.setValue(100)
    window.ui.spin_freq_final.setValue(1000)
    yield window
    window.close()
    app.processEvents()


def connect(monkeypatch, *args):
    fake = Faulty4294A(*args)
    monkeypatch.setattr(script, 'instrument', fake)
    return fake


@pytest.mark.parametrize('answer, saved', [('Continue', True), ('Cancel', False)])
def test_refused_setting_is_shown_before_the_sweep(window, tmp_path, monkeypatch, answer, saved):
    fake = connect(monkeypatch, {'BWFACT': REFUSED})
    window.answer = answer
    window.run_analysis()
    assert len(window.boxes) == 1 and REFUSED in window.boxes[0]
    assert ('SING' in fake.commands) is saved
    assert (tmp_path / 'A1.txt').exists() is saved
    assert window.errors == []


def test_error_during_the_sweep_is_shown_with_the_data_saved(window, tmp_path, monkeypatch):
    connect(monkeypatch, {'SING': OVERLOAD})
    saved = []
    monkeypatch.setattr(window, 'show_error',
                        lambda *args: saved.append((args, (tmp_path / 'A1.txt').exists())))
    window.run_analysis()
    assert len(saved) == 1
    args, exists = saved[0]
    assert OVERLOAD in args[1] and exists
    assert window.ui.tableView.model().rowCount(None) == 2


def test_queue_that_does_not_answer_keeps_the_data(window, tmp_path, monkeypatch):
    connect(monkeypatch).broken_queue = True
    window.run_analysis()
    assert (tmp_path / 'A1.txt').exists()
    assert [error[0] for error in window.errors] == ['Instrument errors']
    assert window.ui.tableView.model().rowCount(None) == 2


def test_old_errors_are_not_blamed_on_the_sweep(window, monkeypatch):
    connect(monkeypatch).queue = [REFUSED]
    window.run_analysis()
    assert window.boxes == [] and window.errors == []


def test_reading_the_queue_is_limited(monkeypatch):
    fake = Faulty4294A()
    fake.endless = True
    assert script.read_error_queue(fake) == [OVERLOAD] * 10
    assert fake.reads == 10


@pytest.mark.parametrize('name, command', [('open', 'COMA'), ('short', 'COMB')])
def test_compensation_with_error_is_not_complete(window, monkeypatch, name, command):
    connect(monkeypatch, {command: ABNORMAL})
    getattr(window, name + '_calibration')()
    assert len(window.errors) == 1 and ABNORMAL in window.errors[0][1]
    assert not any('complete' in text for text in window.boxes)
    assert not getattr(window, 'is_%s_calibrated' % name)


@pytest.mark.parametrize('name', ['open', 'short'])
def test_compensation_without_error_is_complete(window, monkeypatch, name):
    connect(monkeypatch)
    getattr(window, name + '_calibration')()
    assert window.errors == []
    assert 'complete' in window.boxes[-1]
    assert getattr(window, 'is_%s_calibrated' % name)


def test_compensation_does_not_start_if_the_user_cancels(window, monkeypatch):
    fake = connect(monkeypatch, {'E4TP': REFUSED})
    answers = iter(['Continue', 'Cancel'])
    monkeypatch.setattr(script.QtGui.QMessageBox, 'clickedButton', lambda box: next(
        button for button in box.buttons() if button.text() == window.current))

    def answer(box):
        window.current = next(answers)
        window.boxes.append(box.text())

    monkeypatch.setattr(script.QtGui.QMessageBox, 'exec_', answer)
    window.open_calibration()
    assert REFUSED in window.boxes[-1]
    assert 'COMA' not in fake.commands and not window.is_open_calibrated


def test_network_address_without_answer_is_told_at_once(window, monkeypatch):
    asked = []

    def silent(target, timeout):
        asked.append((target, timeout))
        raise TimeoutError('timed out')

    monkeypatch.setattr(script.socket, 'create_connection', silent)
    monkeypatch.setattr(script, 'resource_manager', lambda **_options: pytest.fail('the VISA driver would freeze the window'))
    window.ui.combobox_equipamentos.setCurrentText('TCPIP0::192.0.2.1::inst0::INSTR')
    if window.ui.combobox_equipamentos.currentText() != 'TCPIP0::192.0.2.1::inst0::INSTR':
        window.ui.combobox_equipamentos.addItem('TCPIP0::192.0.2.1::inst0::INSTR')
        window.ui.combobox_equipamentos.setCurrentIndex(window.ui.combobox_equipamentos.count() - 1)
    window.instrument_connection()
    assert asked == [(('192.0.2.1', 111), 3)]
    assert 'Nobody answers' in window.errors[0][1]


def test_ports_and_refused_connection(monkeypatch):
    asked = []

    def refused(target, timeout):
        asked.append(target)
        raise ConnectionRefusedError()

    monkeypatch.setattr(script.socket, 'create_connection', refused)
    for address in ('TCPIP0::10.1.1.2::5025::SOCKET', 'TCPIP::10.1.1.2::hislip0::INSTR', 'TCPIP::10.1.1.2::INSTR',
                    'GPIB0::17::INSTR', 'TCPIP::'):
        assert script.network_problem(address) == ''
    assert asked == [('10.1.1.2', 5025), ('10.1.1.2', 4880), ('10.1.1.2', 111)]
