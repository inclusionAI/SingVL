"""Offline regression tests for public metadata and release boundaries."""

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import catalog
import release_check


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = copy.deepcopy(catalog.load())

    def test_catalog_and_counts(self):
        self.assertEqual(catalog.counts(self.data), {
            "papers": {"open": 14, "pending": 2}, "models": {"open": 13, "pending": 1},
            "datasets": {"open": 8, "pending": 3}})

    def test_open_model_index_links(self):
        for lang in catalog.LANGS:
            index = catalog.index(self.data, "models", lang)
            for model in self.data["models"]:
                if model["availability"] == "open":
                    self.assertIn(f"]({model['url']})", index)

    def test_generated_files_match(self):
        first = catalog.render(self.data)
        self.assertEqual(first, catalog.render(self.data))
        for name, content in first.items():
            self.assertEqual(content, (catalog.ROOT / name).read_text(encoding="utf-8"), name)

    def test_research_is_grouped_by_capability_and_direction(self):
        for lang in catalog.LANGS:
            for level, text in ((3, catalog.homepage(self.data, lang)),
                                (2, catalog.index(self.data, "papers", lang))):
                for capability in self.data["capabilities"]:
                    heading = "#" * level + " " + capability[lang] + "\n"
                    self.assertIn(heading, text)
                    for direction in self.data["directions"]:
                        if direction["capability"] == capability["id"]:
                            subheading = "#" * (level + 1) + " " + direction[lang] + "\n"
                            self.assertGreater(text.index(subheading), text.index(heading))

    def test_related_assets_stay_in_their_specialist_group(self):
        text = catalog.homepage(self.data, "zh")

        def group(heading):
            return text.split("#### " + heading + "\n", 1)[1].split("\n###", 1)[0]

        fine_grained = group("细粒度图像感知")
        for name in ("ZwZ", "ZwZ2", "ZwZ-2B", "ZwZ-4B", "ZwZ-7B", "ZwZ-8B", "ZoomBench", "ZwZ-RL-VQA",
                     "ZwZ2-4B", "ZwZ2-9B", "ZwZ2-27B", "ZwZ2-RL-VQA",
                     "ZoomGain-4B", "ZoomGain-9B", "ZoomGain-RL-Data", "ZoomGainBench", "CaptionOPD"):
            self.assertIn(name, fine_grained)
        ocr = group("对抗 OCR 理解")
        for url in ("https://arxiv.org/abs/2608.20122", "https://github.com/ant-research/ArmorOCR",
                    "https://huggingface.co/inclusionAI/ArmorOCR", "https://huggingface.co/datasets/inclusionAI/advspot-public"):
            self.assertIn(url, ocr)
        self.assertNotIn("RoCo-ACE", ocr)
        self.assertNotIn("ZoomBench", ocr)
        self.assertIn("RoCo-ACE", group("垂类知识注入"))
        self.assertIn("SingGuard", group("指令遵循"))
        self.assertIn("SingGuard", group("具体应用中的领域专家"))

    def test_pending_work_stays_with_its_direction(self):
        text = catalog.homepage(self.data, "zh")
        rich_text = text.split("#### 富文本理解\n", 1)[1].split("\n###", 1)[0]
        for name in ("FineRich", "DocGallery", "REGARD", "ReflowDiff"):
            self.assertIn(name, rich_text)
        self.assertEqual(rich_text.count("论文公开链接待补"), 1)
        self.assertEqual(rich_text.count("已录用: ICLR 2027"), 2)
        self.assertNotIn("（团队确认）", rich_text)
        video = text.split("#### 视频理解\n", 1)[1].split("\n###", 1)[0]
        self.assertIn("S2V", video)
        self.assertIn("CTRL（研究线）", video)
        self.assertIn("题名待定，不计论文数", video)
        self.assertIn("S2V training data (S2V-10K) (待开放)", video)

    def test_cross_cutting_work_is_not_a_fourth_capability(self):
        text = catalog.homepage(self.data, "zh")
        specialists, supporting = text.split("### 合训、适配与机制分析\n")
        for name in ("SF-MOPD", "LoMC", "Causal Probing", "STAS"):
            self.assertNotIn(name, specialists)
            self.assertIn(name, supporting)
        for lang in catalog.LANGS:
            rendered = catalog.homepage(self.data, lang)
            for paper in self.data["papers"]:
                self.assertIn(paper["name"], rendered)
                if paper["url"]:
                    self.assertIn(paper["url"], rendered)

    def test_concrete_direction_is_required_for_specialist_work(self):
        for kind in ("papers", "research_lines"):
            with self.subTest(kind=kind):
                data = copy.deepcopy(self.data)
                data[kind][0]["directions"] = []
                with self.assertRaises(ValueError):
                    catalog.validate(data)

    def test_no_fourth_capability(self):
        self.data["capabilities"].append({"id": "business", "en": "Business", "zh": "Business"})
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_domain_experts_remain_cognition(self):
        self.data["directions"][-1]["capability"] = "reasoning"
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_duplicate_id_and_url(self):
        for field in ("id", "url"):
            data = copy.deepcopy(self.data)
            data["models"][1][field] = data["models"][0][field]
            with self.assertRaises(ValueError):
                catalog.validate(data)

    def test_open_needs_access(self):
        self.data["models"][-1]["availability"] = "open"
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_pending_must_not_imply_download_or_license(self):
        for field, value in (("url", "https://huggingface.co/inclusionAI/SingVL"), ("license", "Apache-2.0")):
            data = copy.deepcopy(self.data)
            data["models"][-1][field] = value
            with self.assertRaises(ValueError):
                catalog.validate(data)

    def test_venue_needs_primary_source(self):
        publication = next(p["publication"] for p in self.data["papers"]
                           if p["publication"]["source_type"] == "public" and p["publication"]["venue"])
        publication["source"] = None
        with self.assertRaisesRegex(ValueError, "Public-evidence claim needs a source"):
            catalog.validate(self.data)

    def test_team_confirmed_publication_states(self):
        papers = {p["id"]: p for p in self.data["papers"]}
        expected = {"roco-ace": ("accepted", "EMNLP 2026 Main"), "s2v": ("accepted", "AAAI 2027")}
        expected["stas"] = ("unlisted", None)
        expected.update({key: ("accepted", "ICLR 2027") for key in ("armorocr", "lomc", "finerich", "reflowdiff")})
        for key, state_venue in expected.items():
            publication = papers[key]["publication"]
            self.assertEqual((publication["state"], publication["venue"]), state_venue)
            self.assertEqual(publication["source_type"], "team_confirmed")
            self.assertIsNone(publication["source"])
            self.assertTrue(publication["release_review_required"])

    def test_pending_manuscripts_visible_but_not_public_citations(self):
        generated = catalog.render(self.data)
        for name in ("README.md", "README.zh-CN.md", "papers/README.md", "papers/README.zh-CN.md"):
            for key in ("ZwZ2", "FineRich", "ReflowDiff", "CTRL"):
                self.assertIn(key, generated[name])
            self.assertNotIn("PerceptVLM", generated[name])
            self.assertNotIn("（团队确认）", generated[name])
            self.assertNotIn("team-confirmed", generated[name].lower())
        self.assertEqual(catalog.counts(self.data)["papers"], {"open": 14, "pending": 2})
        self.assertEqual(generated["papers/references.bib"].count("@misc{"), 14)
        self.assertFalse(any(p["id"] == "ctrl" for p in self.data["papers"]))
        self.assertEqual(self.data["research_lines"][0]["id"], "ctrl")

    def test_team_confirmation_does_not_invent_public_proof(self):
        item = next(p for p in self.data["papers"] if p["id"] == "roco-ace")
        item["publication"]["source"] = item["url"]
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_venue_disclosure_in_public_indexes(self):
        pages = catalog.render(self.data)
        for suffix, accepted in (("", "Accepted"), (".zh-CN", "已录用")):
            for prefix in ("", "papers/"):
                page = pages[f"{prefix}README{suffix}.md"]
                self.assertEqual(page.count(f"{accepted}: ICLR 2027"), 4)
                self.assertEqual(page.count(f"{accepted}: AAAI 2027"), 1)
                for line in page.splitlines():
                    if any(name in line for name in ("ZwZ2", "Zooming without Zooming v2", "CaptionOPD", "Describe, Don't Ask", "STAS")):
                        self.assertNotRegex(line, r"\b(?:ICLR|CVPR|AAAI) \d{4}\b|<br> \|")
            for prefix in ("README", "papers/README", "CHANGELOG"):
                self.assertNotRegex(pages[f"{prefix}{suffix}.md"], r"(?i)submitted|not accepted|投稿|非录用|未录用")
        paper = next(p for p in self.data["papers"] if p["id"] == "zwz2")
        paper["publication"]["venue"] = "Example Conference"
        with self.assertRaisesRegex(ValueError, "Only accepted or published"):
            catalog.validate(self.data)

    def test_displayed_statuses_keep_facts_without_provenance_suffixes(self):
        for paper in self.data["papers"]:
            for lang in catalog.LANGS:
                status = catalog.paper_status(paper, lang)
                self.assertIn(catalog.PUBLICATION[paper["publication"]["state"]][lang], status)
                if paper["publication"]["venue"]:
                    self.assertIn(paper["publication"]["venue"], status)
                self.assertNotIn("团队确认", status)
                self.assertNotIn("team-confirmed", status.lower())
        allowed = json.loads((catalog.ROOT / "public-files.json").read_text())
        for name in allowed:
            if not name.endswith(".md") or name in ("AGENTS.md", "data/SCHEMA.md"):
                continue
            text = (catalog.ROOT / name).read_text()
            self.assertNotIn("perceptvlm", text.lower(), name)
            self.assertNotIn("团队确认", text, name)
            self.assertNotIn("team-confirmed", text.lower(), name)

    def test_external_mopd_is_not_team_outcome(self):
        item = self.data["papers"][-1]
        item["arxiv"] = "2606.30406"
        item["url"] = "https://arxiv.org/abs/2606.30406"
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_sf_mopd_identity(self):
        item = next(p for p in self.data["papers"] if p["id"] == "sf-mopd")
        self.assertEqual(item["arxiv"], "2610.02324")
        self.assertEqual(item["authors"], ["Xiaofei Yin", "Tong Chu", "Jiyuan Fu", "Jun Lan", "Shuheng Zhou", "Huijia Zhu"])

    def test_zwz2_is_the_canonical_public_identity(self):
        papers = {p["id"]: p for p in self.data["papers"]}
        paper = papers["zwz2"]
        self.assertEqual(paper["arxiv"], "2610.37037")
        self.assertEqual(paper["directions"], ["fine-grained"])
        self.assertEqual(paper["track"], "specialist")
        self.assertEqual(paper["publication"], {
            "state": "preprint", "venue": None, "source": paper["url"],
            "source_type": "public", "release_review_required": True})
        self.assertEqual(paper["availability"], "open")
        self.assertEqual(paper["url"], "https://arxiv.org/abs/2610.37037")
        self.assertEqual(paper["title"], "Zooming without Zooming v2: From Seeing Details to Connecting Evidence for Generalizable Multimodal Perception")
        self.assertNotEqual(papers["zwz"]["arxiv"], paper["arxiv"])
        self.assertNotIn("perceptvlm", papers)
        self.assertEqual(sum(p["arxiv"] == "2610.37037" for p in self.data["papers"]), 1)
        self.assertNotIn("perceptvlm", json.dumps(self.data).lower())
        catalog.validate(self.data)
        bib = catalog.render(self.data)["papers/references.bib"]
        self.assertEqual(bib.count("eprint = {2610.37037}"), 1)
        self.assertNotIn("singvl_perceptvlm", bib)

    def test_zwz2_assets_use_individual_access_points(self):
        for kind, names, prefix in (
                ("models", {"ZwZ2-4B", "ZwZ2-9B", "ZwZ2-27B"}, "https://huggingface.co/inclusionAI/"),
                ("datasets", {"ZwZ2-RL-VQA"}, "https://huggingface.co/datasets/inclusionAI/")):
            assets = [x for x in self.data[kind] if x["paper"] == "zwz2"]
            self.assertEqual({x["name"] for x in assets}, names)
            for asset in assets:
                self.assertEqual(asset["url"], prefix + asset["name"])
                self.assertEqual(asset["availability"], "open")
                self.assertEqual(asset["track"], "specialist")
                self.assertIsNone(asset["license"])
        unified = next(x for x in self.data["models"] if x["id"] == "singvl-unified")
        self.assertEqual(unified["availability"], "pending")
        self.assertIsNone(unified["url"])

    def test_zwz2_progress_distinguishes_provenance_and_review_date(self):
        event = next(x for x in self.data["progress"] if "zwz2-4b" in x["resources"])
        self.assertEqual(event["date"], "2026-11-04")
        self.assertIn("not an asserted first-release date", event["en"])
        self.assertIn("The team reports gains", event["en"])
        self.assertIn("not been independently replicated", event["en"])
        for lang in catalog.LANGS:
            text = catalog.homepage(self.data, lang)
            self.assertIn("链接待补稿件不计入公开论文数" if lang == "zh" else
                          "link-pending manuscripts are excluded", text)

    def test_rich_text_resources(self):
        papers = {p["id"]: p for p in self.data["papers"] if "rich-text" in p["directions"]}
        generated = catalog.render(self.data)
        for key, arxiv in (("finerich", "2612.11339"), ("docgallery", "2612.01118"), ("regard", "2612.20606")):
            self.assertEqual(papers[key]["url"], "https://arxiv.org/abs/" + arxiv)
            self.assertEqual(generated["papers/references.bib"].count("eprint = {" + arxiv + "}"), 1)
        self.assertIsNone(papers["regard"]["code"])
        self.assertEqual(papers["reflowdiff"]["availability"], "pending")
        for suffix in ("", ".zh-CN"):
            for prefix in ("", "papers/"):
                index = generated[f"{prefix}README{suffix}.md"]
                for url in ("https://arxiv.org/pdf/2612.11339v1",
                            "https://github.com/inclusionAI/FineRich",
                            "https://github.com/inclusionAI/DocGallery",
                            "https://huggingface.co/datasets/inclusionAI/finerich",
                            "https://huggingface.co/datasets/inclusionAI/DocGallery",
                            "https://huggingface.co/collections/inclusionAI/finerich"):
                    self.assertIn(url, index)
            self.assertIn(papers["finerich"]["collection_url"], generated[f"models/README{suffix}.md"])
        pending = next(d for d in self.data["datasets"] if d["paper"] == "regard")
        self.assertEqual((pending["availability"], pending["url"]), ("pending", None))

    def test_pdf_link_must_match_arxiv_paper(self):
        paper = next(p for p in self.data["papers"] if p["id"] == "finerich")
        paper["pdf_url"] = "https://arxiv.org/pdf/2612.01118v1"
        with self.assertRaisesRegex(ValueError, "Versioned PDF"):
            catalog.validate(self.data)

    def test_zoomgain_counts_individual_specialist_releases_only(self):
        paper = next(p for p in self.data["papers"] if p["id"] == "zoomgain")
        self.assertEqual(paper["directions"], ["fine-grained"])
        self.assertEqual(paper["publication"]["state"], "preprint")
        self.assertIsNone(paper["publication"]["venue"])
        self.assertEqual(paper["code"]["url"], "https://github.com/inclusionAI/ZoomGain")
        self.assertEqual(paper["collection_url"], "https://huggingface.co/collections/inclusionAI/zoomgain")
        for lang in catalog.LANGS:
            self.assertIn(paper["collection_url"], catalog.paper_resources(self.data, paper, lang, True))
        self.assertEqual(catalog.render(self.data)["papers/references.bib"].count("eprint = {2611.14076}"), 1)
        for kind, expected, prefix in (
                ("models", {"ZoomGain-4B": None, "ZoomGain-9B": None}, "https://huggingface.co/inclusionAI/"),
                ("datasets", {"ZoomGain-RL-Data": "training", "ZoomGainBench": "evaluation"},
                 "https://huggingface.co/datasets/inclusionAI/")):
            assets = [a for a in self.data[kind] if a["paper"] == paper["id"]]
            self.assertEqual({a["name"]: a.get("role") for a in assets}, expected)
            for asset in assets:
                self.assertEqual(asset["url"], prefix + asset["name"])
                self.assertEqual((asset["track"], asset["availability"]), ("specialist", "open"))
                self.assertIsNone(asset["license"])

    def test_captionopd_has_a_citable_preprint_without_code_or_weights(self):
        paper = next(p for p in self.data["papers"] if p["id"] == "captionopd")
        self.assertEqual(paper["title"], "Describe, Don't Ask: Caption-Driven On-Policy Distillation for Fine-Grained Visual Perception")
        self.assertEqual((paper["directions"], paper["availability"]), (["fine-grained"], "open"))
        self.assertEqual(paper["arxiv"], "2611.32463")
        self.assertEqual(paper["url"], "https://arxiv.org/abs/2611.32463")
        self.assertEqual(len(paper["authors"]), 7)
        self.assertIsNone(paper["code"])
        for kind in ("models", "datasets"):
            self.assertFalse(any(a["paper"] == paper["id"] for a in self.data[kind]))
        for lang in catalog.LANGS:
            row = next(line for line in catalog.index(self.data, "papers", lang).splitlines() if paper["title"] in line)
            self.assertIn(catalog.PUBLICATION["preprint"][lang], row)
            self.assertIsNone(paper["publication"]["venue"])
            self.assertIn(paper["url"], row)
        self.assertIn(paper["arxiv"], catalog.render(self.data)["papers/references.bib"])

    def test_no_unknown_or_internal_fields(self):
        self.data["papers"][0]["internal_source"] = "local-only"
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_bad_urls_rejected(self):
        for url in ("http://github.com/inclusionAI/SingGuard", "https://github.com.evil.example/x",
                    "https://github.com/x?token=secret", "https://user:pass@github.com/x"):
            with self.assertRaises(ValueError):
                catalog.public_url(url)

    def test_missing_paper_and_progress_reference(self):
        self.data["datasets"][0]["paper"] = "absent"
        with self.assertRaises(ValueError):
            catalog.validate(self.data)
        self.data = copy.deepcopy(catalog.load())
        self.data["progress"][0]["resources"] = ["absent"]
        with self.assertRaises(ValueError):
            catalog.validate(self.data)

    def test_markdown_marker_contract(self):
        with self.assertRaises(ValueError):
            catalog.replace_block("missing markers", "content")
        text = f"before\n{catalog.BEGIN}\nold\n{catalog.END}\nafter"
        self.assertTrue(catalog.replace_block(text, "new").endswith("after"))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (catalog.ROOT / ".local").mkdir(exist_ok=True)

    def test_scanner_blocks_sensitive_content_and_media(self):
        specimens = ["https://" + "ata.atatech" + ".org/articles/1",
                     "/" + "Users/owner/private", "data:" + "image/png;base64," + "xyz",
                     b"\x00binary", b"\xff\xfe"]
        for value in specimens:
            content = value if isinstance(value, bytes) else value.encode()
            self.assertTrue(release_check.content_errors("sample", content))

    def test_clean_public_text(self):
        self.assertFalse(release_check.content_errors("README.md", b"SingVL public resource index"))

    def test_registered_readme_images(self):
        allowed = set(json.loads((catalog.ROOT / "public-files.json").read_text()))
        media = release_check.load_media(catalog.ROOT, allowed)
        self.assertEqual(len(media), 7)
        for name, record in media.items():
            content = (catalog.ROOT / name).read_bytes()
            self.assertFalse(release_check.image_errors(name, content, record))
            self.assertTrue(release_check.image_errors(name, content + b"unexpected", record))
            invalid = dict(record, width=record["width"] + 1)
            self.assertTrue(release_check.image_errors(name, content, invalid))

    def test_images_remain_fail_closed(self):
        allowed = set(json.loads((catalog.ROOT / "public-files.json").read_text()))
        media = release_check.load_media(catalog.ROOT, allowed)
        name = "assets/images/singvl-logo.png"
        content = (catalog.ROOT / name).read_bytes()
        self.assertTrue(release_check.content_errors("unregistered.png", content, media))
        path = catalog.ROOT / "README.md"
        for text in ('![unregistered](unregistered.png)', '<img src="unregistered.png">',
                     '<img src="https://example.com/unreviewed.png">'):
            self.assertTrue(release_check.reference_errors(catalog.ROOT, path, text, allowed, media))

    def test_bilingual_homepage_media_and_order(self):
        for name, heading in (("README.zh-CN.md", "## 研究成果与资源"),
                              ("README.md", "## Research and Resources")):
            text = (catalog.ROOT / name).read_text()
            for asset in ("singvl-logo", "overview", "fast-slow-assessment", "capability-map", "general-construction", "evaluation-system"):
                self.assertIn("assets/images/" + asset + ".png", text)
            self.assertNotIn("safety-adaptation.png", text)
            self.assertIn("<h1>SingVL: Strengthening and Unifying Specialist Capabilities in Vision-Language Models</h1>", text)
            self.assertLess(text.index("general-construction.png"), text.index(heading))
            self.assertEqual(text.count("<details>"), text.count("</details>"))
            self.assertEqual(text.count(catalog.BEGIN), 1)
            self.assertEqual(text.count(catalog.END), 1)

    def test_report_figure_provenance_and_display_sequence(self):
        expected = [
            ("overview", 1, "ac7840bb9208173808918d28ce9794b31507d5651c692a2e83dfa00b2e4cc794"),
            ("fast-slow-assessment", 2, "d98c1733a37fb859263704aea59f30343839e5011ca8791a74069a655f935006"),
            ("capability-map", 3, "e29ab7aa591c09292c072e329fbf9f8c58330112593da9a4548de1755805dc9c"),
            ("general-construction", 4, "28098a31b44c82e7622669b1ec06ac4557fe15818800581eeced448d5d060d68"),
            ("evaluation-system", 5, "419826ffdbda278ac55e58ce27d1c207470aa65888547907bc881f02e225fc8a"),
        ]
        allowed = set(json.loads((catalog.ROOT / "public-files.json").read_text()))
        media = release_check.load_media(catalog.ROOT, allowed)
        self.assertEqual(len(media), 7)
        chart = media["assets/images/benchmark-comparison.png"]["provenance"]
        self.assertEqual(chart["source_png_sha256"],
                         "62cdc86c84b0e1854ad1b0e0fc9f8369e48903961215649beb9f1ffe8e43624a")
        self.assertEqual(chart["source_pdf_sha256"],
                         "dc82b281b127e85b5ae412e7b02cb31f653212f3eeb0fafb006b5525f85f9022")
        for slug, figure, checksum in expected:
            record = media[f"assets/images/{slug}.png"]
            self.assertEqual(record["provenance"]["source_png_sha256"], checksum)
            self.assertEqual(record["provenance"]["report_figure"], figure)
        self.assertEqual(media["assets/images/singvl-logo.png"]["provenance"]["source_png_sha256"],
                         "5ae92ec834bc8befc7dd577fb4cafb588feb3c945228ace18e6368729c29ea10")
        for name in ("README.md", "README.zh-CN.md"):
            text = (catalog.ROOT / name).read_text()
            positions = [text.index(f"assets/images/{slug}.png") for slug, _, _ in expected]
            self.assertEqual(positions, sorted(positions))
            chart_link = "](assets/images/benchmark-comparison.png)](assets/images/benchmark-comparison.png)"
            self.assertEqual(text.count(chart_link), 1)
            self.assertLess(text.index(chart_link), positions[0])
            self.assertFalse(release_check.reference_errors(catalog.ROOT, catalog.ROOT / name,
                                                          text, allowed, media))
            self.assertNotIn("ARENA", text)
            self.assertNotIn("f5_cases", text)

    def test_decision_first_and_four_category_captions(self):
        english = (catalog.ROOT / "README.md").read_text()
        chinese = (catalog.ROOT / "README.zh-CN.md").read_text()
        for phrase in ("Both modes emit a short judgment first", "Fast mode stops there",
                       "slow mode continues in the same sequence", "fast multi-rule assessment only",
                       "one forward pass returns all short judgments", "not a fifth benchmark category"):
            self.assertIn(phrase, english)
        for phrase in ("两种模式统一先输出短判断", "快模式到此停止", "慢模式在同一序列继续",
                       "RI-Mask 仅用于多规则快判", "一次前向计算即可得到多个短判断", "不是第五类评测"):
            self.assertIn(phrase, chinese)
        self.assertNotIn("without requiring a serial invocation", english)
        self.assertNotIn("不要求每次先快后慢", chinese)
        self.assertIn("Public general, public safety, in-house specialist, and in-house end-to-end", english)
        self.assertIn("公开通用、公开安全、内部专精能力、内部端到端审核", chinese)

    def test_approval_is_fail_closed(self):
        # Temporary artifacts remain inside the explicitly authorized repository.
        with tempfile.TemporaryDirectory(dir=catalog.ROOT / ".local") as directory:
            root = Path(directory)
            self.assertTrue(release_check.approval_errors(root, "digest"))
            (root / ".local").mkdir()
            review = {key: True for key in ("content_review", "resource_rights_review", "repository_license_review", "destination_review", "user_publish_authorization")}
            review.update(destination="approved-destination", manifest_sha256="old")
            (root / ".local/release-approval.json").write_text(json.dumps(review))
            self.assertTrue(release_check.approval_errors(root, "new"))
            self.assertFalse(release_check.approval_errors(root, "old"))

    def test_current_worktree_and_ignored_materials(self):
        errors, names = release_check.audit()
        self.assertFalse(errors, errors)
        self.assertNotIn("docs/REPO_PLAN.md", names)
        self.assertNotIn(".local/review_inventory.json", names)
        result = subprocess.run(["git", "-C", str(catalog.ROOT), "check-ignore", "-q", ".local/review_inventory.json"])
        self.assertEqual(result.returncode, 0)

    def test_public_only_checkout_and_unexpected_file(self):
        with tempfile.TemporaryDirectory(dir=catalog.ROOT / ".local") as directory:
            root = Path(directory)
            manifest = json.loads((catalog.ROOT / "public-files.json").read_text())
            for name in manifest:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(catalog.ROOT / name, target)
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            errors, _ = release_check.audit(root)
            self.assertFalse(errors, errors)
            self.assertFalse((root / ".local/review_inventory.json").exists())
            (root / "unexpected.txt").write_text("Unreviewed fixture")
            errors, _ = release_check.audit(root)
            self.assertTrue(any("Not on publication allowlist" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
