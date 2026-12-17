# Catalog Schema

`catalog.json` is the only public source for resource records, publication states, resource counts, and dated progress. No package installation is required; validation and generation use Python 3.9+ standard library modules.

## Top-Level Fields

| Field | Contract |
| --- | --- |
| `schema_version` | Currently `1`; reject unknown schemas |
| `as_of` | Actual metadata review date, not a release date |
| `project` | `SingVL` |
| `capabilities` | Exactly perception, reasoning, cognition, with English/Chinese labels |
| `directions` | Specialist directions, each assigned to one of the three families |
| `tracks` | Organizational research tracks, not additional capability families |
| `papers`, `models`, `datasets` | Distinct resource records with globally unique IDs |
| `research_lines` | Named continuing directions without a formal paper identity; excluded from paper counts |
| `progress` | Dated, bilingual events referencing stable resource IDs |

## Resource Fields

Every record has `id`, `name`, `capabilities`, `track`, `availability`, `url`, and `verified_on`. `url` is the asset's access point, not a generic project page substituted for an unavailable download.

Paper records additionally have `title`, `authors`, `year`, `arxiv`, `directions`, bilingual `summary`, `publication`, and optional `code`. Publicly accessible papers have verified identifiers and author lists. Team-provided manuscripts awaiting a public link use `availability: pending`, null `url`/`arxiv`, and an empty author list when unconfirmed. They remain visible in a separate table but are excluded from the open-paper count and generated BibTeX.

A paper may also link to its official Hugging Face collection via `collection_url`. The collection is a navigation link, not a counted asset or a substitute for an individual checkpoint or dataset URL. For an open paper, optional `pdf_url` links to a specific arXiv version of the same identifier. The abstract URL remains canonical.

`publication` independently records `state`, `venue`, `source`, `source_type`, and `release_review_required`. `source_type: public` requires a primary evidence URL. `source_type: team_confirmed` preserves explicit first-hand team confirmation, uses no invented public evidence URL, and requires a pre-publication review flag. The paper URL alone is not presented as proof of a team-confirmed venue decision.

Model/dataset records have a related `paper` ID, `license`, `license_source`, and `license_note`. Dataset records add `role` (`training` or `evaluation`) and `description_url`. A description URL never changes availability to open. A missing license is `null`, not an assumed default.

## State Semantics

| Axis | Values |
| --- | --- |
| Resource availability | `open`, `pending`, `research` |
| Publication | `preprint`, `submitted`, `accepted`, `published`, `research` |
| License note | `upstream-base-terms`, `upstream-data-terms`, `not-announced` |

Open assets require a verified access URL. Pending/research assets have no download URL and no preassigned license. Conference states require an explicit venue and either public primary evidence or labeled team confirmation. An external page lagging behind team confirmation does not downgrade an acceptance or erase a submission. Submission remains distinct from acceptance, and disclosure/anonymous-review checks remain pending where flagged.

URLs use HTTPS and an explicit public-host allowlist. New official hosts require a deliberate validator change and human review. Unknown fields are rejected to reduce accidental leakage from internal metadata.

## Generated Files

Run from the repository root:

```sh
python3 scripts/catalog.py build
python3 scripts/catalog.py check
python3 scripts/catalog.py stats
```

Generation updates only the marked catalog blocks in the two root READMEs, all six resource indexes, two progress files, and `papers/references.bib`. Handwritten positioning and governance text stays intact. Build is deterministic; check is read-only and fails on drift.

团队确认的正式题名、录用和投稿状态可进入可读评审稿，明确标注来源与发布前核验要求。内部出处路径、原始投稿材料及业务资产盘点仍仅本地保存；CTRL 等题名未定的方向只作研究线，不虚构论文。首次发布仍须审阅全部公开候选内容。
