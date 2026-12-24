"""The Windows installer replaces the program and never the user's files."""

import os
import subprocess
import zipfile
from pathlib import Path

import pytest

APP = "ImpedanceAnalyzer4294A-IEB-UFSC"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "install_windows.ps1"

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows installer")


def package(folder, version, names=("_internal/lib.txt", f"{APP}.exe")):
    path = folder / f"{version}.zip"
    with zipfile.ZipFile(path, "w") as target:
        for name in names:
            target.writestr(f"{APP}/{name}", version)
    return path


def install(zip_path, root):
    return subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
         "-Zip", str(zip_path), "-TargetRoot", str(root), "-FilesOnly"],
        capture_output=True, text=True, timeout=120)


def installed_version(root):
    return (root / APP / f"{APP}.exe").read_text(), (root / APP / "_internal" / "lib.txt").read_text()


def test_update_keeps_the_measurements(tmp_path):
    root = tmp_path / "Pasta com acento é"
    root.mkdir()
    assert install(package(tmp_path, "v1"), root).returncode == 0
    (root / APP / "amostra1.txt").write_text("medida")
    (root / APP / "ensaios").mkdir()
    (root / APP / "ensaios" / "amostra2.txt").write_text("medida")
    (root / APP / "_internal" / "obsolete.txt").write_text("v1")

    result = install(package(tmp_path, "v2"), root)

    assert result.returncode == 0, result.stdout + result.stderr
    assert installed_version(root) == ("v2", "v2")
    assert (root / APP / "amostra1.txt").read_text() == "medida"
    assert (root / APP / "ensaios" / "amostra2.txt").read_text() == "medida"
    assert not (root / APP / "_internal" / "obsolete.txt").exists()
    assert [item.name for item in root.iterdir()] == [APP]


@pytest.mark.parametrize("locked", ["_internal/lib.txt", f"{APP}.exe"])
def test_open_program_keeps_the_installed_version(tmp_path, locked):
    root = tmp_path / "programs"
    root.mkdir()
    assert install(package(tmp_path, "v1"), root).returncode == 0
    with open(root / APP / locked):  # Python opens it without sharing deletion
        result = install(package(tmp_path, "v2"), root)
    assert result.returncode == 1
    assert installed_version(root) == ("v1", "v1")
    assert [item.name for item in root.iterdir()] == [APP]


def test_incomplete_package_changes_nothing(tmp_path):
    root = tmp_path / "programs"
    root.mkdir()
    assert install(package(tmp_path, "v1"), root).returncode == 0
    assert install(package(tmp_path, "v2", [f"{APP}.exe"]), root).returncode == 1
    assert installed_version(root) == ("v1", "v1")
