# Contributing / 贡献说明

This repository covers SingVL's own outcomes and directly related prior team work. It is not a general reading list, model leaderboard, or training-data mirror.

## Resource Corrections

1. Identify the stable catalog ID and the exact claim to change.
2. Supply a primary paper, official project, model/data card, or explicit team confirmation. Preserve venue provenance and the pre-publication review requirement in catalog metadata, without provenance suffixes in displayed status labels; do not replace states with weaker ones just because external pages lag. Preserve the checked date and distinguish publication from availability.
3. Edit `data/catalog.json`; do not hand-edit generated tables. Update both language strings.
4. Run the offline checks below and review the generated diff.
5. Obtain human approval for factual accuracy, attribution, disclosure scope, and licensing before merge or publication.

```sh
python3 scripts/catalog.py build
python3 scripts/catalog.py check
python3 -B -m unittest discover -s tests -v
python3 scripts/release_check.py
```

Titles and venue states supplied by the team may appear in an explicitly requested local review draft with provenance metadata and publication-review flags. Do not add internal source links, private evaluation numbers, personal contact details, sensitive examples, model weights, or data archives. Public paper authors belong in bibliographic metadata, not internal task-assignment tables.

本仓库仅接收与项目直接相关、来源可核验且获准披露的更新。模型、论文、数据集分别登记；一个论文链接不能作为三个资产都已开放的证据。

## Review-First Updates

Routine agent proposals belong in `review_runs/<run-id>/candidate/` with a before snapshot, source notes, review report, and decisions. This entire directory is local-only by default. Never force-add its contents. A maintainer may apply an approved delta to canonical files, regenerate indexes, and review the final publication candidate.

No automated update may alter the capability taxonomy, invent a release date, choose a project license, create a remote, commit, or push without explicit human authorization. See [maintenance](docs/MAINTENANCE.md) and [release policy](docs/RELEASE.md).
