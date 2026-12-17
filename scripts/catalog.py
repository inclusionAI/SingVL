#!/usr/bin/env python3
"""Validate a public catalog and deterministically generate its bilingual indexes."""

import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
BEGIN = "<!-- BEGIN GENERATED CATALOG -->"
END = "<!-- END GENERATED CATALOG -->"
LANGS = ("en", "zh")
ALLOWED_HOSTS = {"arxiv.org", "github.com", "huggingface.co", "openreview.net"}
STATES = {
    "open": {"en": "Publicly available", "zh": "已开放"},
    "pending": {"en": "Not released / pending", "zh": "待开放"},
    "research": {"en": "In research", "zh": "研究中"},
}
PUBLICATION = {
    "preprint": {"en": "Public preprint", "zh": "公开预印本"},
    "unlisted": {"en": "", "zh": ""},
    "accepted": {"en": "Accepted", "zh": "已录用"},
    "published": {"en": "Published", "zh": "已发表"},
    "research": {"en": "In research", "zh": "研究中"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, expected, context):
    require(isinstance(obj, dict), f"{context}: expected object")
    require(set(obj) == set(expected.split()), f"{context}: unexpected or missing fields")


def public_url(value):
    if value is None:
        return
    require(isinstance(value, str), "URL must be a string")
    url = urlparse(value)
    require(url.scheme == "https" and url.hostname in ALLOWED_HOSTS,
            f"Non-allowlisted public URL: {value}")
    require(not url.username and not url.password and url.port is None,
            "URL credentials and custom ports are forbidden")
    require(not url.query and not url.fragment, "Use stable canonical URLs without queries/fragments")


def bilingual(value):
    fields(value, "en zh", "bilingual text")
    for text in value.values():
        require(isinstance(text, str) and text.strip(), "Empty bilingual text")
        require(not any(c in text for c in "\n\r|<>"), "Unsafe Markdown in catalog text")


def validate(data):
    fields(data, "schema_version as_of project capabilities directions tracks papers research_lines models datasets progress", "catalog")
    require(data["schema_version"] == 1 and data["project"] == "SingVL", "Unsupported catalog")
    as_of = date.fromisoformat(data["as_of"])
    require(as_of <= date.today(), "Catalog date is in the future")
    caps = {x["id"] for x in data["capabilities"]}
    require(caps == {"perception", "reasoning", "cognition"} and len(data["capabilities"]) == 3,
            "Exactly three capability families are required")
    for item in data["capabilities"] + data["tracks"]:
        fields(item, "id en zh", "taxonomy")
        bilingual({k: item[k] for k in LANGS})
    tracks = {x["id"] for x in data["tracks"]}
    require(len(tracks) == len(data["tracks"]), "Duplicate track")
    directions = {x["id"]: x["capability"] for x in data["directions"]}
    require(len(directions) == len(data["directions"]), "Duplicate direction")
    for item in data["directions"]:
        fields(item, "id capability en zh", "direction")
        require(item["capability"] in caps, "Invalid direction capability")
        bilingual({k: item[k] for k in LANGS})
    require(directions.get("domain-expertise") == "cognition", "Domain expertise belongs to cognition")
    ids, urls = set(), set()
    paper_ids = {x["id"] for x in data["papers"]}
    common = "id name capabilities track availability url verified_on"
    for kind in ("papers", "models", "datasets"):
        require(isinstance(data[kind], list), f"{kind}: expected array")
        for item in data[kind]:
            extra = ("title authors year arxiv directions summary publication code" if kind == "papers"
                     else "paper license license_source license_note")
            if kind == "papers" and "pdf_url" in item:
                extra += " pdf_url"
                public_url(item["pdf_url"])
                require(item["availability"] == "open" and re.fullmatch(
                    r"https://arxiv\.org/pdf/" + re.escape(item["arxiv"] or "") + r"v[1-9]\d*",
                    item["pdf_url"] or ""), "Versioned PDF must match the public arXiv ID")
            if kind in ("papers", "models") and "collection_url" in item:
                extra += " collection_url"
                public_url(item["collection_url"])
                require((item["collection_url"] or "").startswith("https://huggingface.co/collections/"),
                        "Expected an official Hugging Face collection URL")
            if kind == "datasets":
                extra += " role description_url"
            fields(item, common + " " + extra, kind)
            ident = item["id"]
            require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", ident) and ident not in ids, f"Duplicate/invalid ID: {ident}")
            ids.add(ident)
            require(isinstance(item["name"], str) and item["name"].strip(), "Empty resource name")
            require(not any(c in item["name"] for c in "\n\r|<>[]"), "Unsafe resource name")
            require(item["capabilities"] and set(item["capabilities"]) <= caps, f"Invalid capability: {ident}")
            require(len(set(item["capabilities"])) == len(item["capabilities"]), "Duplicate capability")
            require(item["track"] in tracks, f"Invalid track: {ident}")
            require(item["availability"] in STATES, f"Invalid availability: {ident}")
            require(date.fromisoformat(item["verified_on"]) <= as_of, "Verification date exceeds snapshot")
            public_url(item["url"])
            if item["availability"] == "open":
                require(item["url"], f"Open asset without access URL: {ident}")
            else:
                require(item["url"] is None, f"Non-open asset has download URL: {ident}")
            if item["url"]:
                require(item["url"] not in urls, f"Duplicate resource URL: {ident}")
                urls.add(item["url"])
            if kind == "papers":
                if item["availability"] == "open":
                    require(isinstance(item["arxiv"], str) and re.fullmatch(r"\d{4}\.\d{4,5}", item["arxiv"]), "Invalid arXiv ID")
                    require(item["url"] == "https://arxiv.org/abs/" + item["arxiv"], "Paper URL/ID mismatch")
                    require(item["authors"], "Missing public authors")
                else:
                    require(item["arxiv"] is None, "Do not invent identifiers for link-pending manuscripts")
                require(item["arxiv"] != "2606.30406", "External MOPD must not be counted as a team outcome")
                require(type(item["year"]) is int and 2000 <= item["year"] <= as_of.year, "Invalid paper year")
                require(isinstance(item["authors"], list) and all(isinstance(a, str) and a.strip() for a in item["authors"]), "Invalid authors")
                require(set(item["directions"]) <= set(directions), "Unknown direction")
                require(item["track"] != "specialist" or item["directions"], "Specialist paper needs a concrete direction")
                require(all(directions[d] in item["capabilities"] for d in item["directions"]), "Direction/capability mismatch")
                bilingual(item["summary"])
                publication = item["publication"]
                fields(publication, "state venue source source_type release_review_required", "publication")
                require(publication["state"] in PUBLICATION, "Invalid publication state")
                require(publication["source_type"] in ("public", "team_confirmed"), "Invalid publication provenance")
                require(type(publication["release_review_required"]) is bool, "Invalid publication review flag")
                if publication["source_type"] == "public":
                    require(publication["source"], "Public-evidence claim needs a source URL")
                else:
                    require(publication["source"] is None and publication["release_review_required"],
                            "Team confirmation needs a review flag, not a fabricated public proof URL")
                public_url(publication["source"])
                if publication["state"] in ("accepted", "published"):
                    require(publication["venue"], "Conference state requires a venue")
                else:
                    require(publication["venue"] is None, "Only accepted or published papers may list a venue")
                if item["code"]:
                    fields(item["code"], "url license license_source", "code")
                    public_url(item["code"]["url"])
                    public_url(item["code"]["license_source"])
                    require(item["code"]["url"], "Code requires a source URL")
            else:
                require(item["paper"] is None or item["paper"] in paper_ids, "Missing related paper")
                require(item["license_note"] in {"upstream-base-terms", "upstream-data-terms", "not-announced"}, "Unknown license note")
                public_url(item["license_source"])
                if item["license"]:
                    require(item["license_source"], "License claim needs a source")
                if item["availability"] != "open":
                    require(item["license"] is None, "Do not preassign unreleased asset licenses")
                if kind == "datasets":
                    require(item["role"] in ("training", "evaluation"), "Invalid dataset role")
                    public_url(item["description_url"])
    line_ids = set()
    for item in data["research_lines"]:
        fields(item, "id name capabilities directions state source_type summary", "research line")
        require(item["id"] not in ids | line_ids, "Duplicate research line ID")
        line_ids.add(item["id"])
        require(item["capabilities"] and set(item["capabilities"]) <= caps, "Invalid research-line capability")
        require(set(item["directions"]) <= set(directions), "Invalid research-line direction")
        require(item["directions"] and all(directions[d] in item["capabilities"] for d in item["directions"]),
                "Research line needs a matching concrete direction")
        require(item["state"] == "research" and item["source_type"] == "team_confirmed", "Invalid research-line state")
        bilingual(item["summary"])
    for item in data["progress"]:
        fields(item, "date type resources en zh", "progress")
        require(date.fromisoformat(item["date"]) <= as_of, "Future progress entry")
        require(item["type"] in ("catalog", "paper", "model", "dataset"), "Invalid progress type")
        require(set(item["resources"]) <= ids, "Progress references unknown resource")
        bilingual({k: item[k] for k in LANGS})
    return data


def load(root=ROOT):
    return validate(json.loads((root / "data/catalog.json").read_text(encoding="utf-8")))


def link(label, url):
    return f"[{label}]({url})" if url else label


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"] +
                     ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows])


