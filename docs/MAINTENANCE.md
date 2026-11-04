# Maintenance / 维护

## Candidate Workflow

1. Start a local review run only when an update is requested. No background schedule is enabled by this repository.
2. Snapshot the public files into `review_runs/<run-id>/before/`; create `candidate/`, `SOURCES.md`, `REVIEW_REPORT.md`, and `DECISIONS.md` in that local-only directory.
3. Inspect primary sources and explicit team confirmations for releases, titles, venue decisions, access, and license statements. Preserve provenance and pending disclosure checks in catalog metadata without adding provenance suffixes to displayed status labels; do not erase states when external pages lag. Do not collect stars or popularity counters.
4. Merge candidates into the existing three-family taxonomy. Keep independent specialist assets, the unified model, and external method context separate.
5. Update the candidate catalog and run its generator. A candidate run must not edit canonical root files.
6. Summarize the exact diff, evidence, unresolved questions, and required approvals. Leave merge and publication to the maintainer.
7. After human approval, apply only the approved delta to the canonical data, regenerate, run all checks, and perform a final disclosure review.

候选快照可能含待审材料，因此整个 `review_runs/` 默认不发布。引用内部材料时只记录本地审查所需的最小信息，不把内部文档、原始样本或日志复制进候选公开文件。

## Review Checklist

- Confirm exact paper title, public author order, canonical identifier, and team attribution.
- Check submission/acceptance separately from paper, code, model, and data access.
- Follow per-resource license and upstream conditions; mark missing terms unknown.
- Recheck model/dataset file listings when announcing a new release; a placeholder card is insufficient.
- Preserve train/evaluation separation and public/internal dataset version boundaries.
- Keep English/Chinese descriptions aligned. Use the generator to update statistics, indexes, progress, and BibTeX together.
- Make dated progress factual: metadata refreshes are not software or model releases.
- Preserve all existing Git work; never reset or overwrite unrelated user changes.

## Minimal Maintenance Prompt

> Review SingVL updates against primary sources and explicit team confirmation, preserving venue states, provenance metadata and disclosure flags when external pages lag, without provenance suffixes in displayed status labels. For unsolicited routine proposals use a local candidate directory; follow the user's explicit scope for authorized local edits. Preserve perception, reasoning, and cognition, with domain experts within cognition. Separate team SF-MOPD from external MOPD and specialist releases from unified SingVL. Keep internal source materials local; do not create schedules, change licenses, create remotes, commit, or push without explicit authorization. Return the requested local changes and remaining publication checks.

Automated checks are structural guardrails, not substitutes for content ownership, anonymity rules, legal review, or release approval.
