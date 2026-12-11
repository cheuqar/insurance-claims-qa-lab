# Instructor handoff

## Choose an exercise package

Download one of the two exercise ZIPs. On the release page, the exercise ZIPs appear under **Assets** alongside GitHub’s full source archive. For a scored blind run, the proctor downloads, extracts and starts the exercise ZIP. The README inside it has setup commands for macOS, Linux and Windows. Keep the package names, profile mapping and checksums in the proctor and evaluator workspaces. [Harbor Fern v0.1.1 release](https://github.com/cheuqar/insurance-claims-qa-lab/releases/tag/v0.1.1)

| v0.1.1 exercise package | Maintainer profile |
| --- | --- |
| [harbor-fern-cove.zip](https://github.com/cheuqar/insurance-claims-qa-lab/releases/download/v0.1.1/harbor-fern-cove.zip) | Baseline |
| [harbor-fern-dune.zip](https://github.com/cheuqar/insurance-claims-qa-lab/releases/download/v0.1.1/harbor-fern-dune.zip) | Challenge |

Check the downloaded ZIP against its SHA-256 in [v0.1.1 setup verification](setup-verification.md). The v0.1.0 assets use the same names and have their own checksums. [v0.1.0 release](https://github.com/cheuqar/insurance-claims-qa-lab/releases/tag/v0.1.0) · [v0.1.0 browser smoke and checksums](release-checks.md#v010-browser-smoke)

## Identify and rebuild the inputs

Use a tagged checkout for a reproducible run. Record the tag, commit (`git rev-parse HEAD`), application runtime (`python3 run.py --version`), assigned exercise, archive SHA-256 and Golden revision. The package is tied to its release tag and checksum. The runtime value for both v0.1.0 and v0.1.1 is `0.1.0`.

To rebuild an archive, follow the [full checkout setup](local-setup.md) and run the following from its root. Use the exercise name you selected. For another release, use a new output directory to avoid overwriting artifacts with the same names. Replace `python3` with `py -3` on Windows.

```sh
python3 tools/build_participant.py harbor-fern-cove --output "dist/v0.1.1"
```

## Proctor and grade a blind benchmark

Use the [blind benchmark guide](blind-benchmark.md) for isolation, setup, run records and grading. For a scored blind AI run, provide the candidate only the assigned live UI, isolated copies of the allowed business materials and the text of the [neutral task card](participant-task-card.md). Copy the task card into the candidate’s workspace as local text. Keep the repository URL, ZIP, source, database, server filesystem and instructor material outside the candidate’s reach. For self-hosted practice, the exercise ZIP can be shared directly.

Freeze the participant’s report and original evidence before comparison with the [Golden reference](../golden/README.md) and [scoring guide](../golden/scoring.md). For unresolved rules, accept **Needs business confirmation** with the source gap or conflict, the decision needed and any observations labelled separately. The downstream QA engine owner can use its own run evidence for operating instructions and demonstrations.
