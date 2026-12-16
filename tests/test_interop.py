"""Tests for shared mapping interoperability interfaces."""

from hashlib import sha256
from pathlib import Path

from se_mapspec.interop import (
    MappingInspection,
    MappingView,
    NativeArtifact,
)


def test_native_artifact(tmp_path: Path) -> None:
    path = tmp_path / "example.tsv"
    original = b"# metadata\r\na\tb\r\n"

    path.write_bytes(original)

    artifact = NativeArtifact.read(
        path,
        format="sssom-tsv",
    )

    path.write_bytes(b"changed")

    assert artifact.content == original
    assert artifact.digest == sha256(original).hexdigest()
    assert artifact.specification_version is None


def test_mapping_modifier() -> None:
    positive = MappingView(
        index=0,
        source="a:1",
        relation="skos:exactMatch",
        target="b:2",
    )

    negative = MappingView(
        index=1,
        source="a:1",
        relation="skos:exactMatch",
        target="b:2",
        modifier="Not",
    )

    inspection = MappingInspection(
        native=NativeArtifact("sssom-tsv", None, b"x"),
        parser="test",
        mappings=(positive, negative),
    )

    assert inspection.mappings[0].modifier is None
    assert inspection.mappings[1].modifier == "Not"
