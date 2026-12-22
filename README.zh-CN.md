<div align="center">

<img src="assets/images/singvl-logo.png" width="84" alt="">

<h1>SingVL: Strengthening and Unifying Specialist Capabilities in Vision-Language Models</h1>

### 通用本领打底 · 多类专长合一 · 研判快慢有方

**一款强化并统一感知、推理、认知专长的高效多模态大模型**

[English](README.md) · **简体中文**

**[SingVL 项目主页](https://www.inclusion-ai.org/SingVL/)** · **[arXiv:2612.33738](https://arxiv.org/abs/2612.33738)** · **[英文技术报告（PDF）](https://www.inclusion-ai.org/SingVL/assets/SingVL-Technical-Report.pdf)**

[研究论文](papers/README.zh-CN.md) · [模型权重](models/README.zh-CN.md) · [数据集](datasets/README.zh-CN.md)

</div>

---

## 评测结果

[![四类评测、六个模型对比。SingVL 在公开通用、公开安全、内部专精能力、内部端到端审核上的均分分别为 79.60、81.12、70.61、89.52。](assets/images/benchmark-comparison.png)](assets/images/benchmark-comparison.png)

SingVL（27B）在四类评测上的均分均高于基座 Qwen3.6-27B，并在其中三类居六个模型之首；公开通用类由 Kimi-K3 领先。图中分数为百分制类别均分，各子图纵轴范围不同，柱高应在**同一子图内**比较。

### [三种尺寸与同规模基座的对比](https://www.inclusion-ai.org/SingVL/#sizes)

三种尺寸的端到端内容审核得分均有提升，其中 9B 提升最大（+30.22 分），公开通用得分下降 0.07 分。

| 评测维度 | Lite (2B) | Base (9B) | Large (27B) |
| :--- | ---: | ---: | ---: |
| 对照基座 | Qwen3.5-2B | Qwen3.5-9B | Qwen3.6-27B |
| 公开通用 | 64.97 (+0.64) | 75.78 (−0.07) | 79.60 (+5.07) |
| 内部专精能力 | 59.16 (+12.53) | 66.27 (+10.18) | 70.61 (+10.61) |
| 端到端内容审核 | 76.00 (+28.74) | 85.90 (+30.22) | 89.52 (+17.12) |
| 业务适配 | 79.63 (+17.83) | 84.52 (+10.59) | 85.93 (+3.23) |
| 全局 | 65.91 (+14.98) | 73.70 (+12.86) | 77.41 (+10.09) |

表中为 SingVL 的百分制得分，括号内为相对同规模基座的分差。业务适配单独评测具体应用任务，与上图的公开安全评测不同。全局得分独立统计，不是前四项的均值。

## SingVL 能做什么

**SingVL** 在保持通用视觉语言模型能力的前提下，强化并统一多类专精能力。它既服务于图像问答、文档理解和视频分析，也能依据给定规则开展快慢协同研判。**内容安全是重点落地场景，而不是模型能力的唯一用途。**

- **把理解能力练强**：围绕感知、推理、认知逐个攻坚，再把专家专长汇入统一基座。
- **让判断快慢有方**：统一先输出短判断，快模式到此停止，慢模式在同一序列继续证据与规则分析。
- **让能力进入应用**：沿用通用构建路线，按领域补充知识与适配，兼顾质量与推理预算。

论文、专精模型和数据集入口见[研究成果与资源](#研究成果与资源)。

## SingVL 整体框架

[![SingVL 总览：统一问题定义、统一能力构建与规则驱动快慢协同应用](assets/images/overview.png)](assets/images/overview.png)

*图 1 · 统一多模态接口、离线能力整合与决策优先应用。教师仅在训练期提供监督，统一模型承担推理。*

## 同一基座，快慢协同

[![SingVL 决策优先推理与 RI-Mask 并行快判](assets/images/fast-slow-assessment.png)](assets/images/fast-slow-assessment.png)

*图 2 · 两种模式统一先输出短判断：快模式到此停止，慢模式在同一序列继续核对证据与规则。RI-Mask 仅用于多规则快判。*

上半图以黑桃 A 为例，展示如何根据首词元判断和置信分数选择直接返回或继续分析。下半图对同一张图像同时提问：各分支共享图像计算，但只能读取自己的问题与候选选项，一次前向计算即可得到多个短判断。

**[RI-Mask 多规则快判](https://www.inclusion-ai.org/SingVL/#fastslow)**：使用相同的 4B 模型权重和逐条规则提示词，对同一段 2,048 token 的文本检查 30 条规则，RI-Mask 耗时 **266.0 ms**。SGLang Batch 关闭和开启前缀缓存时分别耗时 5,212.0 ms 和 655.0 ms，RI-Mask 相对两者分别加速 **19.59 倍**和 **2.46 倍**。

## 三大能力，一套基座

**ZwZ** 将区域监督迁移到全图，**[ZwZ2](https://arxiv.org/abs/2610.37037)** 进一步连接多区域证据。另两项工作探索如何构造监督：**ZoomGain** 从放大后才看清的细节出题，**[CaptionOPD](https://arxiv.org/abs/2611.32463)** 则用区域描述替代逐图问答。下方列出的权重属于独立专项，不代表统一 SingVL 权重已发布。

[![八个专家任务示例：四项感知、两项推理和两项认知](assets/images/capability-map.png)](assets/images/capability-map.png)

*图 3 · 八个案例分别展示感知（a–d）、推理（e–f）与认知（g–h）专家的任务，不代表评测结果。领域专长是认知能力在具体垂类中的体现。*

| 能力 | 专项方向 | 解决的问题 |
| --- | --- | --- |
| **感知** | 细粒度图像、视频、对抗 OCR、富文本理解 | 把局部细节看清，把空间、结构与时序证据关联起来 |
| **推理** | 越狱攻击与意图理解、指令遵循 | 辨清真实意图，按当前条件和例外执行判断 |
| **认知** | 垂类知识注入、领域知识专家 | 不只识别内容，还能理解背后的事实、语境与领域知识 |

## 从专家专长到统一能力

**专家能力强化 → 专家增强 SFT → MOPD 合训 → 多维度评测与归因。**

[![SingVL 四阶段构建：独立专家提供监督，经专家增强 SFT 与 MOPD 汇入统一模型，再由评测归因推动迭代](assets/images/general-construction.png)](assets/images/general-construction.png)

*图 4 · 专家为专家增强 SFT 提供示范数据，为 MOPD 提供教师监督。评测与归因指导下一轮训练。黄色虚线框标出安全审核新增的两个环节：拒答校准和安全知识 CPT。*

专家增强 SFT 打底，建立共享任务行为并缩小基座与专家的差距；MOPD 拔高，在学生自身生成轨迹上吸收教师监督，整合并提升能力。评测同时检查**专精能力迁移与通用能力保持**，将失败模式反馈到下一轮能力建设。

团队的 [SF-MOPD 论文](https://arxiv.org/abs/2610.02324)研究多教师训练中的能力保持。它与外部 MOPD 的关系，以及训练期快慢模型与推理期快慢思考的区别，见[方法背景说明](docs/BACKGROUND.md)。

## 安全场景拓展：从通用四阶段到六个功能环节

面向内容安全，在通用构建路线中增加**拒答校准**与**安全知识持续预训练（CPT）**，并将认知专家具体化为安全领域知识专家。

见[图 4 的黄色虚线框](assets/images/general-construction.png)。六个功能环节不等于六次串行参数更新。

拒答校准关注合法分析任务中的不当拒答，安全知识 CPT 补充领域背景。专家仍可独立建设，评测提供结果与改进方向，不产生新的训练检查点。该图表示技术路线，不替代每个模型版本的实测与发布说明。

## 四类评测验证

[![SingVL 评测系统：四类评测覆盖、统一评测与证据驱动归因](assets/images/evaluation-system.png)](assets/images/evaluation-system.png)

*图 5 · 公开通用、公开安全、内部专精能力、内部端到端审核四类评测反映各项能力的变化。逐样本分析进一步区分错误源于证据遗漏、知识缺失还是规则误用。*

逐样本评测结果经逐项核查和案例聚类形成诊断集，用于指导模型训练与应用。归因不是第五类评测；留出样本仅用于评测。

## [12 条技术洞察](https://www.inclusion-ai.org/SingVL/#findings)

| 方向 | 专家能力与训练环节 |
| :--- | :--- |
| [感知](https://www.inclusion-ai.org/SingVL/#findings-perception) | 细粒度图像感知、视频理解、对抗 OCR、富文本理解 |
| [推理](https://www.inclusion-ai.org/SingVL/#findings-reasoning) | 意图理解、指令遵循 |
| [认知](https://www.inclusion-ai.org/SingVL/#findings-cognition) | 知识注入、领域专长 |
| [训练](https://www.inclusion-ai.org/SingVL/#findings-training) | 去拒答、安全知识 CPT、专家增强 SFT、多教师在策略蒸馏（MOPD） |

## 研究成果与资源

<!-- BEGIN GENERATED CATALOG -->

资源核对日期：2026-12-17。

| 资源 | 已有公开入口 | 待开放 / 链接待补 |
| --- | --- | --- |
| [研究论文](papers/README.zh-CN.md) | 14 | 2 |
| [模型权重](models/README.zh-CN.md) | 13 | 1 |
| [数据集](datasets/README.zh-CN.md) | 8 | 3 |

按“能力大类 → 具体专项”展示，相关论文、模型与数据集放在同一专项下。公开条目按已核实标识去重，链接待补稿件不计入公开论文数。

### 感知

#### 细粒度图像感知

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [ZwZ](https://arxiv.org/abs/2602.11858) | 将局部区域监督迁移为全图细粒度感知能力。<br>[已发表: ICML 2026](https://github.com/inclusionAI/Zooming-without-Zooming) | [代码](https://github.com/inclusionAI/Zooming-without-Zooming)<br>模型: [ZwZ-2B](https://huggingface.co/inclusionAI/ZwZ-2B), [ZwZ-4B](https://huggingface.co/inclusionAI/ZwZ-4B), [ZwZ-7B](https://huggingface.co/inclusionAI/ZwZ-7B), [ZwZ-8B](https://huggingface.co/inclusionAI/ZwZ-8B)<br>训练数据: [ZwZ-RL-VQA](https://huggingface.co/datasets/inclusionAI/ZwZ-RL-VQA)<br>评测集: [ZoomBench](https://huggingface.co/datasets/inclusionAI/ZoomBench) |
| [ZwZ2](https://arxiv.org/abs/2610.37037) | 沿 ZwZ 从局部细节走向多区域证据连接。EvidenceConnect 用区域高清视角合成比较、聚合与多步关联问题，以跨模型一致性和区域消融核验证据依赖，再以全图 RL 训练，无需额外 SFT；迁移至空间感知、具身推理、长上下文、智能体和通用视觉推理任务。<br>[公开预印本](https://arxiv.org/abs/2610.37037) | [代码](https://github.com/inclusionAI/Zooming-without-Zooming-v2)<br>模型: [ZwZ2-4B](https://huggingface.co/inclusionAI/ZwZ2-4B), [ZwZ2-9B](https://huggingface.co/inclusionAI/ZwZ2-9B), [ZwZ2-27B](https://huggingface.co/inclusionAI/ZwZ2-27B)<br>训练数据: [ZwZ2-RL-VQA](https://huggingface.co/datasets/inclusionAI/ZwZ2-RL-VQA) |
| [ZoomGain](https://arxiv.org/abs/2611.14076) | 从放大后才看清的细节构造全图问答。多个模型在局部放大图上核对答案，再剔除全图中有歧义或仅凭语言先验就能回答的问题。论文报告了 9,000 条训练样本和含 1,000 道题的双语评测集。<br>[公开预印本](https://arxiv.org/abs/2611.14076) | [代码](https://github.com/inclusionAI/ZoomGain)<br>[Hugging Face 合集](https://huggingface.co/collections/inclusionAI/zoomgain)<br>模型: [ZoomGain-4B](https://huggingface.co/inclusionAI/ZoomGain-4B), [ZoomGain-9B](https://huggingface.co/inclusionAI/ZoomGain-9B)<br>训练数据: [ZoomGain-RL-Data](https://huggingface.co/datasets/inclusionAI/ZoomGain-RL-Data)<br>评测集: [ZoomGainBench](https://huggingface.co/datasets/inclusionAI/ZoomGainBench) |
| [CaptionOPD](https://arxiv.org/abs/2611.32463) | CaptionOPD 用一组与图像无关的固定模板，引导模型从整体、部件、颜色、数量、文字和布局等角度描述同一区域。同一模型看放大裁剪图时作教师，看全图时作学生；只需区域框，无需定制问答或更大的教师。论文报告，在使用相同图像和区域时，描述式同策略蒸馏在多项细粒度及通用感知评测中优于问答式同策略蒸馏。<br>[公开预印本](https://arxiv.org/abs/2611.32463) | 暂无已核实的代码、模型或数据集入口 |

#### 视频理解

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [S2V](https://arxiv.org/abs/2608.20814) | 以片段级监督支持长视频中的局部证据理解。<br>已录用: AAAI 2027 | 训练数据: S2V training data (S2V-10K) (待开放) |
| CTRL（研究线） | 跨帧聚合与事件时间定位；正式论文题名待定。<br>研究中（团队材料提供） | 题名待定，不计论文数 |

#### 对抗 OCR 理解

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [ArmorOCR](https://arxiv.org/abs/2608.20122) | 研究受扰视觉文字的定位与识别。<br>已录用: ICLR 2027 | [代码](https://github.com/ant-research/ArmorOCR)<br>模型: [ArmorOCR](https://huggingface.co/inclusionAI/ArmorOCR)<br>评测集: [AdvSpot (public)](https://huggingface.co/datasets/inclusionAI/advspot-public) |

#### 富文本理解

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [FineRich](https://arxiv.org/abs/2612.11339) | 通过 HTML 合成将答案追溯至原文和位置，以局部放大图指导整页阅读，再进行多任务 GRPO 训练。FRBench 评测细粒度识别与定位。<br>已录用: ICLR 2027 | [PDF](https://arxiv.org/pdf/2612.11339v1)<br>[代码](https://github.com/inclusionAI/FineRich)<br>[Hugging Face 合集](https://huggingface.co/collections/inclusionAI/finerich)<br>评测集: [FRBench](https://huggingface.co/datasets/inclusionAI/finerich) |
| [DocGallery](https://arxiv.org/abs/2612.01118) | 评测同一页面内的跨区域多跳推理。120 份文档共 932 道题，均提供程序计算的参考答案、证据区域与中间结果。<br>[公开预印本](https://arxiv.org/abs/2612.01118) | [代码](https://github.com/inclusionAI/DocGallery)<br>评测集: [DocGallery](https://huggingface.co/datasets/inclusionAI/DocGallery) |
| [REGARD](https://arxiv.org/abs/2612.20606) | 评测模型能否找全符合条件的目标，并推断指定区域之间的关系。代码和数据集待开放。<br>[公开预印本](https://arxiv.org/abs/2612.20606) | 评测集: REGARD (待开放) |
| ReflowDiff | 研究跨版式文档的内容对应与比较。<br>已录用: ICLR 2027 | 论文公开链接待补 |

### 推理

#### 越狱攻击与意图理解

当前目录尚无该专项的独立论文、模型或数据集入口。

#### 指令遵循

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [SingGuard](https://arxiv.org/abs/2606.22873) | 运行时规则与多模态安全研判的前序独立成果。<br>[公开预印本](https://arxiv.org/abs/2606.22873) | [代码](https://github.com/inclusionAI/SingGuard)<br>模型: [SingGuard-2b](https://huggingface.co/inclusionAI/SingGuard-2b), [SingGuard-4b](https://huggingface.co/inclusionAI/SingGuard-4b), [SingGuard-8b](https://huggingface.co/inclusionAI/SingGuard-8b)<br>评测集: SingGuard-Bench (待开放) |

### 认知

#### 垂类知识注入

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [RoCo-ACE](https://arxiv.org/abs/2607.24771) | 研究定向知识获取与通用能力保持。<br>已录用: EMNLP 2026 Main | 暂无已核实的代码、模型或数据集入口 |

#### 具体应用中的领域专家

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [SingGuard](https://arxiv.org/abs/2606.22873) | 运行时规则与多模态安全研判的前序独立成果。<br>[公开预印本](https://arxiv.org/abs/2606.22873) | [代码](https://github.com/inclusionAI/SingGuard)<br>模型: [SingGuard-2b](https://huggingface.co/inclusionAI/SingGuard-2b), [SingGuard-4b](https://huggingface.co/inclusionAI/SingGuard-4b), [SingGuard-8b](https://huggingface.co/inclusionAI/SingGuard-8b)<br>评测集: SingGuard-Bench (待开放) |

### 合训、适配与机制分析

以下是支撑能力统一与应用的研究路线，不另设能力大类。

#### 能力统一构建

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [SF-MOPD](https://arxiv.org/abs/2610.02324) | 研究多教师蒸馏中的能力保持。<br>[公开预印本](https://arxiv.org/abs/2610.02324) | 暂无已核实的代码、模型或数据集入口 |

#### 安全场景扩展

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [LoMC](https://arxiv.org/abs/2606.13709) | 研究局部参数干预与拒答行为。<br>已录用: ICLR 2027 | 暂无已核实的代码、模型或数据集入口 |

#### 机制分析

| 研究成果 | 研究重点与状态 | 相关资源 |
| --- | --- | --- |
| [Causal Probing](https://arxiv.org/abs/2605.05593) | 分析内部视觉表征及其与推理的关系。<br>[已录用: EMNLP 2026 Main](https://arxiv.org/abs/2605.05593) | 暂无已核实的代码、模型或数据集入口 |
| STAS | 在推理时缓解视觉幻觉：跨模态路由器在低维正交子空间中为每个输入选择干预方向，再依据模型的不确定性逐个调整生成词元的干预强度。 | 论文公开链接待补<br>[代码](https://github.com/hehehahi4/STAS) |

<!-- END GENERATED CATALOG -->

## 状态与开放说明

<details>
<summary>论文状态、模型开放与使用边界</summary>

仅已录用或已发表的论文标注会议名称。公开链接待补的稿件和 CTRL 研究线不计入已公开论文数。

论文公开不代表其代码或数据已开放，详见[状态规范](docs/PUBLICATION_POLICY.md)。

六个功能环节不是六次串行参数更新，评测不产生新的训练检查点。两种模式均先输出短判断，快模式停止，慢模式在同一序列继续证据与规则分析；方法公开不代表每个检查点均已采用，也不自动证明概率校准或事实性验证完成。

内部业务数据、私有分数及未获准案例不进入本仓库。专项成果不代替统一模型成绩，研究方向不构成发布时间承诺。

</details>

## 许可与贡献

模型与数据集保留各自上游条款，不统一授权，也不为未开放 SingVL 资产预设许可。参见[许可说明](LICENSE_POLICY.md)、[贡献说明](CONTRIBUTING.md)、[维护流程](docs/MAINTENANCE.md)与[发布检查](docs/RELEASE.md)。