def counts(data):
    return {kind: dict(Counter(item["availability"] for item in data[kind]))
            for kind in ("papers", "models", "datasets")}


def paper_status(item, lang):
    p = item["publication"]
    text = PUBLICATION[p["state"]][lang]
    if not text:
        return ""
    if p["state"] in ("accepted", "published"):
        text += ": " + p["venue"]
    if p["source_type"] == "team_confirmed":
        return text
    return link(text, p["source"])


def paper_resources(data, paper, lang, detailed):
    zh = lang == "zh"
    parts = []
    if paper["availability"] != "open":
        parts.append("论文公开链接待补" if zh else "Public paper link pending")
    if paper.get("pdf_url"):
        parts.append(link("PDF", paper["pdf_url"]))
    code = paper["code"]
    if code:
        text = link("代码" if zh else "Code", code["url"])
        if detailed:
            text += " (" + link(code["license"] or ("许可未明确" if zh else "license not specified"), code["license_source"]) + ")"
        parts.append(text)
    if paper.get("collection_url"):
        parts.append(link("Hugging Face 合集" if zh else "Hugging Face collection", paper["collection_url"]))
    for kind, label, role in (("models", "模型" if zh else "Models", None),
                              ("datasets", "训练数据" if zh else "Training data", "training"),
                              ("datasets", "评测集" if zh else "Benchmarks", "evaluation")):
        assets = [x for x in data[kind] if x["paper"] == paper["id"] and (role is None or x["role"] == role)]
        if not assets:
            continue
        values = []
        for asset in assets:
            text = link(asset["name"], asset["url"])
            if asset["availability"] != "open":
                text += " (" + STATES[asset["availability"]][lang] + ")"
            values.append(text)
        parts.append(label + ": " + ", ".join(values))
    return "<br>".join(parts) or ("暂无已核实的代码、模型或数据集入口" if zh else "No verified code, model or dataset link")


