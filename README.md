# se-mapspec

<!--
REQ: This README is shown on PyPI; use full URLs, never relative links.
REQ: Python and license badges read from PyPI (shields.io pypi/pyversions, pypi/l).
REQ: Badge only workflows with their own triggers; a workflow that runs
     only through workflow_call shows "no status".
-->

[![PyPI](https://img.shields.io/pypi/v/se-mapspec?logo=pypi&label=pypi)](https://pypi.org/project/se-mapspec/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://structural-explainability.github.io/se-mapspec/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/structural-explainability/se-mapspec)
[![Python versions](https://img.shields.io/pypi/pyversions/se-mapspec?logo=python)](https://github.com/structural-explainability/se-mapspec/blob/main/pyproject.toml)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-2F80ED)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-purple)](https://zensical.org/)
[![License](https://img.shields.io/pypi/l/se-mapspec?color=yellow)](https://github.com/structural-explainability/se-mapspec/blob/main/LICENSE)

[![CI](https://github.com/structural-explainability/se-mapspec/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/structural-explainability/se-mapspec/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/deploy-zensical.yml)
[![Release](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi.yml)
[![Release-Versions](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi-versions.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/release-pypi-versions.yml)
[![Links](https://github.com/structural-explainability/se-mapspec/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-mapspec/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/structural-explainability/se-mapspec/security)

> Inspect and work with mappings across different standards
> while preserving the original mapping artifacts.

## MapSpec

Mappings describe how entities, concepts, or structures in one
system correspond to those in another.

Different communities have developed different standards for
expressing these relationships.

MapSpec provides a common interface for working with these
mapping representations while respecting their individual
standards, structures, and limitations.

## Applications

Use MapSpec to investigate questions such as:

- What mappings does this file contain?
- Does the native parser accept the file?
- Do different parsing modes produce different results?
- Which fields conform to the native specification?
- Which information can be represented in a shared mapping view?
- What information remains specific to the original representation?

The original artifact remains authoritative and unchanged.

## Approach

MapSpec uses adapters to work with individual mapping standards.

Each adapter understands its native representation and exposes
mappings through a common interface.

For example, an ontology mapping might express the following:

| Field         | Example                        |
| ------------- | ------------------------------ |
| Source        | `A:123`                        |
| Relation      | `skos:exactMatch`              |
| Target        | `B:456`                        |
| Justification | `semapv:ManualMappingCuration` |
| Modifier      | None                           |

The shared mapping view makes selected information accessible
across representations.

Native fields outside the shared view are reported.
The original artifact is preserved byte for byte.

A mapping assertion records a claimed correspondence.
Establishing whether that correspondence is justified is a
separate investigation.

## Identifiers and Identity

MapSpec distinguishes three concepts:

- **Identifier equality:** Two identifiers have the same value
  under a specified comparison rule.
- **Reference equality:** Two references resolve to the same
  referent within a declared context.
- **Entity identity:** Two occurrences represent the same entity
  under a declared identity criterion.

Source and target identifiers may be equal or different.

| Source    | Target    | Entity identity from identifiers alone |
| --------- | --------- | -------------------------------------- |
| `ABC:123` | `ABC:123` | Undetermined                           |
| `ABC:123` | `XYZ:456` | Undetermined                           |

Equal identifiers may occur in independently defined systems,
different versions, or different contexts.

Different identifiers may refer to the same entity.

Determining entity identity requires appropriate identifier
semantics, scope, evidence, and identity criteria.

## Native MapSpec Alignments

MapSpec also defines a native TOML representation for declaring
structural correspondences between independently defined systems.

An alignment records source and target identifiers, a relation,
confidence, the method used to establish the correspondence,
and human validation status.

The [alignment schema](https://github.com/structural-explainability/se-mapspec/blob/main/alignment-schema.toml)
defines the supported fields, values, and constraints.

Native schema and alignment validation are available without
installing an external adapter.

## Adapters

Install the adapter for the mapping standard you use.

| Standard                                          | Python package                                                                    | Description                                      |
| ------------------------------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------------ |
| [SSSOM](https://mapping-commons.github.io/sssom/) | [se-adapter-sssom](https://github.com/structural-explainability/se-adapter-sssom) | Simple Standard for Sharing Ontological Mappings |

Adapters are distributed independently and discovered automatically.

## Quick start

These examples use [uv](https://docs.astral.sh/uv/).
MapSpec requires Python 3.14 or later.

### 1. Install an adapter

From your Python project directory, install the adapter.
It also installs MapSpec.

To start a new project first:

```shell
uv init --python 3.14 my-mappings
cd my-mappings
```

Then install the adapter:

```shell
uv add se-adapter-sssom
```

### 2. Check available capabilities

```shell
uv run se-mapspec capabilities
```

Review the available specifications and installed adapters.

### 3. Download an example

The [SSSOM examples](https://github.com/structural-explainability/se-adapter-sssom/tree/main/examples)
include an independently developed mapping dataset from the
International Mouse Phenotyping Consortium.

The dataset contains 47 mappings between mouse and human
phenotype ontology terms.

Download both files into your current project directory:

- [Mapping dataset](https://raw.githubusercontent.com/structural-explainability/se-adapter-sssom/main/examples/mp_hp_eye_impc.sssom.tsv)
- [Inspection configuration](https://raw.githubusercontent.com/structural-explainability/se-adapter-sssom/main/examples/inspection.toml)

Using PowerShell:

```powershell
$base = "https://raw.githubusercontent.com/structural-explainability/se-adapter-sssom/main/examples"

Invoke-WebRequest "$base/mp_hp_eye_impc.sssom.tsv" -OutFile "mp_hp_eye_impc.sssom.tsv"

Invoke-WebRequest "$base/inspection.toml" -OutFile "inspection.toml"
```

The configuration specifies the adapter, input file, parsing modes,
and result destination.

Paths are resolved relative to the configuration file.

### 4. Inspect the mappings

```shell
uv run se-mapspec inspect
```

By default, MapSpec looks for `inspection.toml` in the
current directory.

Review the parsing attempts, native field checks,
mapping counts, and fields outside the shared mapping view.

To inspect a different configuration, provide its path.

```shell
uv run se-mapspec inspect path/to/inspection.toml
```

### 5. Save the results

Inspection is a dry run by default.

```shell
uv run se-mapspec inspect --write
```

The example writes its results to
`output/inspection.json`.

The `--write` option creates or replaces the configured result file.
The native mapping file remains unchanged.

## Inspection Results

An inspection can report:

- Native parser acceptance or rejection.
- Warnings associated with each parsing mode.
- Native metadata and column checks.
- Native row counts and mapping view counts.
- Mappings that could not be represented.
- Fields outside the shared mapping view.
- Known adapter limitations.

Parser acceptance, schema conformance, and mapping completeness
are distinct findings.

## Commands

| Command              | Purpose                                          | Status    |
| -------------------- | ------------------------------------------------ | --------- |
| `capabilities`       | List available specifications and adapters       | Available |
| `inspect`            | Examine a native mapping representation          | Available |
| `validate-schema`    | Check the native MapSpec alignment schema        | Available |
| `validate-alignment` | Validate native MapSpec alignment records        | Available |
| `check-version`      | Check package and release metadata               | Available |
| `validate`           | Check conformance to external specifications     | Planned   |
| `compare`            | Compare mapping representations                  | Planned   |
| `translate`          | Express mappings in another representation       | Planned   |
| `compose`            | Derive mappings under declared composition rules | Planned   |

For command-line help, run:

```shell
uv run se-mapspec --help
```

## Extending MapSpec

Support for additional mapping standards is provided through
independently distributed Python adapters.

Adapters implement the shared MapSpec interface,
declare their capabilities and limitations,
and register through Python entry points.

See [se-adapter-sssom](https://github.com/structural-explainability/se-adapter-sssom)
for a reference implementation.

## Structural Explainability

MapSpec is part of the
[Structural Explainability](https://github.com/structural-explainability)
research program investigating identity, correspondence,
preservation, and the evidence supporting defensible judgments.

MapSpec and IdentityOps address complementary research questions.

| Project                                                                     | Research question                                                                   |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| [MapSpec](https://github.com/structural-explainability/se-mapspec)          | How can correspondence be expressed, represented, and exchanged across systems?     |
| [IdentityOps](https://github.com/structural-explainability/se-identity-ops) | What identity judgments are authorized by declared criteria and available evidence? |

MapSpec permits the expression of a correspondence.
IdentityOps can investigate what identity judgments that
correspondence and its supporting evidence authorize.

## Annotations

[.annotations/annotations.md](https://github.com/structural-explainability/se-mapspec/blob/main/.annotations/annotations.md)

## Changelog

[CHANGELOG.md](https://github.com/structural-explainability/se-mapspec/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/structural-explainability/se-mapspec/blob/main/CITATION.cff)

## Contributing

See [CONTRIBUTING.md](https://github.com/structural-explainability/se-mapspec/blob/main/CONTRIBUTING.md)
for development setup, validation, and contribution instructions.

## Documentation

- [Documentation](https://structural-explainability.github.io/se-mapspec/)

## License

[MIT](https://github.com/structural-explainability/se-mapspec/blob/main/LICENSE)

## Manifest

[SE_MANIFEST.toml](https://github.com/structural-explainability/se-mapspec/blob/main/SE_MANIFEST.toml)
