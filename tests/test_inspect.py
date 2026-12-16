"""Tests for configuration loading, SSSOM inspection, and the inspect command."""

from dataclasses import replace
import json
from pathlib import Path
import shutil

import pytest

from se_mapspec.adapters.sssom import inspect_sssom
from se_mapspec.cli import main
from se_mapspec.configuration import (
    ConfigError,
    _check_projection,
    adapter_ids,
    load_adapter_config,
    load_inspection_config,
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_TSV = ROOT / "examples" / "sssom" / "mp_hp_eye_impc.sssom.tsv"
EXAMPLE_SHA256 = "b3bd039ad77952ca346327cc174002faab4f7028bb7e5fa8c67fdf7fa8444f2e"


def write_config(
    folder: Path,
    *,
    modes: str = '["strict", "permissive"]',
    input_path: str = "artifact.sssom.tsv",
    output_path: str = "output/result.json",
    adapter: str = "sssom",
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


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    shutil.copyfile(EXAMPLE_TSV, tmp_path / "artifact.sssom.tsv")
    return tmp_path


# === CONFIGURATION ===


def test_inspection_config_resolves_paths_relative_to_file(workspace: Path) -> None:
    config = load_inspection_config(write_config(workspace))
    assert config.adapter == "sssom"
    assert config.modes == ("strict", "permissive")
    assert config.input_path == workspace.resolve() / "artifact.sssom.tsv"
    assert config.output_path == workspace.resolve() / "output" / "result.json"


@pytest.mark.parametrize(
    "modes",
    ["[]", '["fast"]', '["strict", "strict"]', '"strict"', "[true, false]"],
)
def test_inspection_config_rejects_bad_modes(workspace: Path, modes: str) -> None:
    with pytest.raises(ConfigError, match="modes"):
        load_inspection_config(write_config(workspace, modes=modes))


def test_inspection_config_requires_output(workspace: Path) -> None:
    path = workspace / "inspection.toml"
    path.write_text(
        'config_version = 1\n[inspection]\nadapter = "sssom"\n'
        '[input]\npath = "a.tsv"\n[parsing]\nmodes = ["strict"]\n',
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match=r"\[output\]"):
        load_inspection_config(path)


def test_inspection_config_requires_known_version(workspace: Path) -> None:
    path = write_config(workspace)
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            "config_version = 1", "config_version = 9"
        ),
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match="config_version"):
        load_inspection_config(path)


def test_sssom_adapter_config_is_packaged_and_consistent() -> None:
    assert "sssom" in adapter_ids()
    adapter = load_adapter_config("sssom")
    assert adapter.required_projection["subject_id"] == "source"
    assert adapter.optional_projection == {"predicate_modifier": "modifier"}
    assert adapter.parser_distribution == "sssom"


def test_unknown_adapter_is_reported() -> None:
    with pytest.raises(ConfigError, match="Unknown adapter"):
        load_adapter_config("nope")


def test_projection_must_target_view_fields() -> None:
    adapter = load_adapter_config("sssom")
    bad = replace(adapter, optional_projection={"predicate_modifier": "colour"})
    with pytest.raises(ConfigError, match="unknown view fields"):
        _check_projection(bad, "test")


def test_projection_must_provide_source_relation_target() -> None:
    adapter = load_adapter_config("sssom")
    required = dict(adapter.required_projection)
    del required["object_id"]
    with pytest.raises(ConfigError, match="target"):
        _check_projection(replace(adapter, required_projection=required), "test")


# === SSSOM ADAPTER ===


def test_sssom_permissive_after_strict() -> None:
    result = inspect_sssom(EXAMPLE_TSV, modes=("strict", "permissive"))
    assert result.native.digest == EXAMPLE_SHA256
    assert [a.mode for a in result.parse_attempts] == ["strict", "permissive"]
    assert result.accepted_mode == "permissive"
    assert result.ok
    assert len(result.mappings) == 47
    first = result.mappings[0]
    assert (first.source, first.relation, first.target) == (
        "MP:0001289",
        "skos:closeMatch",
        "HP:0007968",
    )
    assert first.justification == "semapv:LexicalMatching"
    assert first.modifier is None


def test_sssom_native_fields_are_all_standard() -> None:
    # OBS: sssom-py 0.4.23 strict mode still rejects this artifact.
    result = inspect_sssom(EXAMPLE_TSV, modes=("strict",))
    assert result.native_metadata_check is not None
    assert result.native_column_check is not None
    assert result.native_metadata_check.nonstandard == ()
    assert result.native_column_check.nonstandard == ()