def research_sections(data, lang, heading_level, detailed=False):
    zh = lang == "zh"
    out = []

    def add_table(papers, lines=()):
        rows = [[link(p["title"] if detailed else p["name"], p["url"]),
                 "<br>".join(filter(None, (p["summary"][lang], paper_status(p, lang)))),
                 paper_resources(data, p, lang, detailed)] for p in papers]
        for item in lines:
            rows.append([item["name"] + ("（研究线）" if zh else " (research line)"),
                         item["summary"][lang] + "<br>" + ("研究中（团队材料提供）" if zh else "In research (team-provided)"),
                         "题名待定，不计论文数" if zh else "Title pending; not counted as a paper"])
        if rows:
            out.extend([table(["研究成果", "研究重点与状态", "相关资源"] if zh else
                              ["Research outcome", "Focus and status", "Related resources"], rows), ""])
        else:
            out.extend(["当前目录尚无该专项的独立论文、模型或数据集入口。" if zh else
                        "No standalone paper, model or dataset entry is listed for this direction yet.", ""])

    for capability in data["capabilities"]:
        out.extend(["#" * heading_level + " " + capability[lang], ""])
        for direction in data["directions"]:
            if direction["capability"] != capability["id"]:
                continue
            out.extend(["#" * (heading_level + 1) + " " + direction[lang], ""])
            add_table([p for p in data["papers"] if direction["id"] in p["directions"]],
                      [r for r in data["research_lines"] if direction["id"] in r["directions"]])

    out.extend(["#" * heading_level + " " + ("合训、适配与机制分析" if zh else "Consolidation, Adaptation and Mechanistic Analysis"), "",
                "以下是支撑能力统一与应用的研究路线，不另设能力大类。" if zh else
                "These research tracks support capability unification and application; they are not additional capability families.", ""])
    for track in data["tracks"]:
        papers = [p for p in data["papers"] if not p["directions"] and p["track"] == track["id"]]
        if papers:
            out.extend(["#" * (heading_level + 1) + " " + track[lang], ""])
            add_table(papers)
    return "\n".join(out).rstrip()


