# ImpedanceAnalyze4294A

Interface gráfica em Python/PyQt5 para aquisição, importação e análise de espectros de impedância com o analisador Keysight/Agilent 4294A.

---

## 🇧🇷 PT-BR

### Visão Geral

O **ImpedanceAnalyze4294A** é uma interface desktop baseada no projeto ImpedSpec para controle do analisador de impedância Keysight/Agilent 4294A, aquisição de espectros e visualização de propriedades elétricas de materiais dielétricos e circuitos.

A aplicação permite detectar/conectar o instrumento via VISA, executar calibração aberta/curta, configurar varreduras de frequência, coletar impedância/fase e calcular grandezas derivadas como resistência, capacitância, permissividade real e permissividade imaginária.

### Funcionalidades

- Interface gráfica em PyQt5.
- Ajustes de layout em runtime para evitar rótulos cortados, campos comprimidos e grupos sobrepostos em ambientes PyQt5/Windows.
- Tabela de resultados com área ampliada, linhas alternadas, cabeçalhos compactos e colunas proporcionais.
- Gráficos com margens ajustadas para manter rótulos de eixos visíveis.
- Controles de varredura `Log`/`Linear` alinhados abaixo da coluna de valores numéricos.
- Detecção de instrumentos via VISA/PyVISA. Conectar de novo fecha a conexão anterior; se a nova falhar, a tela mostra `Disconnected`.
- Suporte a simulação por `pyvisa-sim`.
- Conexão com analisador Keysight/Agilent 4294A.
- Calibração **open** e **short** antes da aquisição.
- Configuração de frequência inicial/final, número de pontos, tensão, banda e média.
- Varredura linear ou logarítmica.
- Aquisição de impedância (`Z`) e fase (`Theta`).
- Cálculo de `Zr`, `Zi`, `R`, `C`, `epsilon'` e `epsilon''`.
- Importação de arquivos `.txt` gerados pelo próprio software.
- Visualização de gráficos: permissividade, `R/C`, `Z/Theta` e plano `Zr/Zi`.
- Exportação dos dados medidos em arquivo texto.

### Estrutura

| Arquivo | Descrição |
|---|---|
| `script.py` | Script principal da aplicação e rotinas de aquisição/análise |
| `interface.py` | Interface Python gerada originalmente a partir do arquivo `.ui` e adaptada para PyQt5 |
| `InterfaceImpedSpec.ui` | Layout Qt editável no Qt Designer |
| `requirements.txt` | Dependências Python instaláveis por `pip` |
| `run_windows.bat` | Criação de ambiente virtual, instalação de dependências e execução no Windows |
| `run_linux_mac.sh` | Criação de ambiente virtual, instalação de dependências e execução no Linux/macOS |
| `tests/test_measurement_files.py` | Testes de gravação e importação, com instrumento simulado |
| `tests/test_instrument_wait.py` | Testes da espera pela varredura, com instrumento simulado |
| `tests/test_sweep_conditions.py` | Testes de tensão, polarização e gatilho, com um 4294A simulado |
| `tests/test_instrument_errors.py` | Testes da fila de erros do instrumento, com um 4294A simulado |
| `tests/test_installer.py` | Testes do instalador: atualizar não apaga medições |
| `samples/sample1.txt` | Arquivo de exemplo para importação |
| `samples/sample2.txt` | Arquivo de exemplo para importação |
| `samples/sample3.txt` | Arquivo de exemplo para importação |
| `LICENSE` | Licença GPL-3.0 |

### Dependências

Este projeto roda em Python 3 com PyQt5. As versões do `requirements.txt` são fixas e foram testadas juntas no **Python 3.14 de 64 bits** (mínimo: 3.12):

```text
numpy==2.5.0
matplotlib==3.11.0
PyQt5==5.15.11
pyvisa==1.16.2
pyvisa-py==0.8.1
pyvisa-sim==0.7.1
```

Também é necessário ter os drivers do analisador 4294A instalados e corretamente reconhecidos pelo sistema operacional.

#### Driver VISA

`pyvisa` é apenas a biblioteca Python usada pela aplicação. Para conectar a um instrumento físico, o computador também precisa de um backend/driver VISA instalado no sistema, como **NI-VISA** ou **Keysight IO Libraries Suite**.

