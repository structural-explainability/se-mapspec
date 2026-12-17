"""Command-line interface for se-mapspec.

Argument parsing lives here; command behavior lives in se_mapspec.commands.

CLI DESIGN
    - Organize commands by operation, not mapping specification.
    - Use conventional configuration filenames as defaults.
    - Accept optional positional paths to override defaults.
    - Provide short aliases for frequently used operations.
    - Report the configuration path being used.
    - Report missing configuration files with clear corrective guidance.
    - Resolve paths within configurations relative to the configuration file.
    - Never silently overwrite native artifacts or existing results.

INTEROPERABILITY COMMANDS

    Command       Alias    Default configuration   Status
    -----------   -----    ---------------------   -----------
    inspect       i        inspection.toml         Implemented
    validate      v        validation.toml         Planned
    compare       c        comparison.toml         Planned
    translate     t        translation.toml        Planned
    compose                composition.toml        Planned
    capabilities           None required           Implemented

WRITING RESULTS
    Operations are dry runs unless --write (-w) is given.
    A dry run reports the result path it would create or replace.
    With --write, the result file named in [output].path is written,
    replacing any existing result, and the command says which.

    uv run se-mapspec i examples/sssom/inspection.toml --write

EXIT STATUS
    0  Success.
    1  The operation ran and the input was rejected or failed checks.
    2  Usage error, or a missing or invalid configuration.

DEFAULT USAGE
    Configuration files are resolved from the current working directory.

    uv run se-mapspec inspect
    uv run se-mapspec validate
    uv run se-mapspec compare
    uv run se-mapspec translate
    uv run se-mapspec compose
    uv run se-mapspec capabilities

SHORT USAGE
    uv run se-mapspec i
    uv run se-mapspec v
    uv run se-mapspec c
    uv run se-mapspec t

EXPLICIT CONFIGURATION OVERRIDES
    uv run se-mapspec i examples/sssom/inspection.toml
    uv run se-mapspec v examples/sssom/validation.toml
    uv run se-mapspec c examples/sssom/comparison.toml
    uv run se-mapspec t examples/sssom/translation.toml

OPERATION RESPONSIBILITIES
    inspect:      Examine native mapping representations.
    validate:     Assess conformance to declared specifications.
    compare:      Compare mapping representations and their contents.
    translate:    Translate between mapping specifications.
    compose:      Compose mappings where their semantics permit.
    capabilities: Discover supported specifications and operations.

EXISTING COMMANDS
    uv run se-mapspec validate-schema [--path alignment-schema.toml] [--strict]
    uv run se-mapspec validate-alignment --path examples/alignment.toml [--strict]
    uv run se-mapspec check-version [--require-tag]

HELP
    uv run se-mapspec --help
    uv run se-mapspec <command> --help
"""

import argparse
from collections.abc import Callable, Sequence
from pathlib import Path

from se_mapspec.commands import (
    capabilities,
    check_version,
    inspect,
    validate_alignment,
    validate_schema,
)

__all__ = ["build_parser", "main"]

CommandFunc = Callable[[argparse.Namespace], int]
EXIT_NO_COMMAND = 2


def _run_check_version(args: argparse.Namespace) -> int:
    """Check the release version without changing repository files."""
    return check_version.run(require_tag=args.require_tag)


def _run_validate_schema(args: argparse.Namespace) -> int:
    """Check the internal consistency of an alignment schema."""
    return validate_schema.run(path=args.path, strict=args.strict)


def _run_validate_alignment(args: argparse.Namespace) -> int:
    """Validate declared alignment record structure."""
    return validate_alignment.run(
        path=args.path,
        schema_path=args.schema_path,
        strict=args.strict,
    )


def _run_inspect(args: argparse.Namespace) -> int:
    """Inspect a native mapping artifact named by a configuration."""
    return inspect.run(config_path=args.config, write=args.write)


def _run_capabilities(_args: argparse.Namespace) -> int:
    """Report supported specifications and operations."""
    return capabilities.run()


def build_parser() -> argparse.ArgumentParser:
    """Construct the MapSpec command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="se-mapspec",
        description="Validate MapSpec alignment schemas and structural mapping records.",
    )
    subparsers = parser.add_subparsers(dest="command")

    inspect_parser = subparsers.add_parser(
        "inspect",
        aliases=["i"],
        help="Inspect a native mapping artifact (dry run unless --write).",
    )
    inspect_parser.add_argument(
        "config",
        nargs="?",
        type=Path,
        default=None,
        help=f"Inspection configuration; defaults to ./{inspect.DEFAULT_CONFIG}.",
    )
    inspect_parser.add_argument(
        "-w",
        "--write",
        action="store_true",
        help="Write the result file, replacing any existing result.",
    )
    inspect_parser.set_defaults(func=_run_inspect)

    capabilities_parser = subparsers.add_parser(
        "capabilities",
        help="List supported specifications, adapters, and operations.",
    )
    capabilities_parser.set_defaults(func=_run_capabilities)

    version_parser = subparsers.add_parser(
        "check-version",
        help="Compare CITATION.cff with the pyproject fallback version and optional Git tag.",
    )
    version_parser.add_argument(
        "--require-tag", action="store_true", help="Also require a matching Git tag."
    )
    version_parser.set_defaults(func=_run_check_version)

    schema_parser = subparsers.add_parser(
        "validate-schema", help="Check alignment-schema.toml internal consistency."
    )
    schema_parser.add_argument(
        "--path",
        type=Path,
        default=None,
        help="Schema path; defaults to the canonical schema.",
    )
    schema_parser.add_argument(
        "--strict", action="store_true", help="Treat any warnings as errors."
    )
    schema_parser.set_defaults(func=_run_validate_schema)

    alignment_parser = subparsers.add_parser(
        "validate-alignment", help="Validate one or more [[alignment]] tables."
    )
    alignment_parser.add_argument(
        "--path", type=Path, required=True, help="TOML file with alignment records."
    )
    alignment_parser.add_argument(
        "--schema-path",
        type=Path,
        default=None,
        help="Alternative alignment schema path.",
    )
    alignment_parser.add_argument(
        "--strict", action="store_true", help="Treat any warnings as errors."
    )
    alignment_parser.set_defaults(func=_run_validate_alignment)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch a CLI command and return its exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    func: CommandFunc | None = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return EXIT_NO_COMMAND
    return func(args)


if __name__ == "__main__":
    raise SystemExit(main())
