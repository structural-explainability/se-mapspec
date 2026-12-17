# SSSOM Interoperability

> The SSSOM adapter moved to its own repository,
> [se-adapter-sssom](https://github.com/structural-explainability/se-adapter-sssom).
> Development continues there. The records below are kept as history;
> their paths and commands refer to se-mapspec at commit `0dd794a`.

## Purpose

Enable MapSpec to inspect and eventually exchange mappings
represented using the Simple Standard for Sharing
Ontological Mappings (SSSOM).

Reuse existing SSSOM mechanisms rather than develop
an independent parser.

## Primary Sources

- [SSSOM specification](https://mapping-commons.github.io/sssom/)
- [SSSOM repository](https://github.com/mapping-commons/sssom)
- [SSSOM Python implementation](https://mapping-commons.github.io/sssom-py/)
- [SSSOM research paper](https://doi.org/10.1093/database/baac035)

## Architectural Role

SSSOM provides established mechanisms for:

- Binary mapping assertions.
- Correspondence predicates.
- Mapping justification.
- Mapping metadata and provenance.
- Mapping-set interchange.
- Structural validation.

MapSpec retains native SSSOM artifacts
and exposes selected mapping information.

SSSOM is not presumed to provide a universal representation
for structured mathematical correspondence,
constructive witnesses, evidence dependencies,
or preservation judgments.

## Implementation

| Component            | Responsibility                                                |
| -------------------- | ------------------------------------------------------------- |
| `NativeArtifact`     | Preserve original bytes and compute digest                    |
| `MappingView`        | Expose selected binary mapping information                    |
| `MappingInspection`  | Associate native artifacts, parser, mappings, and limitations |
| `ParseAttempt`       | Record each parsing mode's verdict, diagnostic, and warnings  |
| `FieldCheck`         | Sort native field names against the SSSOM schema              |
| `AdapterConfig`      | Declare projection rules and limitations from `sssom.toml`    |
| `inspect_sssom`      | Delegate SSSOM parsing to the existing implementation         |
| `se_mapspec inspect` | Run a configured inspection and write a JSON result           |

SSSOM is an optional runtime dependency.

```shell
uv sync --extra sssom
```

## Development Record 2026-12-16

### Objective

Establish initial interoperability with an independently
developed SSSOM mapping dataset while retaining its
native representation.

### Input

- Repository: [mh_mapping_initiative](https://github.com/mapping-commons/mh_mapping_initiative)
- Artifact: `mappings/mp_hp_eye_impc.sssom.tsv`
- Local artifact: `examples/sssom/mp_hp_eye_impc.sssom.tsv`
- Upstream revision: Not yet recorded.
- Artifact license: Not yet verified.
- Parser: `sssom-py/0.4.23`
- Python: 3.15

SHA-256:

```text
b3bd039ad77952ca346327cc174002faab4f7028bb7e5fa8c67fdf7fa8444f2e
```

### Observed Results

| Observation                           | Result          |
| ------------------------------------- | --------------- |
| Native artifact acquisition           | Successful      |
| SHA-256 computation                   | Successful      |
| Strict parsing                        | Rejected        |
| Non-strict parsing                    | Successful      |
| Mapping views produced                | 47              |
| Native artifact preservation tests    | Passed          |
| Mapping modifier representation tests | Passed          |
| Strict specification conformance      | Not established |
| Mapping correctness                   | Not evaluated   |
| Round-trip fidelity                   | Not evaluated   |

### Strict Parsing Diagnostic

```text
ValueError: STRONG WARNING: The metadata provided contains non-standard and undefined metadata.+
```

The specific metadata responsible for rejection
has not yet been identified.

Non-strict parsing was subsequently enabled.

The native artifact was retained without modification.

### Selected Mapping Views

| Source     | Predicate       | Target     | Justification           |
| ---------- | --------------- | ---------- | ----------------------- |
| MP:0001289 | skos:closeMatch | HP:0007968 | semapv:LexicalMatching  |
| MP:0001293 | skos:exactMatch | HP:0000528 | semapv:LexicalMatching  |
| MP:0001303 | skos:closeMatch | HP:0000517 | semapv:LexicalMatching  |
| MP:0001304 | skos:exactMatch | HP:0000518 | semapv:LexicalMatching  |
| MP:0001307 | skos:closeMatch | HP:0011485 | semapv:LogicalReasoning |

### Architectural Observations

Inspection, conformance, substantive verification,
and preservation are distinct operations.

An artifact rejected by strict parsing may remain
accessible through permissive parsing.

A common mapping view can expose selected information
without replacing the native representation.

Native artifact retention enables subsequent inspection
of information omitted by the common view.

### Limitations

- External metadata sidecars are not yet supported.
- Parser diagnostics are not yet retained programmatically.
- Mapping-set metadata is not exposed through the common view.
- Identifier resolution and comparison semantics remain native.
- Mapping assertions have not been independently verified.
- Translation and round-trip fidelity have not been evaluated.

### Next Steps

- Record the upstream revision and artifact license.
- Identify the nonstandard metadata.
- Support explicit strict and permissive inspection modes.
- Retain parser diagnostics.
- Connect the existing MapSpec alignment representation.
- Compare the information exposed by both adapters.
- Evaluate translation fidelity.

## Development Record 2026-12-16: Configured Inspection

### Objective

Run SSSOM inspection from a declared configuration,
identify the cause of the strict parsing rejection,
and retain parser diagnostics and native observations
in a reproducible result.

### Input

- Repository: [mh_mapping_initiative](https://github.com/mapping-commons/mh_mapping_initiative)
- Artifact: `mappings/mp_hp_eye_impc.sssom.tsv`
- Upstream revision: [9cde4f3](https://github.com/mapping-commons/mh_mapping_initiative/commit/9cde4f389facdb3a36c9d0765f63b8224a6419ea) (2025-05-22)
- Artifact license: CC0 1.0 Universal, declared in the artifact metadata.
- Local artifact: `examples/sssom/mp_hp_eye_impc.sssom.tsv`
- Configuration: `examples/sssom/inspection-mp_hp_eye_impc.toml`
- Parsing modes: `["strict", "permissive"]`
- Parser: `sssom-py/0.4.23`
- se-mapspec: `0.1.1.dev8+g983ae9ee6.d20261216`
  (uncommitted changes on commit `983ae9e`, committed as
  [c8d2561](https://github.com/structural-explainability/se-mapspec/commit/c8d2561401721f69aeb854ac2e2e42eb08a86aa5))
- Python: 3.15.0

Command:

```powershell
uv run se-mapspec inspect examples/sssom/inspection-mp_hp_eye_impc.toml --write
```

Result: `examples/sssom/output/inspection-mp_hp_eye_impc.json`

SHA-256:

```text
artifact       b3bd039ad77952ca346327cc174002faab4f7028bb7e5fa8c67fdf7fa8444f2e
configuration  6489a84ee9d88e0cac88c131c044185db3794b4fea1165fe49a05285473e5467
```

### Observed Results

| Observation                      | Result                    |
| -------------------------------- | ------------------------- |
| Strict parsing                   | Rejected                  |
| Permissive parsing               | Accepted                  |
| Native metadata keys             | 6 standard, 0 nonstandard |
| Native columns                   | 6 standard, 0 nonstandard |
| Native data rows                 | 47                        |
| Mapping views produced           | 47                        |
| Native fields not projected      | 3                         |
| Parser diagnostics retained      | Yes                       |
| Result reproducible from inputs  | Yes; no timestamps        |
| Strict specification conformance | Not established           |
| Mapping correctness              | Not evaluated             |
| Round-trip fidelity              | Not evaluated             |

Fields not projected into the mapping view:
`mapping_provider`, `object_label`, `subject_label`.

Parsed mapping-set metadata omits `curie_map` and
`mapping_provider`; `mapping_provider` is propagated
into a column.

### Strict Parsing Cause

The artifact contains no nonstandard metadata.
All six metadata keys (`creator_id`, `curie_map`, `license`,
`mapping_provider`, `mapping_set_description`, `mapping_set_id`)
are SSSOM mapping set slots.

In `sssom-py` 0.4.23 (`sssom/parsers.py`),
`_is_irregular_metadata` returns `True` when metadata
is irregular. `parse_sssom_table` stores that result as
`is_valid_metadata`, and `_fail_in_strict_parsing_mode`
raises when that value is `False`.
Strict parsing therefore rejects artifacts whose metadata
is entirely standard.

Verified against the installed parser:

| Metadata                             | `_is_irregular_metadata` | Strict-mode metadata error |
| ------------------------------------ | ------------------------ | -------------------------- |
| Artifact metadata as published       | `False`                  | Raised                     |
| Artifact metadata plus a made-up key | `True`                   | Not raised                 |

The strict rejection reflects parser behavior,
not a property of the artifact.

### Permissive Parsing Behavior

Observed with `sssom-py` 0.4.23 on small test artifacts
(`tests/test_inspect.py`):

- An absent `mapping_justification` column is added and filled
  with `semapv:UnspecifiedMatching`.
- A row missing a required value (for example `object_id`)
  is dropped, reported only through a log warning.

se-mapspec now checks required fields and data rows
against the native bytes. A filled-in field or a dropped row
makes the inspection exit with status 1.

### Architectural Observations

A parser's accept or reject verdict and the properties
of an artifact are separate observations.
Recording both makes a disagreement between them visible.

Accepting an artifact does not establish that every
native assertion was preserved. Parsing can add values
and drop rows without failing.

Native checks computed from preserved bytes provide
a reference that does not depend on the parser.

### Limitations

- Native field checks use the SSSOM schema distributed with `sssom-py`.
- Declared extension slots are reported as nonstandard.
- External metadata sidecars are not yet supported.
- Mapping-set metadata is not exposed through the common view.
- Identifier resolution and comparison semantics remain native.
- Mapping assertions have not been independently verified.
- Translation and round-trip fidelity have not been evaluated.

### Next Steps

- Repeat inspection with later `sssom-py` releases and record each version.
- Expose mapping-set metadata through the common view.
- Connect the existing MapSpec alignment representation.
- Compare the information exposed by both adapters.
- Evaluate translation fidelity.

## Disposition

Retain SSSOM as an initial interoperability integration.

Reuse its established parser, schema, and vocabulary.

Continue evaluating its capabilities and limitations
through engineering development and representative
research applications.