def provenance_note(lang):
    return ("仅已录用或已发表的论文标注会议名称。会议录用与论文、代码及数据的开放状态分别记录。" if lang == "zh" else
            "Venues are listed only for accepted or published papers. Access to papers, code and data is tracked separately.")


def index(data, kind, lang):
    zh = lang == "zh"
    title = {"papers": ("论文", "Research Papers"), "models": ("模型", "Models"), "datasets": ("数据集", "Datasets")}[kind][0 if zh else 1]
    alt = "README.md" if zh else "README.zh-CN.md"
    home = "../README.zh-CN.md" if zh else "../README.md"
    out = [f"# {title}", "", f"[{'首页' if zh else 'Home'}]({home}) | [{'English' if zh else '中文'}]({alt})", "",
           "<!-- Generated by scripts/catalog.py; edit data/catalog.json. -->", "",
           (f"核对日期：{data['as_of']}。开放状态只描述本行资产；待开放不承诺发布时间。" if zh else
            f"Checked: {data['as_of']}. Availability applies only to the named asset; pending is not a release promise."), ""]
    caps = {x["id"]: x[lang] for x in data["capabilities"]}
    tracks = {x["id"]: x[lang] for x in data["tracks"]}
    papers = {x["id"]: x for x in data["papers"]}
    if kind == "papers":
        out += [("按能力大类与具体专项归集论文、模型和数据集；公开条目按已核实标识去重，链接待补稿件不计入公开论文数。" if zh else
                 "Papers, models and datasets are grouped by capability family and specialist direction. Public entries are deduplicated by verified identifiers; link-pending manuscripts are excluded from the public-paper count."), "",
                research_sections(data, lang, 2, detailed=True), "", "## " + ("状态与引用说明" if zh else "Status and Citation Notes"), "",
                provenance_note(lang), "",
                ("引用见 [BibTeX](references.bib)。外部方法单列于[背景说明](../docs/BACKGROUND.md)，不计入团队成果。" if zh else
                 "See [BibTeX](references.bib). [External methodological context](../docs/BACKGROUND.md) is not counted as a team outcome."), ""]
    else:
        out += [("专项模型独立开放不代表统一 SingVL 已开放。" if kind == "models" and zh else
                 "Independent specialist releases do not constitute a unified SingVL release." if kind == "models" else
                 "训练集与评测集分别使用；论文描述入口不是数据下载入口。" if zh else
                 "Keep training and evaluation separate. A paper description is not a dataset download."), ""]
        rows = []
        for item in data[kind]:
            access = link("下载入口" if zh else "Access", item["url"]) if item["url"] else ("无已核实入口" if zh else "No verified access")
            if item.get("collection_url"):
                access += "<br>" + link("系列合集" if zh else "Series collection", item["collection_url"])
            license_text = link(item["license"], item["license_source"]) if item["license"] else ("未公布" if zh else "Not announced")
            paper = papers.get(item["paper"])
            related = link(paper["name"], paper["url"]) if paper else ("技术报告待开放" if zh else "Report pending")
            role = tracks[item["track"]] if kind == "models" else ({"training": "训练", "evaluation": "评测"}[item["role"]] if zh else item["role"])
            rows.append([item["name"], role, ", ".join(caps[c] for c in item["capabilities"]), STATES[item["availability"]][lang], access, license_text, related])
        out += [table(["资产", "类别", "能力", "状态", "资源", "许可来源", "论文"] if zh else
                      ["Asset", "Category", "Capabilities", "Status", "Resource", "License source", "Paper"], rows), "",
                ("许可字段仅转录来源卡片。使用前仍须核对上游基座、原始素材及附加使用条件；本仓库不重新许可这些资源。" if zh else
                 "License labels transcribe source cards. Check upstream base-model, source-media, and additional use conditions before use; this index does not relicense assets."), ""]
        if kind == "models":
            indexed = {m["paper"] for m in data["models"]}
            collections = [link(p["name"], p["collection_url"]) for p in data["papers"]
                           if p.get("collection_url") and p["id"] not in indexed]
            if collections:
                out += [("模型合集（不单独计入权重数）：" if zh else
                         "Model collections (not counted as checkpoints): ") + ", ".join(collections), ""]
        if kind == "datasets":
            out += [("SingGuard-Bench 的官方仓库仍标为待开放；S2V 论文描述了训练数据，但本次未核实独立下载入口。AdvSpot 仅指公开版本。" if zh else
                     "SingGuard-Bench is listed as coming soon upstream. S2V describes training data but no independent download was verified here. AdvSpot refers only to its public version."), ""]
    return "\n".join(out)


