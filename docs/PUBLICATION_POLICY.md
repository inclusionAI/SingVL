# Publication States / 状态规范

Resource access and scholarly review status are separate axes.

| Label | Meaning | Not implied |
| --- | --- | --- |
| 已开放 / Publicly available | The named resource has a verified public entry point | All related code, weights, or data are open; unrestricted redistribution |
| 论文已投稿 / Submitted | Submission is established by public evidence or explicit team confirmation | Acceptance, publication, or resource release |
| 待开放 / Pending | No verified downloadable release is listed | A promised date, approved license, or guaranteed future release |
| 研究中 / In research | Work remains under investigation or preparation | A completed model or validated performance |
| 公开预印本 / Public preprint | A paper can be read publicly | Peer-reviewed acceptance |
| 已录用 / Accepted | Acceptance is established by public evidence or explicit team confirmation | Camera-ready publication or released assets |

Explicit team confirmation is first-hand information and is preserved in catalog provenance metadata even when external pages have not yet reflected it. Such entries retain `source_type: team_confirmed` and a pre-publication disclosure/anonymous-review check, without a provenance suffix in displayed status labels. Their status is not downgraded to preprint solely because public search did not find the venue decision; no public proof URL is fabricated.

CaptionOPD、FineRich、DocGallery 和 REGARD 已有公开论文入口，计入公开论文数。ReflowDiff 仍待补充论文链接。REGARD 的代码和数据集暂未开放。ZwZ2 仅保留一个正式条目及其投稿状态与公开资源。CTRL 题名未定，仅列为研究线。技术报告首页六模型对比图（含 Gemma 4 31B IT）中的四类均分已获准公开；这一许可不涵盖其他内部评测分数、逐样本结果或原始业务素材。员工分工和内部网址也不公开。

## Current Evidence Boundaries

- ZwZ's official project page identifies ICML 2026. The OpenReview forum encountered a browser-verification page during this review, so the official project is the recorded venue source.
- ZoomGain is a public arXiv preprint, with independent specialist resources. [CaptionOPD](https://arxiv.org/abs/2611.32463) is a public preprint submitted to CVPR 2027. Neither record asserts conference acceptance.
- Causal Probing's arXiv comments explicitly state EMNLP 2026 Main acceptance.
- RoCo-ACE retains acceptance at EMNLP 2026 Main. S2V retains submission to AAAI 2027; ArmorOCR, LoMC, ZwZ2, FineRich, and ReflowDiff retain submission to ICLR 2027. These venue states retain first-hand provenance metadata; external venue evidence has not yet been synchronized, and disclosure checks remain flagged before publication.
- SingGuard-Bench remains pending according to its project resource table; S2V data have a paper description but no independently verified download here.
- Public model cards are distinct from the unified SingVL model, whose release and license are not announced here.

核对日期保存在 `data/catalog.json`。页面可访问性不是对文件内容、训练可复现性或下载完整性的验收；本次未下载模型或数据集。失效或访问受限的链接应标注原因，不能自动改成“未发布”，也不能以空值替代核验记录。
