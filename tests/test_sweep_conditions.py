"""Conditions of the sweep, with a simulated 4294A left in a bad state.

The behaviour follows the Programming Manual 04294-90061: POWE, STAR and STOP set
the nearest limit when out of range (pages 403, 444, 446), STAR and STOP apply to
the current sweep parameter, and SING needs an internal trigger to start (page 73).
"""

import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pytest
from PyQt5 import QtWidgets

import script

LIMITS = {'FREQ': (40, 110e6), 'OLEV': (0.005, 1), 'DCB': (-40, 40)}


class Simulated4294A:
    def __init__(self):
        self.timeout = 1000
        self.commands = []
        self.state = {'SWPP': 'DCB', 'DCO': 'ON', 'TRGS': 'EXT', 'POWE': 0.5, 'STAR': 0, 'STOP': 0}
        self.sweep = None

    def write(self, command):
        self.commands.append(command)
        name, _, value = command.partition(' ')
        state = self.state
        if name in ('STAR', 'STOP', 'POWE'):
            low, high = LIMITS['OLEV' if name == 'POWE' else state['SWPP']]
            value = min(max(float(value), low), high)
        if name == 'SWPP' and value != state['SWPP']:
            state['STAR'], state['STOP'] = LIMITS[value]
        if name == 'SING':
            self.sweep = dict(state)
        elif name in state:
            state[name] = value

    def query(self, command):
        if command == 'OUTPERRO?':
            return '0,"No error"'
        return {'POIN?': '2', 'POWE?': '%.5E' % self.state['POWE']}.get(command, '1')

    def query_ascii_values(self, command):
        if command == 'OUTPSWPRM?':
            return [self.sweep['STAR'], self.sweep['STOP']]
        return [1000.0, 0.0, 2000.0, 0.0]


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = script.StartQT4()
    window.errors = []
    monkeypatch.setattr(window, 'show_error', lambda *args: window.errors.append(args))
    monkeypatch.setattr(script, 'instrument', Simulated4294A())
    window.ui.LineEdit_SavePath.setText(str(tmp_path))
    window.ui.amostra_id.setText('A1')
    window.ui.spin_freq_inicial.setValue(100)
    window.ui.spin_freq_final.setValue(1000)
    yield window
    window.close()
    app.processEvents()


def test_sweep_is_in_frequency_without_dc_bias(window):
    window.run_analysis()
    assert window.errors == []
    sweep = script.instrument.sweep
    assert (sweep['SWPP'], sweep['DCO']) == ('FREQ', 'OFF')
    assert (sweep['STAR'], sweep['STOP']) == (100, 1000)
    assert script.Freq.tolist() == [100, 1000]


def test_trigger_is_internal_when_the_sweep_starts(window):
    window.run_analysis()
    assert script.instrument.sweep['TRGS'] == 'INT'


@pytest.mark.parametrize('average, state', [(True, 'ON'), (False, 'OFF')])
def test_average_does_not_touch_the_statistics_display(window, average, state):
    # MEASTAT is the statistics display (page 349); the average is PAVER (page 396)
    window.ui.checkbox_ptavg.setChecked(average)
    window.ui.spin_ptavg.setValue(8)
    window.run_analysis()
    commands = script.instrument.commands
    assert 'PAVERFACT 8' in commands and 'PAVER %s' % state in commands
    assert [c for c in commands if c.startswith('MEASTAT')] == []


def test_voltage_is_limited_to_the_oscillator_range(window):
    field = window.ui.spinbox_tensao
    assert field.value() == 0.5
    field.setValue(10)
    assert field.value() == 1
    field.setValue(0)
    assert field.value() == 0.005


def test_file_has_the_voltage_read_from_the_instrument(window, tmp_path):
    window.ui.spinbox_tensao.setMaximum(42)
    window.ui.spinbox_tensao.setValue(10)
    window.run_analysis()
    assert window.errors == []
    path = tmp_path / 'A1.txt'
    assert '\n#Voltage  1.0\n' in path.read_text(encoding='utf-8')
    window.import_data_file(path)
    assert window.errors == [] and len(script.Freq) == 2


@pytest.mark.parametrize('sample', ['sample1.txt', 'sample2.txt', 'sample3.txt'])
def test_files_of_older_versions_are_still_read(window, sample):
    window.import_data_file(os.path.join(ROOT, 'samples', sample))
    assert window.errors == []
    assert len(script.Freq) == window.ui.num_pontos.value() > 2


def test_table_shows_every_column(window):
    # Qt draws an empty cell for the number types of numpy
    window.ui.tbox_diametro.setText('10')
    window.ui.tbox_espessura.setText('1')
    window.run_analysis()
    assert window.errors == []
    view = window.ui.tableView
    delegate, model = view.itemDelegate(), view.model()
    shown = [
        delegate.displayText(model.index(0, column).data(), view.locale())
        for column in range(5)
    ]
    assert '' not in shown