def homepage(data, lang):
    zh = lang == "zh"
    c = counts(data)
    suffix = ".zh-CN" if zh else ""
    rows = [[link(label, f"{kind}/README{suffix}.md"), c[kind].get("open", 0), c[kind].get("pending", 0)]
            for kind, label in zip(("papers", "models", "datasets"),
                                   ("研究论文", "模型权重", "数据集") if zh else ("Papers", "Model weights", "Datasets"))]
    out = [(f"资源核对日期：{data['as_of']}。" if zh else f"Resource snapshot: {data['as_of']}."), "",
           table(["资源", "已有公开入口", "待开放 / 链接待补"] if zh else ["Resource", "Publicly accessible", "Pending release / link"],
                 rows), ""]
    out += [("按“能力大类 → 具体专项”展示，相关论文、模型与数据集放在同一专项下。公开条目按已核实标识去重，链接待补稿件不计入公开论文数。" if zh else
            "Browse by capability family and specialist direction, with related papers, models and datasets together. Public entries are deduplicated by verified identifiers; link-pending manuscripts are excluded from the public-paper count."), "",
            research_sections(data, lang, 3)]
    return "\n".join(out)


def replace_block(text, generated):
    require(text.count(BEGIN) == 1 and text.count(END) == 1, "README needs one generated block")
    before, rest = text.split(BEGIN)
    _, after = rest.split(END)
    return before + BEGIN + "\n\n" + generated + "\n\n" + END + after


def render(data, root=ROOT):
    files = {}
    for lang in LANGS:
        suffix = ".zh-CN" if lang == "zh" else ""
        for kind in ("papers", "models", "datasets"):
            files[f"{kind}/README{suffix}.md"] = index(data, kind, lang)
        path = f"README{suffix}.md"
        files[path] = replace_block((root / path).read_text(encoding="utf-8"), homepage(data, lang))
        title = "进展记录" if lang == "zh" else "Progress"
        lines = [f"# {title}", "", "<!-- Generated from data/catalog.json; not a software release history. -->", ""]
        for item in sorted(data["progress"], key=lambda x: x["date"], reverse=True):
            lines += [f"## {item['date']}", "", item[lang], ""]
            for ident in item["resources"]:
                resource = next(p for k in ("papers", "models", "datasets") for p in data[k] if p["id"] == ident)
                lines += [link(resource["name"], resource["url"]), ""]
        files[f"CHANGELOG{suffix}.md"] = "\n".join(lines)
    bib = ["% Generated from publicly verified paper metadata in data/catalog.json.", ""]
    for p in data["papers"]:
        if p["availability"] != "open":
            continue
        bib += [f"@misc{{singvl_{p['id'].replace('-', '_')},", f"  title = {{{{{p['title']}}}}},",
                f"  author = {{{' and '.join(p['authors'])}}},", f"  year = {{{p['year']}}},",
                f"  eprint = {{{p['arxiv']}}},", "  archivePrefix = {arXiv},", f"  url = {{{p['url']}}}", "}", ""]
    files["papers/references.bib"] = "\n".join(bib)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "check", "stats"))
    args = parser.parse_args()
    try:
        data = load()
        if args.command == "stats":
            print(json.dumps(counts(data), ensure_ascii=False, indent=2))
            return 0
        stale = []
        for name, text in render(data).items():
            path = ROOT / name
            if args.command == "build":
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            elif not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
        require(not stale, "Generated files are stale: " + ", ".join(stale))
        print("Catalog valid; " + ("indexes generated." if args.command == "build" else "indexes match."))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
