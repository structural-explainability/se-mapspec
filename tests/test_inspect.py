"""Tests for inspection configuration and the inspect and capabilities commands.

These use the toy adapter from conftest.py; adapters for real
specifications are tested in their own repositories.
"""

from hashlib import sha256
import json
from pathlib import Path

import pytest

from se_mapspec.adapters import Discovery
from se_mapspec.cli import main
from se_mapspec.configuration import ConfigError, load_inspection_config


def write_config(
    folder: Path,
    *,
    modes: str = '["strict", "permissive"]',
    input_path: str = "artifact.toy.tsv",
    output_path: str = "output/result.json",
    adapter: str = "toy",
) -> Path:
    path = folder / "inspection.toml"
    path.write_text(
        "config_version = 1\n"
        f'[inspection]\nadapter = "{adapter}"\n'
        f'[input]\npath = "{input_path}"\n'
        f"[parsing]\nmodes = {modes}\n"
        f'[output]\npath = "{output_path}"\n',
        encoding="utf-8",
    )
    return path


# === CONFIGURATION ===


def test_inspection_config_resolves_paths_relative_to_file(tmp_path: Path) -> None:
    config = load_inspection_config(write_config(tmp_path))
    assert config.adapter == "toy"
    assert config.modes == ("strict", "permissive")
    assert config.input_path == tmp_path.resolve() / "artifact.toy.tsv"
    assert config.output_path == tmp_path.resolve() / "output" / "result.json"


@pytest.mark.parametrize(
    "modes",
    ["[]", '["fast"]', '["strict", "strict"]', '"strict"', "[true, false]"],
)
def test_inspection_config_rejects_bad_modes(tmp_path: Path, modes: str) -> None:
    with pytest.raises(ConfigError, match="modes"):
        load_inspection_config(write_config(tmp_path, modes=modes))


def test_inspection_config_requires_output(tmp_path: Path) -> None:
    path = tmp_path / "inspection.toml"
    path.write_text(
        'config_version = 1\n[inspection]\nadapter = "toy"\n'
        '[input]\npath = "a.tsv"\n[parsing]\nmodes = ["strict"]\n',
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match=r"\[output\]"):
        load_inspection_config(path)


def test_inspection_config_requires_known_version(tmp_path: Path) -> None:
    path = write_config(tmp_path)
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            "config_version = 1", "config_version = 9"
        ),
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match="config_version"):
        load_inspection_config(path)


# === INSPECT COMMAND ===


@pytest.mark.usefixtures("toy_installed")
def test_inspect_dry_run_writes_nothing(toy_sample: Path) -> None:
    config = write_config(toy_sample.parent)
    assert main(["inspect", str(config)]) == 0
    assert not (toy_sample.parent / "output").exists()


@pytest.mark.usefixtures("toy_installed")
def test_inspect_write_creates_then_replaces(
    toy_sample: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = write_config(toy_sample.parent)
    result_path = toy_sample.parent / "output" / "result.json"

    assert main(["i", str(config), "--write"]) == 0
    assert "Created" in capsys.readouterr().out
    first = result_path.read_bytes()

    assert main(["i", str(config), "-w"]) == 0
    assert "Replaced" in capsys.readouterr().out
    assert result_path.read_bytes() == first  # WHY: Results are deterministic.
    assert b"\r\n" not in first

    data = json.loads(first)
    assert data["result_version"] == 2
    assert data["outcome"] == "accepted"
    assert data["native"]["path"] == "artifact.toy.tsv"
    assert data["native"]["sha256"] == sha256(toy_sample.read_bytes()).hexdigest()
    assert data["adapter"]["distribution"] == "se-adapter-toy"
    assert data["adapter"]["version"] == "1.0.0"
    assert data["parsing"]["accepted_mode"] == "strict"
    assert data["mappings"]["count"] == 2


@pytest.mark.usefixtures("toy_installed")
def test_inspect_strict_rejection_exits_rejected(toy_sample: Path) -> None:
    toy_sample.write_text(
        "# extra\n" + toy_sample.read_text(encoding="utf-8"), encoding="utf-8"
    )
    config = write_config(toy_sample.parent, modes='["strict"]')
    assert main(["inspect", str(config)]) == 1


@pytest.mark.usefixtures("toy_installed")
def test_inspect_permissive_after_strict(
    toy_sample: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    toy_sample.write_text(
        "# extra\n" + toy_sample.read_text(encoding="utf-8"), encoding="utf-8"
    )
    assert main(["inspect", str(write_config(toy_sample.parent))]) == 0
    out = capsys.readouterr().out
    assert "Parse strict: rejected" in out
    assert "Accepted mode: permissive" in out


def test_inspect_missing_default_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["inspect"]) == 2


@pytest.mark.usefixtures("toy_installed")
def test_inspect_default_config_in_working_directory(
    toy_sample: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_config(toy_sample.parent)
    monkeypatch.chdir(toy_sample.parent)
    assert main(["i"]) == 0


@pytest.mark.usefixtures("toy_installed")
def test_inspect_invalid_config_exits_usage(tmp_path: Path) -> None:
    assert main(["inspect", str(write_config(tmp_path, modes='["fast"]'))]) == 2


@pytest.mark.usefixtures("toy_installed")
def test_inspect_missing_input_exits_usage(tmp_path: Path) -> None:
    config = write_config(tmp_path, input_path="missing.tsv")
    assert main(["inspect", str(config)]) == 2


@pytest.mark.usefixtures("toy_installed")
def test_inspect_adapter_not_installed(
    toy_sample: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = write_config(toy_sample.parent, adapter="sssom")
    assert main(["inspect", str(config)]) == 2
    out = capsys.readouterr().out
    assert "no installed adapter 'sssom'" in out
    assert "uv add se-adapter-sssom" in out


# === CAPABILITIES COMMAND ===


@pytest.mark.usefixtures("toy_installed")
def test_capabilities_lists_installed_adapters(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["capabilities"]) == 0
    out = capsys.readouterr().out
    assert "Adapter: toy" in out
    assert "distribution: se-adapter-toy 1.0.0" in out


def test_capabilities_with_no_adapters(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        "se_mapspec.commands.capabilities.discover_adapters",
        lambda: Discovery(adapters={}, problems=("bad adapter",)),
    )
    assert main(["capabilities"]) == 0
    out = capsys.readouterr().out
    assert "Adapters: none installed" in out
    assert "WARNING: bad adapter" in out
