# SingVL Repository Policy

This is the SingVL project and research-outcome homepage, not a field-wide awesome list.
Parent repository instructions continue to apply.

- Preserve perception, reasoning, and cognition as the three capability families. Domain experts instantiate cognition; they are not a fourth family.
- Preserve general capabilities while strengthening and unifying specialist capabilities. Safety is a principal application, not the only purpose.
- Keep independent specialist releases separate from the unified SingVL model. Never infer checkpoint availability from paper or repository availability.
- `data/catalog.json` is the public resource and progress source of truth. Generate indexes with `python3 scripts/catalog.py build`; do not hand-edit generated blocks.
- Metadata may use public primary sources or explicit team confirmation. Preserve team-confirmed submission/acceptance even when external pages lag; label its provenance and pre-publication review requirement without inventing a public proof URL. Submission, acceptance, code, weights, and dataset availability remain separate claims.
- Do not copy internal source documents, raw business data, private evaluation results, internal links, credentials, personal contact information, or unapproved media into public files.
- `.local/`, `docs/REPO_PLAN.md`, `docs/HANDOFF.md`, `review_runs/`, `outputs/`, and `artifacts/` are local-only and excluded from publication. Never force-add them.
- Routine unsolicited updates belong in a reviewed candidate copy. An explicit user request authorizes the requested local edits, including this repository's initial construction and review fixes. Assigning a repository license, committing, publishing, creating a remote, or pushing still needs separate authorization.
- Use each upstream model/dataset license and usage conditions. Do not apply a code license to weights or data by inference.
- Run `python3 scripts/catalog.py check`, `python3 -B -m unittest discover -s tests -v`, and `python3 scripts/release_check.py` before review.
- Visual work requires a separate visual session under the parent policy. This repository bootstrap requires no visual generation or rendering.
