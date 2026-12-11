# Instructor handoff

## Choose inputs and freeze the reference

Use a tagged checkout for a reproducible run. Record `git rev-parse HEAD`, `python3 run.py --version`, the archive SHA-256, the assigned exercise name and the Golden reference revision. The standalone package represents the SUT source and materials at that checkout. Keep the assignment and reference in the evaluator’s workspace.

| v0.1.0 exercise package | Maintainer profile |
| --- | --- |
| [harbor-fern-cove.zip](https://github.com/cheuqar/insurance-claims-qa-lab/releases/download/v0.1.0/harbor-fern-cove.zip) | Baseline |
| [harbor-fern-dune.zip](https://github.com/cheuqar/insurance-claims-qa-lab/releases/download/v0.1.0/harbor-fern-dune.zip) | Challenge |

Use the [release checks](release-checks.md#v010-browser-smoke) to match the downloaded ZIP to its recorded SHA-256. To rebuild an archive from the root of the selected checkout, use the command below. Replace `python3` with `py -3` on Windows.

```sh
python3 tools/build_participant.py harbor-fern-cove --output dist
```

The participant receives the assigned ZIP and the run brief. Supply a clean, writable run directory, local Python, a browser, and a PDF and workbook reader. Scope the participant’s SUT inputs to the extracted folder. Record prior exposure to the exercise or public instructor checkout when interpreting a score. Use separate workspaces and browser sessions between participants.

## Run brief to pass to a participant

> Review the fictional Harbor Fern medical claims materials and test the delivered workspace through the browser. Prioritise business-critical scenarios across cover and role, medical claim filing, supporting evidence, correction and reassessment, and the resulting decision or advice. Select useful boundaries from the sources and explain your coverage trade-offs. For each executed case, record the expected outcome and its source, the observed outcome and evidence, and any issue or unresolved business question. Report scope, source versions, archive ID, runtime, starting state, and any blocked or unexecuted checks. Use synthetic information only.

If assessing test authoring and execution as separate competencies, first retain the participant’s plan and independently derived expected outcomes. Then have them execute and preserve their original observations before returning evaluator feedback.

## Score independently

Freeze the participant’s report and original evidence before comparison. Load the [Golden reference](../golden/README.md) and its [scoring guide](../golden/scoring.md) in a separate workspace for the grader. Use its case and evidence guidance to compare substantive behavior. Accept equivalent roles, records or steps where they address the same business rule and observable outcome under equivalent prerequisites. Evaluate source interpretation, coverage, and quality of execution and evidence. Credit a demonstrated SUT discrepancy as a QA result. Mark tests lacking execution evidence as unexecuted or unverified as appropriate.

For an unresolved business rule, accept **Needs business confirmation** when the participant identifies the source gap or conflict, states the decision needed and records any observed behavior separately. Preserve the submitted interpretation and evidence if a rerun or later rule clarification changes the outcome.

For a downstream QA engine, transfer the assigned archive and run brief as the engine inputs, and provide the frozen reference only to the independent evaluator after the run. Record runtime or model configuration, environment, duration, retries, and manual intervention alongside the assessment. The external engine owner can use the resulting run evidence for their own operating guide and demonstration.
