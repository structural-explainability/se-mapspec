# SSSOM Interoperability Example

## Purpose

Inspect an independently developed SSSOM mapping artifact
while preserving its native representation.

## Source

- [SSSOM Python implementation](https://mapping-commons.github.io/sssom-py/)
- [Mapping dataset repository](https://github.com/mapping-commons/mh_mapping_initiative)
- Artifact: `mappings/mp_hp_eye_impc.sssom.tsv`
- [Latest upstream file revision](https://github.com/mapping-commons/mh_mapping_initiative/commit/9cde4f389facdb3a36c9d0765f63b8224a6419ea)
- Revision date: 2025-05-22
- Artifact license: [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)
- Creator: [ORCID 0000-0002-2232-0967](https://orcid.org/0000-0002-2232-0967)
- Mapping provider: [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/)

## Setup

Added SSSOM as an optional dependency in `pyproject.toml`.

Acquired the example artifact:

```powershell
Invoke-WebRequest `
  -Uri "https://raw.githubusercontent.com/mapping-commons/mh_mapping_initiative/master/mappings/mp_hp_eye_impc.sssom.tsv" `
  -OutFile "examples/sssom/mp_hp_eye_impc.sssom.tsv"
```

Computed the artifact hash:

```powershell
Get-FileHash examples/sssom/mp_hp_eye_impc.sssom.tsv -Algorithm SHA256
```

Observed SHA-256:

```text
B3BD039AD77952CA346327CC174002FAAB4F7028BB7E5FA8C67FDF7FA8444F2E
```

Examined embedded license and attribution metadata
to establish redistribution permissions and provenance:

```powershell
Select-String -Path examples/sssom/mp_hp_eye_impc.sssom.tsv -Pattern '^# (license|creator_id|mapping_provider):'
```

The native artifact declares:

| Metadata         | Value                                                                         |
| ---------------- | ----------------------------------------------------------------------------- |
| License          | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)       |
| Creator          | [ORCID 0000-0002-2232-0967](https://orcid.org/0000-0002-2232-0967)            |
| Mapping provider | [International Mouse Phenotyping Consortium](https://www.mousephenotype.org/) |

The declared license permits redistribution of the artifact.
The original artifact is retained with its embedded attribution
and provenance metadata.

## Implementation

The SSSOM adapter uses the existing SSSOM parser
to inspect a native mapping artifact and expose
selected information through the MapSpec interface.

### Inputs

| Input                       | Location                                                         |
| --------------------------- | ---------------------------------------------------------------- |
| Native artifact             | [mp_hp_eye_impc.sssom.tsv](mp_hp_eye_impc.sssom.tsv)             |
| Adapter configuration       | [sssom.toml](../../src/se_mapspec/config/adapters/sssom.toml)    |
| Inspection configuration    | [inspection.toml](inspection.toml)                               |
| Inspection configuration    | [inspection-mp_hp_eye_impc.toml](inspection-mp_hp_eye_impc.toml) |
| Adapter implementation      | [sssom.py](../../src/se_mapspec/adapters/sssom.py)               |
| Shared inspection interface | [interop.py](../../src/se_mapspec/interop.py)                    |
| Inspection command          | [inspect.py](../../src/se_mapspec/commands/inspect.py)           |

### Configurations

| Configuration                    | Parsing modes              | Result                                  |
| -------------------------------- | -------------------------- | --------------------------------------- |
| `inspection.toml`                | `["strict"]`               | `output/inspection.json`                |
| `inspection-mp_hp_eye_impc.toml` | `["strict", "permissive"]` | `output/inspection-mp_hp_eye_impc.json` |

Paths in a configuration resolve relative to the configuration file.

### Parsing Policy

The inspection configuration declares
which parsing modes to attempt and in what order.
Inspection stops at the first mode that accepts the artifact.

Strict parsing only:

```toml
[parsing]
modes = ["strict"]
```

Permissive parsing only:

```toml
[parsing]
modes = ["permissive"]
```

Strict parsing followed by permissive parsing if necessary:

```toml
[parsing]
modes = ["strict", "permissive"]
```

With `sssom-py` 0.4.23, strict parsing rejects this artifact
because of an inverted metadata check in the parser,
not because of nonstandard metadata in the artifact.
See the [development record](../../docs/en/interoperability/sssom.md).
Strict-only inspection therefore exits with status 1.

### Execute

Inspect the native artifact to evaluate whether MapSpec
can preserve the original representation and expose
mapping assertions using an existing external parser.

Run from the repository root.

Dry run (writes nothing):

```powershell
uv run se_mapspec inspect examples/sssom/inspection-mp_hp_eye_impc.toml
```

Write the result file, replacing any existing result:

```powershell
uv run se_mapspec inspect examples/sssom/inspection-mp_hp_eye_impc.toml --write
```

The command reports:

- Configuration and native artifact paths.
- Native artifact SHA-256 digest.
- Parser identity and version.
- Each parsing attempt, with the parser's diagnostic and warnings.
- Native metadata keys and columns, standard and nonstandard.
- Mapping views produced, out of native data rows.
- First five mapping views.
- Native fields not projected into the mapping view.
- The result path written, or that would be written.

### Exit Status

| Status | Meaning                                                                  |
| ------ | ------------------------------------------------------------------------ |
| 0      | A declared mode accepted the artifact; every native row produced a view. |
| 1      | Every mode rejected it, required fields were missing, or rows were lost. |
| 2      | Configuration, input, or optional dependency missing or invalid.         |

### Result

The JSON result records the configuration and native artifact digests,
tool versions, every parsing attempt, native field checks,
projection coverage, and all mapping views.
Results contain no timestamps: the same inputs and tools
produce the same bytes.

These observations support evaluation of artifact
preservation and mapping inspection capabilities.
