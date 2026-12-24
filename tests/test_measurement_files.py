"""Tests for saving and importing sweeps. The instrument is always simulated."""

import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np
import pytest
from PyQt5 import QtWidgets

import script

FREQ = [109999000.0, 109999125.0, 110000000.0]


class FakeInstrument:
    def __init__(self, z=1000.0):
        self.z = z
        self.timeout = 1000
        self.trace = 'A'

    def write(self, command):
        if command.startswith('TRAC '):
            self.trace = command[-1]

    def query(self, command):
        return '3' if command == 'POIN?' else '1'

    def query_ascii_values(self, command):
        if command == 'OUTPSWPRM?':
            return FREQ
        value = self.z if self.trace == 'A' else -45.0
        return [value, 0.0] * 3


@pytest.fixture(scope='session')
def app():
    yield QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app, tmp_path, monkeypatch):
    window = script.StartQT4()
    window.errors = []
    monkeypatch.setattr(window, 'show_error', lambda *args: window.errors.append(args))
    monkeypatch.setattr(script, 'instrument', FakeInstrument())
    window.ui.LineEdit_SavePath.setText(str(tmp_path))
    window.ui.amostra_id.setText('A1')
    yield window
    window.close()


def test_new_sweep_keeps_previous_file(window, tmp_path):
    for z in (1000.0, 2000.0, 3000.0):
        script.instrument = FakeInstrument(z)
        window.run_analysis()
    assert window.errors == []
    files = list(tmp_path.glob('*.txt'))
    assert (tmp_path / 'A1.txt') in files
    assert sorted(np.genfromtxt(f, encoding='utf-8')[0, 1] for f in files) == [1000, 2000, 3000]
    assert np.genfromtxt(tmp_path / 'A1.txt', encoding='utf-8')[0, 1] == 1000


def test_plot_error_does_not_lose_the_sweep(window, tmp_path, monkeypatch):
    def broken():
        raise RuntimeError('plot failed')

    monkeypatch.setattr(window, 'plot_ZT', broken)
    window.run_analysis()
    assert (tmp_path / 'A1.txt').exists()
    assert len(window.errors) == 1


def test_non_latin_id_close_frequencies_and_metadata(window, tmp_path):
    window.ui.amostra_id.setText('10 k\u03a9')
    window.ui.plainTextEdit.setPlainText('first line\n5 5 5 5 5\n25 \u00b0C')
    window.ui.spinbox_banda.setValue(4)
    window.run_analysis()
    assert window.errors == []
    path = tmp_path / '10 k\u03a9.txt'
    data = np.genfromtxt(path, encoding='utf-8')
    assert data.shape == (3, 5)
    assert data[:, 0].tolist() == FREQ
    text = path.read_text(encoding='utf-8')
    for line in ('#num_points 3', '#bandwidth 4', '#point_average OFF',
                 '#notes first line | 5 5 5 5 5 | 25 \u00b0C', '#date 2', '#instrument '):
        assert '\n' + line in text
    window.import_data_file(path)
    assert window.ui.amostra_id.text() == '10 k\u03a9'
    assert script.Freq.tolist() == FREQ


def test_import_latin1_file_of_older_version(window, tmp_path):
    path = tmp_path / 'old.txt'
    path.write_bytes('#Sample \u00e1gua\n#d(mm)  1.5\n#D(mm) 10.0 \n#Sweep  LIN \n#Voltage  0.5'
                     '#Freq(Hz)\t Z(ohms)\n1.0000e+02\t1.0000e+03\t-1.0000e+01\t1.0\t1.0\n'
                     .encode('latin-1'))
    window.import_data_file(path)
    assert window.ui.amostra_id.text() == '\u00e1gua'
    assert window.ui.tbox_espessura.text() == '1.5'
    assert window.ui.tbox_diametro.text() == '10.0'
    assert window.ui.var_lin.isChecked()


def test_save_failure_asks_for_another_folder(window, tmp_path, monkeypatch):
    other = tmp_path / 'other'
    other.mkdir()
    real = script.write_measurement

    def write(folder, *args):
        if folder != str(other):
            raise OSError('drive removed')
        return real(folder, *args)

    monkeypatch.setattr(script, 'write_measurement', write)
    monkeypatch.setattr(script.QtGui.QFileDialog, 'getExistingDirectory',
                        lambda *args: str(other))
    window.run_analysis()
    assert len(window.errors) == 1
    assert (other / 'A1.txt').exists()


def test_missing_folder_is_refused_before_the_sweep(window, tmp_path, monkeypatch):
    monkeypatch.setattr(script.QtGui.QMessageBox, 'exec_', lambda self: 0)
    window.ui.LineEdit_SavePath.setText(str(tmp_path / 'missing'))
    assert window.no_blank_fields() is False


def test_connect_without_detecting_first(window, monkeypatch):
    class Manager:
        def open_resource(self, address):
            instrument = FakeInstrument()
            instrument.query = lambda command: 'FAKE,4294A'
            return instrument

    monkeypatch.setattr(script, 'rm', None)
    monkeypatch.setattr(script, 'resource_manager', lambda **kwargs: Manager())
    window.ui.combobox_equipamentos.setEditText('GPIB0::17::INSTR')
    window.instrument_connection()
    assert window.errors == []
    assert window.ui.label_inst_name.text() == 'FAKE,4294A'


def test_no_random_data_button(window):
    assert not hasattr(window.ui, 'btn_plot')
    assert not hasattr(window, 'plot_test')