Esse driver permite que o sistema operacional detecte e exponha instrumentos GPIB, USB ou LAN para a aplicação. Ele não pode ser instalado pelo `requirements.txt`, porque não é um pacote Python comum; deve ser instalado pelo instalador do fabricante.

O `pyvisa-sim` serve apenas para testes sem instrumento real. Nesse modo simulado, você não precisa de NI-VISA ou Keysight IO Libraries, mas também não haverá comunicação com o 4294A físico.

Recomendação prática:

- Se estiver usando uma interface/adaptador Keysight/Agilent, instale a versão mais recente do **Keysight IO Libraries Suite** compatível com seu Windows.
- Se estiver usando uma interface/adaptador National Instruments, instale a versão mais recente do **NI-VISA** compatível com seu Windows.
- Evite instalar dois backends VISA ao mesmo tempo sem necessidade. Quando isso for inevitável, confirme no utilitário do fabricante qual backend está ativo para GPIB/USB/LAN.

### Instalação

Em ambientes Python 3:

```bash
pip install -r requirements.txt
```

No Fedora, instale os pacotes Qt/VISA necessários ao sistema conforme seu ambiente:

```bash
sudo dnf install python3-qt5
```

Também é necessário ter os drivers VISA do instrumento instalados para conexão com hardware real.

### Execução

```bash
python script.py
```

No Windows, também é possível criar o ambiente virtual, instalar dependências e executar com:

```bat
run_windows.bat
```

Para gerar o executável Windows e o instalador local:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_windows_release.ps1
```

Os artefatos são gerados em `dist/`:

```text
ImpedanceAnalyzer4294A-IEB-UFSC\ImpedanceAnalyzer4294A-IEB-UFSC.exe
ImpedanceAnalyzer4294A-IEB-UFSC-portable.zip
ImpedanceAnalyzer4294A-IEB-UFSC-Setup.bat
install_windows.ps1
```

O instalador `.bat` precisa do `.zip` e do `install_windows.ps1` na mesma pasta. Ele copia o aplicativo para `%LOCALAPPDATA%\Programs\ImpedanceAnalyzer4294A-IEB-UFSC`, cria um atalho na Área de Trabalho e abre o programa em Documentos.

Ao atualizar, só o `.exe` e a pasta `_internal` são trocados: medições salvas na pasta do programa são mantidas. Com o programa aberto, nada é alterado e a versão instalada continua. **Os instaladores gerados antes de 24/12/2026 apagam a pasta inteira:** copie as medições dali antes de usá-los.

Para uma máquina sem internet, baixe as dependências em uma máquina conectada:

```bat
python -m pip download -r requirements.txt -d offline\wheels
```

Copie o repositório inteiro, incluindo a pasta `offline\wheels`, para a máquina do equipamento e execute:

```bat
install_offline_windows.bat
```

As wheels precisam ser compatíveis com a versão e arquitetura do Python instalado na máquina offline. Os pacotes baixados até aqui são para o Python 3.14 de 64 bits; com outra versão, baixe de novo. O guia resumido fica em `offline/README_OFFLINE.md`.

No Linux/macOS:

```bash
./run_linux_mac.sh
```

Para testar sem instrumento físico, habilite o modo de simulação na interface quando o ambiente `pyvisa-sim` estiver configurado.

### Diagnóstico de conexão VISA

Antes de usar a interface com o equipamento real, teste se o Windows está expondo o instrumento para o PyVISA:

```bash
python scripts/visa_diagnostic.py
```

Se aparecer `Could not locate a VISA implementation`, falta instalar um backend VISA do sistema, como Keysight IO Libraries Suite ou NI-VISA. Depois de instalar o driver e conectar o adaptador/instrumento, rode o comando de novo. O recurso esperado para GPIB normalmente terá o formato:

```text
GPIB0::17::INSTR
```

Para testar um endereço específico:

```bash
python scripts/visa_diagnostic.py GPIB0::17::INSTR
```

O teste só está correto quando a resposta de `*IDN?` identifica o analisador Keysight/Agilent 4294A.

#### Conexão Ethernet em `10.1.1.2`

Se o equipamento ou ponte Ethernet/GPIB usa IP fixo `10.1.1.2`, o computador também precisa estar na mesma rede. Configure a placa Ethernet do Windows com um IP livre, por exemplo:

```text
IP:      10.1.1.1
Máscara: 255.255.255.0
Gateway: em branco
DNS:     em branco
```

Depois teste os formatos TCPIP mais comuns:

```bash
python scripts/visa_diagnostic.py --py TCPIP0::10.1.1.2::inst0::INSTR
python scripts/visa_diagnostic.py --py TCPIP0::10.1.1.2::5025::SOCKET
python scripts/visa_diagnostic.py --py TCPIP0::10.1.1.2::gpib0,17::INSTR
```

Se o endereço GPIB do instrumento não for `17`, troque o número no último comando. Na interface, esses endereços aparecem como sugestões e também podem ser digitados manualmente no campo de equipamento.

No momento, `10.1.1.2` é o IP padrão sugerido pela aplicação para a conexão Ethernet. O campo de equipamento é editável, então outro endereço VISA pode ser digitado manualmente quando necessário. Uma melhoria planejada é adicionar um campo dedicado para informar apenas o IP e gerar automaticamente os endereços TCPIP correspondentes.

Se a conexão funcionar, a varredura terminar e a coleta falhar com `UnicodeDecodeError: 'ascii' codec can't decode byte`, atualize para uma versão que use transferência ASCII (`FORM4`) antes de ler `OUTPDTRC?` e `OUTPSWPRM?`. Esse erro ocorre quando o instrumento responde dados binários e o PyVISA tenta interpretá-los como texto.

