<div align="center">

<img src="assets/images/singvl-logo.png" width="84" alt="">

<h1>SingVL: Strengthening and Unifying Specialist Capabilities in Vision-Language Models</h1>

### General foundations. Unified expertise. Fast-slow assessment.

**An efficient multimodal model that strengthens and unifies perception, reasoning, and cognition**

**English** · [简体中文](README.zh-CN.md)

**[SingVL Project Page](https://www.inclusion-ai.org/SingVL/)** · **[Technical Report (PDF)](https://www.inclusion-ai.org/SingVL/assets/SingVL-Technical-Report.pdf)** · [Papers](papers/README.md) · [Model weights](models/README.md) · [Datasets](datasets/README.md)

</div>

---

## Benchmark Results

[![Six-model comparison across four benchmark categories. SingVL scores 79.60 on public general, 81.12 on public safety, 70.61 on in-house specialist, and 89.52 on in-house end-to-end moderation.](assets/images/benchmark-comparison.png)](assets/images/benchmark-comparison.png)

SingVL (27B) outperforms its Qwen3.6-27B baseline in all four categories and leads the six models in three; Kimi-K3 leads on public general. Bars show category means on a 100-point scale. Compare models **within** each panel: the four vertical axes have different ranges.

### [Results by model size](https://www.inclusion-ai.org/SingVL/#sizes)

All three sizes improve on end-to-end content moderation. The 9B model gains the most (+30.22 points), with a 0.07-point drop on Public General.

| Evaluation | Lite (2B) | Base (9B) | Large (27B) |
| :--- | ---: | ---: | ---: |
| Matched baseline | Qwen3.5-2B | Qwen3.5-9B | Qwen3.6-27B |
| Public General | 64.97 (+0.64) | 75.78 (−0.07) | 79.60 (+5.07) |
| In-House Specialist | 59.16 (+12.53) | 66.27 (+10.18) | 70.61 (+10.61) |
| End-to-End Content Moderation | 76.00 (+28.74) | 85.90 (+30.22) | 89.52 (+17.12) |
| Business Adaptation | 79.63 (+17.83) | 84.52 (+10.59) | 85.93 (+3.23) |
| Global | 65.91 (+14.98) | 73.70 (+12.86) | 77.41 (+10.09) |

Scores are on a 100-point scale. Parentheses show the point difference from the matched baseline. Business Adaptation measures application-specific tasks, distinct from Public Safety in the chart above. Global is an independent aggregate, not the mean of the four rows.

## What SingVL Brings

**SingVL** strengthens and unifies specialist capabilities while preserving the general abilities of a vision-language model. It supports image question answering, document understanding and video analysis, as well as rule-guided fast-slow cooperative assessment. **Content safety is a principal application, not the only purpose of the model.**

- **Stronger understanding**: improve perception, reasoning and cognition through specialist development, then consolidate the expertise into one foundation.
- **Cooperative assessment**: emit a short judgment first; fast mode stops there, while slow mode continues with evidence and rule analysis in the same sequence.
- **Adaptable applications**: extend the general construction with domain knowledge and adaptation, accounting for quality and inference budgets.

See [Research and Resources](#research-and-resources) for papers, specialist models, and datasets.

## SingVL Overview

[![SingVL overview: unified problem formulation, capability construction and rule-guided fast-slow application](assets/images/overview.png)](assets/images/overview.png)

*Figure 1. A common multimodal interface, offline capability consolidation, and decision-first application. Teachers provide supervision only during training; one unified model handles inference.*

## One Foundation, Cooperative Fast and Slow Modes

[![Decision-first inference and RI-Mask parallel fast judgments in SingVL](assets/images/fast-slow-assessment.png)](assets/images/fast-slow-assessment.png)

*Figure 2. Both modes emit a short judgment first. Fast mode stops there; slow mode continues in the same sequence to check evidence and rules. RI-Mask applies to fast multi-rule assessment only.*

The ace-of-spades example illustrates how the first-token judgment and its confidence can be used to stop or continue the analysis. In the lower panel, several questions share the computation on one image. Each branch sees only the shared content and its own question and options, so one forward pass returns all short judgments.

**[RI-Mask latency in fast mode](https://www.inclusion-ai.org/SingVL/#fastslow).** Checking 30 rules against a shared 2,048-token text took **266.0 ms** with RI-Mask. With identical 4B weights and per-rule prompts, SGLang Batch took 5,212.0 ms without prefix caching and 655.0 ms with caching. RI-Mask was **19.59×** and **2.46×** faster, respectively.

## Three Capability Families, One Foundation

**ZwZ** transfers regional supervision to the full image; **[ZwZ2](https://arxiv.org/abs/2610.37037)** connects evidence across regions. Two complementary approaches explore what supervision to use: **ZoomGain** builds questions from details revealed by zooming, while **[CaptionOPD](https://arxiv.org/abs/2611.32463)** uses region descriptions instead of custom questions. The checkpoints listed below are independent specialist releases, not unified SingVL weights.

[![Eight specialist examples: four perception tasks, two reasoning tasks and two cognition tasks](assets/images/capability-map.png)](assets/images/capability-map.png)

*Figure 3. Eight examples illustrate perception (a–d), reasoning (e–f) and cognition (g–h). They show what each specialist does, not evaluation results. Domain expertise is an application of cognition.*

| Family | Specialist directions | Purpose |
| --- | --- | --- |
| **Perception** | Fine-grained images, video, adversarial OCR, text-rich images | Recover details and connect spatial, structural and temporal evidence |
| **Reasoning** | Jailbreak/intent understanding, instruction following | Interpret intent and apply the current conditions and exceptions |
| **Cognition** | Domain knowledge injection and domain knowledge experts | Understand the facts, context and domain knowledge behind visible content |

## From Specialists to Unified Capabilities

**Specialist strengthening → expert-augmented SFT → MOPD → multidimensional evaluation and attribution.**

[![Four-stage SingVL construction: specialist supervision, expert-augmented SFT, MOPD consolidation, and evaluation-driven iteration](assets/images/general-construction.png)](assets/images/general-construction.png)

*Figure 4. Specialists provide demonstrations for expert-augmented SFT and teacher supervision for MOPD. Evaluation and attribution guide the next round of training. The yellow dashed box marks two additions for safety: refusal calibration and safety-knowledge CPT.*

Expert-augmented SFT establishes shared task behavior and narrows the gap between the base model and specialists. MOPD builds on that foundation, consolidating and improving capabilities through teacher supervision on the student's own trajectories. Evaluation checks both **specialist transfer and general-capability retention**, feeding observed failure patterns into the next iteration.

The team's [SF-MOPD paper](https://arxiv.org/abs/2610.02324) studies capability preservation during multi-teacher training. See [methodological context](docs/BACKGROUND.md) for its relationship to external MOPD and the distinction between training-time slow/fast models and inference-time fast/slow reasoning.

## Safety Adaptation: Four Stages to Six Functional Roles

For content safety, the general construction adds **refusal calibration** and **safety-knowledge continual pre-training (CPT)**, while cognition is instantiated through safety-domain knowledge experts.

See the yellow dashed box in [Figure 4](assets/images/general-construction.png). The six functional roles are not six sequential parameter updates.

Refusal calibration targets inappropriate refusal on legitimate analysis; safety-knowledge CPT expands domain context. Specialists can be developed independently, and evaluation produces measurements and update directions rather than a new checkpoint. The figure describes the construction, not measured results or release status for every model variant.

## Evaluation System

[![SingVL evaluation system: four benchmark categories, unified evaluation and evidence-driven attribution](assets/images/evaluation-system.png)](assets/images/evaluation-system.png)

*Figure 5. Public general, public safety, in-house specialist, and in-house end-to-end content moderation benchmarks show where performance changes. Per-example analysis traces errors to missed evidence, missing knowledge or misapplied rules.*

Atomic checks and case clustering turn per-example results into a diagnostic suite for model training and application. Attribution is not a fifth benchmark category. Held-out examples remain evaluation-only.

## [12 Technical Insights](https://www.inclusion-ai.org/SingVL/#findings)

| Area | Specialist capabilities and training stages |
| :--- | :--- |
| [Perception](https://www.inclusion-ai.org/SingVL/#findings-perception) | Fine-Grained Image Perception, Video Understanding, Adversarial OCR, Text-Rich Understanding |
| [Reasoning](https://www.inclusion-ai.org/SingVL/#findings-reasoning) | Intent Understanding, Instruction Following |
| [Cognition](https://www.inclusion-ai.org/SingVL/#findings-cognition) | Knowledge Injection, Domain Expertise |
| [Training](https://www.inclusion-ai.org/SingVL/#findings-training) | Refusal Suppression, Safety Knowledge CPT, Expert-Augmented SFT, Multi-Teacher On-Policy Distillation (MOPD) |

## Research and Resources

<!-- BEGIN GENERATED CATALOG -->

Resource snapshot: 2026-12-17.

| Resource | Publicly accessible | Pending release / link |
| --- | --- | --- |
| [Papers](papers/README.md) | 14 | 2 |
| [Model weights](models/README.md) | 13 | 1 |
| [Datasets](datasets/README.md) | 8 | 3 |

Browse by capability family and specialist direction, with related papers, models and datasets together. Public entries are deduplicated by verified identifiers; link-pending manuscripts are excluded from the public-paper count.

### Perception

#### Fine-grained image perception

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [ZwZ](https://arxiv.org/abs/2602.11858) | Transfers region-level supervision to full-image perception.<br>[Published: ICML 2026](https://github.com/inclusionAI/Zooming-without-Zooming) | [Code](https://github.com/inclusionAI/Zooming-without-Zooming)<br>Models: [ZwZ-2B](https://huggingface.co/inclusionAI/ZwZ-2B), [ZwZ-4B](https://huggingface.co/inclusionAI/ZwZ-4B), [ZwZ-7B](https://huggingface.co/inclusionAI/ZwZ-7B), [ZwZ-8B](https://huggingface.co/inclusionAI/ZwZ-8B)<br>Training data: [ZwZ-RL-VQA](https://huggingface.co/datasets/inclusionAI/ZwZ-RL-VQA)<br>Benchmarks: [ZoomBench](https://huggingface.co/datasets/inclusionAI/ZoomBench) |
| [ZwZ2](https://arxiv.org/abs/2610.37037) | Extends ZwZ from local details to multi-region evidence connection. EvidenceConnect synthesizes comparison, aggregation and chaining questions from high-resolution regional views, verifies cross-model agreement and region dependence, then trains with full-image RL without extra SFT; transfers to spatial, embodied, long-context, agent and general visual reasoning tasks.<br>Submitted (not accepted): ICLR 2027 | [Code](https://github.com/inclusionAI/Zooming-without-Zooming-v2)<br>Models: [ZwZ2-4B](https://huggingface.co/inclusionAI/ZwZ2-4B), [ZwZ2-9B](https://huggingface.co/inclusionAI/ZwZ2-9B), [ZwZ2-27B](https://huggingface.co/inclusionAI/ZwZ2-27B)<br>Training data: [ZwZ2-RL-VQA](https://huggingface.co/datasets/inclusionAI/ZwZ2-RL-VQA) |
| [ZoomGain](https://arxiv.org/abs/2611.14076) | Builds full-image questions from details revealed by zooming in. Multiple models check each answer on the crop; further checks reject questions that are ambiguous in the full image or answerable without it. The paper reports 9,000 training examples and a bilingual, 1,000-question benchmark.<br>[Public preprint](https://arxiv.org/abs/2611.14076) | [Code](https://github.com/inclusionAI/ZoomGain)<br>[Hugging Face collection](https://huggingface.co/collections/inclusionAI/zoomgain)<br>Models: [ZoomGain-4B](https://huggingface.co/inclusionAI/ZoomGain-4B), [ZoomGain-9B](https://huggingface.co/inclusionAI/ZoomGain-9B)<br>Training data: [ZoomGain-RL-Data](https://huggingface.co/datasets/inclusionAI/ZoomGain-RL-Data)<br>Benchmarks: [ZoomGainBench](https://huggingface.co/datasets/inclusionAI/ZoomGainBench) |
| [CaptionOPD](https://arxiv.org/abs/2611.32463) | CaptionOPD uses the same prompts across images to describe each boxed region from different angles: overview, parts, color, count, text or layout. The model sees the crop as teacher and the full image as student; only boxes are needed, not custom QA or a larger teacher. On identical images and regions, the paper reports gains over QA-based on-policy distillation on several fine-grained and general perception benchmarks.<br>Submitted (not accepted): CVPR 2027 | No verified code, model or dataset link |

#### Video understanding

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [S2V](https://arxiv.org/abs/2608.20814) | Uses segment-grounded supervision for long-video understanding.<br>Submitted (not accepted): AAAI 2027 | Training data: S2V training data (S2V-10K) (Not released / pending) |
| CTRL (research line) | Cross-frame aggregation and event localization; formal paper title pending.<br>In research (team-provided) | Title pending; not counted as a paper |

#### Adversarial OCR

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [ArmorOCR](https://arxiv.org/abs/2608.20122) | Studies grounded recognition of visually perturbed text.<br>Submitted (not accepted): ICLR 2027 | [Code](https://github.com/ant-research/ArmorOCR)<br>Models: [ArmorOCR](https://huggingface.co/inclusionAI/ArmorOCR)<br>Benchmarks: [AdvSpot (public)](https://huggingface.co/datasets/inclusionAI/advspot-public) |

#### Text-rich image understanding

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [FineRich](https://arxiv.org/abs/2612.11339) | Uses HTML synthesis to trace answers to text and regions. A teacher with a magnified crop guides a full-page student before multi-task GRPO. FRBench tests fine-grained reading and grounding.<br>Submitted (not accepted): ICLR 2027 | [PDF](https://arxiv.org/pdf/2612.11339v1)<br>[Code](https://github.com/inclusionAI/FineRich)<br>[Hugging Face collection](https://huggingface.co/collections/inclusionAI/finerich)<br>Benchmarks: [FRBench](https://huggingface.co/datasets/inclusionAI/finerich) |
| [DocGallery](https://arxiv.org/abs/2612.01118) | Tests multi-hop reasoning across regions of a page. The 932 questions across 120 documents include program-computed answers, evidence regions and intermediate results.<br>[Public preprint](https://arxiv.org/abs/2612.01118) | [Code](https://github.com/inclusionAI/DocGallery)<br>Benchmarks: [DocGallery](https://huggingface.co/datasets/inclusionAI/DocGallery) |
| [REGARD](https://arxiv.org/abs/2612.20606) | Tests whether models locate every target matching a query and reason about relationships between specified regions. Code and data are forthcoming.<br>[Public preprint](https://arxiv.org/abs/2612.20606) | Benchmarks: REGARD (Not released / pending) |
| ReflowDiff | Studies content comparison across document layouts.<br>Submitted (not accepted): ICLR 2027 | Public paper link pending |

### Reasoning

#### Jailbreak and intent understanding

No standalone paper, model or dataset entry is listed for this direction yet.

#### Instruction following

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [SingGuard](https://arxiv.org/abs/2606.22873) | Prior independent work on runtime policies and multimodal guardrails.<br>[Public preprint](https://arxiv.org/abs/2606.22873) | [Code](https://github.com/inclusionAI/SingGuard)<br>Models: [SingGuard-2b](https://huggingface.co/inclusionAI/SingGuard-2b), [SingGuard-4b](https://huggingface.co/inclusionAI/SingGuard-4b), [SingGuard-8b](https://huggingface.co/inclusionAI/SingGuard-8b)<br>Benchmarks: SingGuard-Bench (Not released / pending) |

### Cognition

#### Domain knowledge injection

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [RoCo-ACE](https://arxiv.org/abs/2607.24771) | Studies targeted knowledge acquisition with general-capability retention.<br>Accepted: EMNLP 2026 Main | No verified code, model or dataset link |

#### Domain expertise in concrete applications

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [SingGuard](https://arxiv.org/abs/2606.22873) | Prior independent work on runtime policies and multimodal guardrails.<br>[Public preprint](https://arxiv.org/abs/2606.22873) | [Code](https://github.com/inclusionAI/SingGuard)<br>Models: [SingGuard-2b](https://huggingface.co/inclusionAI/SingGuard-2b), [SingGuard-4b](https://huggingface.co/inclusionAI/SingGuard-4b), [SingGuard-8b](https://huggingface.co/inclusionAI/SingGuard-8b)<br>Benchmarks: SingGuard-Bench (Not released / pending) |

### Consolidation, Adaptation and Mechanistic Analysis

These research tracks support capability unification and application; they are not additional capability families.

#### Capability unification

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [SF-MOPD](https://arxiv.org/abs/2610.02324) | Studies capability preservation during multi-teacher distillation.<br>[Public preprint](https://arxiv.org/abs/2610.02324) | No verified code, model or dataset link |

#### Safety adaptation

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [LoMC](https://arxiv.org/abs/2606.13709) | Studies localized parameter interventions for refusal behavior.<br>Submitted (not accepted): ICLR 2027 | No verified code, model or dataset link |

#### Mechanistic analysis

| Research outcome | Focus and status | Related resources |
| --- | --- | --- |
| [Causal Probing](https://arxiv.org/abs/2605.05593) | Probes internal visual representations and their relationship to reasoning.<br>[Accepted: EMNLP 2026 Main](https://arxiv.org/abs/2605.05593) | No verified code, model or dataset link |
| STAS | Mitigates visual hallucinations at inference time. A cross-modal router selects a steering direction in a low-dimensional orthogonal subspace for each input; the model's uncertainty sets the intervention strength for each generated token.<br>Submitted (not accepted): CVPR 2027 | Public paper link pending<br>[Code](https://github.com/hehehahi4/STAS) |

<!-- END GENERATED CATALOG -->

## Status and Release Notes

<details>
<summary>Publication status, model availability, and usage boundaries</summary>

Disclosure and anonymous-review requirements must be checked before publication. Submission is not acceptance. Manuscripts awaiting a public link and the CTRL research line appear in their specialist groups but do not count as publicly accessible papers.

A public paper does not imply that its code or data is available. See the [status policy](docs/PUBLICATION_POLICY.md).

Six functional components do not mean six serial parameter updates; evaluation produces measurements, not a new checkpoint. Both modes begin with a short judgment: fast stops, while slow continues with evidence and rule analysis in the same sequence. Method publication does not establish adoption in every checkpoint, calibrated probabilities, or completed factuality validation.

Private business data, internal scores, and unapproved examples are excluded. Specialist results are not unified-model performance, and development priorities do not promise release dates.

</details>

## License and Contributions

Models and datasets retain their upstream terms; no blanket license is assigned to them or to unreleased SingVL assets. See [license policy](LICENSE_POLICY.md), [contribution guidance](CONTRIBUTING.md), [maintenance](docs/MAINTENANCE.md), and [release checks](docs/RELEASE.md).