def test_sssom_reports_nonstandard_metadata(tmp_path: Path) -> None:
    path = tmp_path / "bad.sssom.tsv"
    path.write_text(
        "# mapping_set_id: https://example.org/m\n"
        "# made_up_key: 1\n"
        "subject_id\tpredicate_id\tobject_id\tmapping_justification\n"
        "A:1\tskos:exactMatch\tB:1\tsemapv:ManualMappingCuration\n",
        encoding="utf-8",
    )
    result = inspect_sssom(path, modes=("permissive",))
    assert result.native_metadata_check is not None
    assert result.native_metadata_check.nonstandard == ("made_up_key",)


def test_sssom_missing_required_column(tmp_path: Path) -> None:
    path = tmp_path / "partial.sssom.tsv"
    path.write_text(
        "# mapping_set_id: https://example.org/m\n"
        "# license: https://creativecommons.org/publicdomain/zero/1.0/\n"
        "subject_id\tpredicate_id\tobject_id\n"
        "A:1\tskos:exactMatch\tB:1\n",
        encoding="utf-8",
    )
    result = inspect_sssom(path, modes=("permissive",))
    # OBS: sssom-py 0.4.23 accepts this and fills in mapping_justification.
    #      se-mapspec judges required fields by the native columns.
    assert result.accepted_mode == "permissive"
    assert result.missing_required_fields == ("mapping_justification",)
    assert result.mappings == ()
    assert not result.ok


def test_sssom_dropped_rows_are_counted(tmp_path: Path) -> None:
    path = tmp_path / "blank.sssom.tsv"
    path.write_text(
        "# mapping_set_id: https://example.org/m\n"
        "subject_id\tpredicate_id\tobject_id\tmapping_justification\n"
        "A:1\tskos:exactMatch\tB:1\tsemapv:ManualMappingCuration\n"
        "A:2\tskos:exactMatch\t\tsemapv:ManualMappingCuration\n",
        encoding="utf-8",
    )
    result = inspect_sssom(path, modes=("permissive",))
    assert result.native_row_count == 2
    assert len(result.mappings) == 1
    assert result.rows_not_viewed == 1
    assert not result.ok
    assert any("object_id" in w for w in result.parse_attempts[-1].warnings)


# === INSPECT COMMAND ===


def test_inspect_dry_run_writes_nothing(workspace: Path) -> None:
    config = write_config(workspace)
    assert main(["inspect", str(config)]) == 0
    assert not (workspace / "output").exists()


def test_inspect_write_creates_then_replaces(
    workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config = write_config(workspace)
    result_path = workspace / "output" / "result.json"

    assert main(["i", str(config), "--write"]) == 0
    assert "Created" in capsys.readouterr().out
    first = result_path.read_bytes()

    assert main(["i", str(config), "-w"]) == 0
    assert "Replaced" in capsys.readouterr().out
    assert result_path.read_bytes() == first  # WHY: Results are deterministic.
    assert b"\r\n" not in first

    data = json.loads(first)
    assert data["outcome"] == "accepted"
    assert data["native"]["path"] == "artifact.sssom.tsv"
    assert data["native"]["sha256"] == EXAMPLE_SHA256
    assert data["parsing"]["accepted_mode"] == "permissive"
    assert data["mappings"]["count"] == 47


def test_inspect_strict_only_exits_rejected(workspace: Path) -> None:
    # OBS: Exit 1 reflects sssom-py 0.4.23 strict-mode behavior.
    assert main(["inspect", str(write_config(workspace, modes='["strict"]'))]) == 1


def test_inspect_missing_default_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["inspect"]) == 2


def test_inspect_default_config_in_working_directory(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_config(workspace)
    monkeypatch.chdir(workspace)
    assert main(["i"]) == 0


def test_inspect_invalid_config_exits_usage(workspace: Path) -> None:
    assert main(["inspect", str(write_config(workspace, modes='["fast"]'))]) == 2


def test_inspect_missing_input_exits_usage(workspace: Path) -> None:
    config = write_config(workspace, input_path="missing.tsv")
    assert main(["inspect", str(config)]) == 2


def test_inspect_unknown_adapter_exits_usage(workspace: Path) -> None:
    assert main(["inspect", str(write_config(workspace, adapter="nope"))]) == 2


def test_example_configs_load() -> None:
    for name in ("inspection.toml", "inspection-mp_hp_eye_impc.toml"):
        config = load_inspection_config(ROOT / "examples" / "sssom" / name)
        assert config.input_path == EXAMPLE_TSV.resolve()


# === CAPABILITIES COMMAND ===


def test_capabilities_lists_sssom(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["capabilities"]) == 0
    out = capsys.readouterr().out
    assert "Adapter: sssom" in out
    assert "operations: inspect" in out