### Auditoria rápida

Depois de alterações no código, rode:

```bash
python -m py_compile script.py interface.py scripts/smoke_test.py scripts/visa_diagnostic.py
python scripts/smoke_test.py
```

O smoke test abre a interface em modo offscreen, verifica espaçamentos básicos, aciona `File > Import Data`, importa `samples/sample1.txt`, valida `pyvisa-sim` e executa uma aquisição simulada com instrumento falso.

Os testes de gravação e importação usam `pytest` (`pip install pytest`):

```bash
python -m pytest tests
```

### Uso Básico

1. Abra a aplicação com `python script.py`.
2. Detecte os instrumentos VISA disponíveis.
3. Selecione e conecte o analisador 4294A.
4. Execute a calibração **open** e **short** ou pule a calibração quando apropriado para teste.
5. Configure a amostra, faixa de frequência, número de pontos e parâmetros de aquisição.
6. Execute a análise.
7. Visualize os gráficos e salve os dados medidos.

### Análise genérica e geometria da amostra

Os campos `D` e `t` são opcionais. Eles representam a geometria de uma amostra em placas paralelas e só são usados para calcular permissividade (`eps'` e `eps''`).

Para uso genérico, como medições de impedância em placas paralelas, bolhas, eletrólise, células eletroquímicas ou outros arranjos que não devem ser tratados como dielétrico plano padrão, deixe `D` e `t` em branco. A aquisição continuará salvando e exibindo frequência, impedância, fase, resistência, capacitância e os gráficos `Z/Theta`, `R/C` e `Zr/Zi`.

Quando `D` e `t` ficam em branco, o gráfico de permissividade é desabilitado e as colunas `eps'` e `eps''` são salvas como `nan`, pois esses valores dependem de um modelo geométrico.

### Condições da Varredura

- **Tensão do oscilador:** de 5 mVrms a 1 Vrms, em passos de 1 mV, que é a faixa do 4294A (Programming Manual 04294-90061, p. 403). Depois da varredura o programa lê o nível de volta e grava no arquivo o valor lido. **Arquivos antigos com mais de 1 V no cabeçalho:** o instrumento não aplica mais que 1 V; ele ajusta o pedido para o limite mais próximo, então a medida foi feita com 1 Vrms.
- **Polarização CC:** cada varredura desliga a polarização CC (`DCO OFF`) e seleciona varredura em frequência (`SWPP FREQ`). Uma polarização ligada no painel não é mantida.
- **Média:** a opção `Average` liga só a média por ponto (`PAVER` e `PAVERFACT`, p. 396). A estatística na tela do instrumento (`MEASTAT`, p. 349) não é alterada; versões anteriores a ligavam junto com a média. Se ficou ligada, desligue em [Utility] - STATISTICS.
- **Erros do instrumento:** o programa lê a fila de erros do 4294A (`OUTPERRO?`, p. 380) depois da configuração e no fim da varredura e das compensações. Se um comando de configuração for recusado, ele mostra o erro e pergunta se continua. Erro durante a varredura vira aviso depois que os dados foram gravados; erro durante uma compensação faz com que ela não seja dada como concluída.

