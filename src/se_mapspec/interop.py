"""Shared interfaces for mapping interoperability.

Native representations remain authoritative.
Mapping views expose selected information without
asserting semantic equivalence.
"""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

__all__ = [
    "FieldCheck",
    "MappingInspection",
    "MappingView",
    "NativeArtifact",
    "ParseAttempt",
]


@dataclass(frozen=True, slots=True)
class NativeArtifact:
    """Preserved native mapping representation."""

    format: str
    specification_version: str | None
    content: bytes

    @classmethod
    def read(
        cls,
        path: Path,
        *,
        format: str,
        specification_version: str | None = None,
    ) -> NativeArtifact:
        """Read a native artifact from the given file path."""
        return cls(
            format=format,
            specification_version=specification_version,
            content=path.read_bytes(),
        )

    @property
    def digest(self) -> str:
        """Compute the SHA-256 digest of the artifact content."""
        return sha256(self.content).hexdigest()


@dataclass(frozen=True, slots=True)
class MappingView:
    """Selected information from a binary mapping assertion."""

    index: int
    source: str
    relation: str
    target: str
    modifier: str | None = None
    justification: str | None = None


@dataclass(frozen=True, slots=True)
class ParseAttempt:
    """Observed outcome of a parsing attempt.

    WHY: Record the parser's own verdict and messages unchanged,
         so they can be compared with independent observations.
    """

    mode: str
    accepted: bool
    diagnostic: str | None = None
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class FieldCheck:
    """Field names observed in a native artifact, sorted against a specification.

    WHY: Computed by se-mapspec from the native bytes,
         independent of the parser's accept or reject verdict.
    """

    standard: tuple[str, ...] = ()
    nonstandard: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class MappingInspection:
    """Native artifact and observed inspection results."""

    native: NativeArtifact
    parser: str
    mappings: tuple[MappingView, ...]
    parse_attempts: tuple[ParseAttempt, ...] = ()
    projected_fields: tuple[str, ...] = ()
    unprojected_fields: tuple[str, ...] = ()
    metadata_fields: tuple[str, ...] = ()
    missing_required_fields: tuple[str, ...] = ()
    native_metadata_check: FieldCheck | None = None
    native_column_check: FieldCheck | None = None
    native_row_count: int | None = None

    @property
    def accepted_mode(self) -> str | None:
        """Return the first parsing mode that accepted the artifact, if any."""
        for attempt in self.parse_attempts:
            if attempt.accepted:
                return attempt.mode
        return None

    @property
    def rows_not_viewed(self) -> int:
        """Count native data rows with no mapping view (dropped or incomplete)."""
        if self.native_row_count is None:
            return 0
        return self.native_row_count - len(self.mappings)

    @property
    def ok(self) -> bool:
        """Report whether every native row was parsed and viewed with required fields.

        WHY: A parser that drops rows or fills in absent fields has not
             preserved the native assertions, even if it accepted the file.
        """
        return (
            self.accepted_mode is not None
            and not self.missing_required_fields
            and self.rows_not_viewed == 0
        )