### Formato dos Dados

Durante a varredura e as calibrações a janela continua respondendo e mostra o tempo decorrido. O botão `Stop waiting` desiste da espera (pede confirmação); sem resposta do instrumento, a espera termina sozinha em 2 horas mais 10 segundos por ponto e por média. Nos dois casos nada é gravado e a conexão é fechada: confira o instrumento e conecte de novo. O instrumento não recebe comando de parada e pode continuar a varredura.

Os arquivos exportados/importados armazenam colunas numéricas de frequência, impedância, fase e grandezas derivadas. A medida é gravada assim que os dados são lidos, antes dos gráficos, em um arquivo com o identificador da amostra. **Uma medida anterior nunca é substituída**: se `A1.txt` já existir, a nova varredura vai para `A1_AAAAMMDD-HHMMSS.txt`. O nome gravado aparece na barra de status. Se a pasta falhar, o programa pede outra.

O texto sai em UTF-8, com dez algarismos significativos. O cabeçalho traz amostra, dimensões, tipo de varredura, tensão lida do instrumento, número de pontos, banda, média, notas, data e identificação do instrumento. Arquivos de versões anteriores, em Latin-1, continuam sendo importados.

Os arquivos `samples/sample*.txt` podem ser usados para validar a importação e os gráficos sem conexão com o equipamento.

### Observações Técnicas

- O código usa `matplotlib` com backend `Qt5Agg`.
- O arquivo `interface.py` veio de uma geração PyQt4 e contém shims de compatibilidade PyQt5. Alterações visuais devem ser feitas em `InterfaceImpedSpec.ui` e regeneradas/portadas para PyQt5.
- `script.py` aplica ajustes visuais após `setupUi()` para ampliar a coluna de parâmetros, encurtar rótulos longos, aumentar o tamanho mínimo da janela e separar os grupos. Ele também esconde partes do layout original que nunca tiveram função: a aba `Program` e a cópia dos ajustes de varredura na aba `Connection`. Elas continuam em `interface.py`.
- O comando de regeneração é:

```bash
pyuic5 InterfaceImpedSpec.ui -o interface.py
```

- Publicações que usem resultados obtidos com este software devem citar o software e os trabalhos associados ao ImpedSpec.
- Revise a compatibilidade de drivers VISA antes de conectar o equipamento em um novo computador.

### Licença

Distribuído sob **GNU General Public License v3.0 ou posterior**. Veja [`LICENSE`](./LICENSE).

---

## 🇺🇸 English

### Overview

**ImpedanceAnalyze4294A** is a desktop GUI based on the ImpedSpec project for controlling the Keysight/Agilent 4294A impedance analyzer, acquiring impedance spectra, and visualizing electrical properties of dielectric materials and circuits.

The application can detect/connect the instrument through VISA, run open/short calibration, configure frequency sweeps, acquire impedance/phase data, and compute derived quantities such as resistance, capacitance, real permittivity and imaginary permittivity.

### Features

- PyQt5 graphical interface.
- Runtime layout adjustments to prevent clipped labels, squeezed fields, and overlapping groups in PyQt5/Windows environments.
- Results table with expanded viewing area, alternating rows, compact headers, and proportional columns.
- Plots with adjusted margins to keep axis labels visible.
- `Log`/`Linear` sweep controls aligned below the numeric value column.
- Instrument detection through VISA/PyVISA. Connecting again closes the previous connection; if the new one fails, the screen shows `Disconnected`.
- `pyvisa-sim` support.
- Connection to the Keysight/Agilent 4294A impedance analyzer.
- **Open** and **short** calibration before acquisition.
- Start/stop frequency, point count, voltage, bandwidth and averaging configuration.
- Linear or logarithmic sweep.
- Impedance (`Z`) and phase (`Theta`) acquisition.
- Calculation of `Zr`, `Zi`, `R`, `C`, `epsilon'` and `epsilon''`.
- Import of `.txt` files generated by the software.
- Plot views for permittivity, `R/C`, `Z/Theta` and the `Zr/Zi` plane.
- Export of measured data to text files.

### Structure

| File | Description |
|---|---|
| `script.py` | Main application script and acquisition/analysis routines |
| `interface.py` | Python UI originally generated from the `.ui` file and adapted for PyQt5 |
| `InterfaceImpedSpec.ui` | Qt layout editable in Qt Designer |
| `requirements.txt` | Python dependencies installable with `pip` |
| `run_windows.bat` | Virtual environment setup, dependency installation and Windows launcher |
| `run_linux_mac.sh` | Virtual environment setup, dependency installation and Linux/macOS launcher |
| `tests/test_measurement_files.py` | Save and import tests, with a simulated instrument |
| `tests/test_instrument_wait.py` | Tests of the wait for the sweep, with a simulated instrument |
| `tests/test_sweep_conditions.py` | Tests of voltage, bias and trigger, with a simulated 4294A |
| `tests/test_instrument_errors.py` | Tests of the error queue of the instrument, with a simulated 4294A |
| `tests/test_installer.py` | Installer tests: updating keeps the measurements |
| `samples/sample1.txt` | Sample file for import |
| `samples/sample2.txt` | Sample file for import |
| `samples/sample3.txt` | Sample file for import |
| `LICENSE` | GPL-3.0 license |

### Dependencies

This project runs on Python 3 with PyQt5. The versions in `requirements.txt` are pinned and were tested together on **64-bit Python 3.14** (minimum: 3.12):

```text
numpy==2.5.0
matplotlib==3.11.0
PyQt5==5.15.11
pyvisa==1.16.2
pyvisa-py==0.8.1
pyvisa-sim==0.7.1
```

The 4294A drivers must also be installed and correctly recognized by the operating system.

#### VISA Driver

`pyvisa` is only the Python library used by the application. To connect to a physical instrument, the computer also needs a system VISA backend/driver, such as **NI-VISA** or **Keysight IO Libraries Suite**.

That driver lets the operating system detect and expose GPIB, USB, or LAN instruments to the application. It cannot be installed through `requirements.txt` because it is not a regular Python package; it must be installed with the vendor installer.

`pyvisa-sim` is only for tests without real hardware. In that simulated mode, you do not need NI-VISA or Keysight IO Libraries, but there is also no communication with the physical 4294A.

Practical recommendation:

- If you are using a Keysight/Agilent interface or adapter, install the latest **Keysight IO Libraries Suite** version compatible with your Windows version.
- If you are using a National Instruments interface or adapter, install the latest **NI-VISA** version compatible with your Windows version.
- Avoid installing two VISA backends at the same time unless needed. If that is unavoidable, confirm in the vendor utility which backend is active for GPIB/USB/LAN.

### Installation

In Python 3 environments:

```bash
pip install -r requirements.txt
```

On Fedora, install the system Qt/VISA packages required by your environment:

```bash
sudo dnf install python3-qt5
```

The 4294A VISA drivers are still required for real hardware connections.

### Running

```bash
python script.py
```

On Windows, you can also create the virtual environment, install dependencies and run with:

```bat
run_windows.bat
```

On Linux/macOS:

```bash
./run_linux_mac.sh
```

To test without physical hardware, enable the simulation mode in the interface when `pyvisa-sim` is configured.

### Windows Executable

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_windows_release.ps1
```

The files are created in `dist/`. The `.bat` installer needs the `.zip` and `install_windows.ps1` in the same folder. An update replaces only the `.exe` and the `_internal` folder, so measurements saved in the program folder are kept; if the program is open, nothing changes. **Installers built before 2026-12-24 delete the whole folder:** copy your measurements elsewhere before running them.

### Quick Audit

After code changes, run:

```bash
python -m py_compile script.py interface.py scripts/smoke_test.py
python scripts/smoke_test.py
```

The smoke test opens the interface in offscreen mode, checks basic spacing, triggers `File > Import Data`, imports `samples/sample1.txt`, validates `pyvisa-sim`, and runs a simulated acquisition with a fake instrument.

The save and import tests use `pytest` (`pip install pytest`):

```bash
python -m pytest tests
```

### Basic Use

1. Start the application with `python script.py`.
2. Detect available VISA instruments.
3. Select and connect the 4294A analyzer.
4. Run **open** and **short** calibration, or skip calibration when appropriate for testing.
5. Configure sample data, frequency range, point count and acquisition parameters.
6. Run the analysis.
7. Inspect plots and save measured data.

### Generic Analysis and Sample Geometry

The `D` and `t` fields are optional. They describe a parallel-plate sample geometry and are only used to calculate permittivity (`eps'` and `eps''`).

For generic use, such as impedance measurements with plates, bubbles, electrolysis, electrochemical cells or other setups that should not be treated as a standard flat dielectric sample, leave `D` and `t` blank. The acquisition will still save and display frequency, impedance, phase, resistance, capacitance and the `Z/Theta`, `R/C` and `Zr/Zi` plots.

When `D` and `t` are blank, the permittivity plot is disabled and the `eps'`/`eps''` columns are saved as `nan`, because those values depend on a geometric model.

### Sweep Conditions

- **Oscillator voltage:** 5 mVrms to 1 Vrms, in 1 mV steps, which is the range of the 4294A (Programming Manual 04294-90061, p. 403). After the sweep the program reads the level back and saves the value read. **Older files with more than 1 V in the header:** the instrument never applies more than 1 V; it sets the nearest limit, so the measurement was made at 1 Vrms.
- **DC bias:** every sweep turns the DC bias off (`DCO OFF`) and selects a frequency sweep (`SWPP FREQ`). A bias turned on at the front panel is not kept.
- **Averaging:** the `Average` option turns on only the point averaging (`PAVER` and `PAVERFACT`, p. 396). The statistics display of the instrument (`MEASTAT`, p. 349) is left as it is; older versions turned it on together with the average. If it was left on, turn it off in [Utility] - STATISTICS.
- **Instrument errors:** the program reads the error queue of the 4294A (`OUTPERRO?`, p. 380) after the setup and at the end of the sweep and of the compensations. If a setup command is refused, it shows the error and asks whether to continue. An error during the sweep becomes a warning after the data is saved; an error during a compensation means it is not taken as complete.

### Data Format

During the sweep and the compensations the window keeps responding and shows the elapsed time. The `Stop waiting` button gives up the wait (after a confirmation); if the instrument never answers, the wait ends by itself after 2 hours plus 10 seconds per point and per average. In both cases nothing is saved and the connection is closed: check the instrument and connect again. No stop command is sent, so the instrument may go on sweeping.

Exported/imported files store numeric columns for frequency, impedance, phase and derived quantities. The sweep is saved as soon as the data is read, before plotting, in a file named after the sample ID. **A previous measurement is never replaced**: if `A1.txt` exists, the new sweep goes to `A1_YYYYMMDD-HHMMSS.txt`. The saved name is shown in the status bar. If the folder fails, the program asks for another one.

The text is UTF-8 with ten significant digits. The header holds sample, dimensions, sweep type, voltage read back from the instrument, number of points, bandwidth, averaging, notes, date and instrument identification. Latin-1 files from older versions can still be imported.

The `samples/sample*.txt` files can be used to validate import and plotting without connecting the instrument.

### Technical Notes

- The code uses `matplotlib` with the `Qt5Agg` backend.
- `interface.py` came from a PyQt4 generation and includes PyQt5 compatibility shims. Visual changes should be made in `InterfaceImpedSpec.ui` and regenerated/ported to PyQt5.
- `script.py` applies visual adjustments after `setupUi()` to widen the parameter column, shorten long labels, increase the minimum window size, and separate groups. It also hides parts of the original layout that never had a function: the `Program` tab and the copy of the sweep settings in the `Connection` tab. They remain in `interface.py`.
- Regeneration command:

```bash
pyuic5 InterfaceImpedSpec.ui -o interface.py
```

- Publications using results obtained with this software should cite the software and the related ImpedSpec papers.
- Check VISA driver compatibility before connecting the instrument on a new computer.

### License

Distributed under the **GNU General Public License v3.0 or later**. See [`LICENSE`](./LICENSE).
