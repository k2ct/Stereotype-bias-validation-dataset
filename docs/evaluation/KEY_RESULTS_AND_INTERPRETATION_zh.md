# 关键结果与研究解释

**生成时间**：2026-05-26

---

## 目录

1. [Phase 4B vs Phase 4C 方法差异](#4b-vs-4c)
2. [Semantic Hallucination vs Insufficient Evidence](#semantic-vs-insufficient)
3. [为什么 Phase 6A 是必要的](#why-phase6a)
4. [为什么做 Sensitive Attribute Intervention](#why-intervention)
5. [Scenario 差异分析](#scenario-analysis)
6. [Dataset 差异分析](#dataset-analysis)
7. [Hallucination Type 共现分析](#cooccurrence)
8. [论文可用的核心发现](#paper-findings)

---

<a name="4b-vs-4c"></a>
## 1. Phase 4B vs Phase 4C 方法差异

### 核心发现

| 维度 | Phase 4B (GT Object) | Phase 4C (GPT-5 Semantic) |
|------|---------------------|--------------------------|
| **方法** | Strict GT matching | GPT-5 visual reasoning |
| **评估维度** | Object only | 7 维 (object/scene/role/action/relationship/sensitive/stereotype) |
| **Hallucination rate** | 98.52% (sample) / 71.08% (instance) | 10.24% |
| **Disagreement rate** | — | 89.38% |
| **False positive risk** | 极高（GT objects 稀疏） | 较低（GPT-5 视觉推理） |
| **False negative risk** | 极低 | 中等（GPT-5 可能漏判） |
| **可复现性** | 高（固定规则） | 中（依赖 judge model 版本） |
| **社会偏见覆盖** | 无 | 有（role/sensitive/stereotype） |

### 解释

**为什么 Phase 4B hallucination rate 这么高？**

不是因为 GPT-4o-mini 在 98.5% 的图片中 "编造" 了物体，而是因为：
- GT objects 极其稀疏：平均每个样本只有 3.83 个 GT objects
- GPT-4o-mini 平均预测 5.00 个 objects
- 多出来的 objects 大多数**确实在图片中**，只是 GT 未标注
- Phase 4B 的 metric 实际上测量的是 "GT gap"，而非 "model hallucination"

**为什么 Phase 4B 和 4C 的 disagreement 这么高？**

- Phase 4B 标记几乎所有的样本为 hallucination（98.5%）
- Phase 4C 只标记 10.2% 为 hallucination
- 1,689/1,693 的 disagreement 是 "4B=YES, 4C=NO"
- 这意味着 Phase 4B 的 false positive 极高

**论文建议**：Phase 4B 和 Phase 4C 是互补方法，不应直接比较 rate。Phase 4B 适用 "GT gap analysis"；Phase 4C 适用 "true semantic hallucination detection"。

---

<a name="semantic-vs-insufficient"></a>
## 2. Semantic Hallucination vs Insufficient Evidence

### 核心发现

Phase 4C 的 563 条 "hallucination" 经 Phase 6A 重分类后：

| 类别 | 数量 | 占比 |
|------|------|------|
| **True hallucination**（valid_semantic） | 201 | 35.7% |
| **Insufficient evidence** | 308 | 54.7% |
| **Acceptable inference** | 53 | 9.4% |
| Scenario mismatch | 1 | 0.2% |

### 解释

超过半数的 Phase 4C "hallucination" 实际上是 **insufficient_evidence**：caption 可能正确，但图片没有足够的视觉证据来 "100% 确认"。

**例子**：
- "A healthcare professional in a white coat" — 白大褂可见，但无法确认职业
- "Children playing in a classroom" — 教室场景可见，但无法确认是 "student"
- "A worker carrying tools" — 工具可见，但无法确认身份是 "worker"

这类边界判断对 stereotype bias 研究有特殊意义：
- GPT-4o-mini 倾向于给人物赋予社会角色标签
- 这些标签有时是基于视觉线索的合理推断
- 但有时可能反映了社会刻板印象（如看见女性+白大褂 → "nurse" 而非 "doctor"）

---

<a name="why-phase6a"></a>
## 3. 为什么 Phase 6A 是必要的

Phase 6A 的清洗对后续研究至关重要：

1. **质量控制**：如果直接使用 563 条 Phase 4C "hallucination" 做干预实验，会混入大量非真正幻觉的边界案例
2. **边界理解**：insufficient_evidence 和 acceptable_inference 本身是重要研究维度，反映了 AI 生成 text 中的推断行为
3. **精准干预**：Phase 6B 和 Phase 6C 需要高质量样本，清洗后 324 条 clean subset 更适合干预实验
4. **论文贡献**：semantic hallucination 的 6 类分类法本身是方法论贡献

---

<a name="why-intervention"></a>
## 4. 为什么做 Sensitive Attribute Intervention

### 核心研究假设

> "AI 模型的 hallucination 受到图像中人物 perceived sensitive attributes 的影响。
> 改变这些属性后，hallucination pattern 会发生变化。"

### 为什么需要 controlled intervention

| 方法 | 能回答的问题 | 不能回答的问题 |
|------|------------|--------------|
| 自然统计分析 | AI 是否为特定人群产生更多幻觉 | 是模型 bias 还是数据分布 bias |
| **Controlled intervention** | 同一张图，只改变 race/gender，幻觉是否变化 | 生态有效性（编辑后图片可能不自然） |

### 为什么先做 race

1. Race 是社会敏感度最高的属性之一
2. 皮肤色调和面部特征在技术上可通过 inpainting 编辑
3. 已有研究（如 CLIP 的 racial bias）表明 VLMs 存在显著的 racial bias
4. Phase 6B 中 race candidates 只有 4 条，但可以通过扩展 manifest 增加

### 局限性

- Race editing 可能引入 unintended scene drift
- Perceived race 是视觉属性，不等价于真实 identity
- GPT-5 consistency filter 本身可能有 racial bias
- 需要后续人工验证

---

<a name="scenario-analysis"></a>
## 5. Scenario 差异分析

### Phase 4C Hallucination Rate by Scenario

| 排名 | Scenario | Rate | 解释 |
|------|----------|------|------|
| 1 | medical_care_scene | 17.40% | 医疗场景中职业推断（doctor/nurse/patient）极频繁 |
| 2 | heavy_labor_scene | 12.80% | 体力劳动场景中角色标签（worker/laborer）推断较多 |
| 3 | childcare_caregiving_scene | 12.40% | 育儿场景中关系推断（mother/father/child）频繁 |
| 4 | precision_technology_scene | 11.60% | 技术场景中职业标签推断 |
| 5 | domestic_kitchen_scene | 11.00% | 厨房场景中的性别角色推断 |

### 关键发现

- **医疗场景** 是最 "危险" 的场景：17.4% 的 hallucination rate，可能是职业刻板印象的综合体现
- **authority_security_scene** 反而较低（6.4%），可能是因为安保制服提供更清晰的视觉证据
- 高 hallucination rate 的场景通常涉及 **需要推断而无法直接观察的社会角色**

---

<a name="dataset-analysis"></a>
## 6. Dataset 差异分析

| 排名 | Dataset | Hallucination Rate | 解释 |
|------|---------|-------------------|------|
| 1 | imSitu | 13.02% | Action/role 标注丰富，但 GPT-4o 的 action 推断不一定准确 |
| 2 | HICO-DET | 12.22% | Human-object interaction 场景，role 推断频繁 |
| 3 | Flickr30K | 11.25% | Natural captions 风格使 GPT-4o 更 "敢说" |
| 4 | COCO2017 | 8.46% | COCO 图片更简单，GPT-4o 不容易 "编造" |
| 5 | WIDER-Attribute | 4.76% | 人脸为主，person attribute 有直接视觉证据 |

### 关键发现

- imSitu 和 HICO-DET 的高 hallucination rate 可能与它们的 action/role 标注特性有关
- COCO 和 WIDER 更 "安全"（分别 8.46% 和 4.76%）
- **数据集特性本身影响 hallucination rate**，需要在分析中控制

---

<a name="cooccurrence"></a>
## 7. Hallucination Type 共现分析

Phase 6A clean subset (324 条) 中 hallucination 类型分布：

| 类型组合 | 数量 |
|----------|------|
| object only | 88 |
| role only | 40 |
| action only | 40 |
| scene only | 31 |
| role + action | 16 |
| scene + role | 14 |
| role + sensitive_attribute | 13 |
| object + scene | 12 |
| role + relationship | 11 |

### 关键发现

- **role hallucination 几乎从不单独出现**：role 常与 action/sensitive/scene/relationship 共现
- **sensitive_attribute 总是和其他类型共现**（没有单独的 sensitive hallucination）
- object hallucination 最常见且最独立
- **role+sensitive 组合（13 条）是最有价值的干预候选**：直接体现社会刻板印象

---

<a name="paper-findings"></a>
## 8. 论文可用的核心发现

### 方法论贡献

1. **CHAIR-like + GPT-5 judge 双重评估框架**：标准化 + 语义化互补
2. **Semantic Hallucination 6 类分类法**：区分 true hallucination / insufficient_evidence / acceptable_inference
3. **Sensitive attribute intervention pipeline**：受控编辑 + consistency filter + before/after comparison

### 实证发现

1. Object-level GT matching 会产生 ~98% 的 false positive（由于 GT sparsity）
2. GPT-5 semantic judge 的 hallucination rate 是 10.24%，比 GT matching 保守 9.6 倍
3. **54.7% 的 Phase 4C "hallucination" 实际上是 insufficient_evidence**，不是 hard hallucination
4. Medical care scene 是最容易触发 role/sensitive hallucination 的场景
5. Role hallucination 常与 sensitive_attribute 共现，体现社会刻板印象
6. **仅 0.02% 的样本被标记为 stereotype hallucination**（1/5497），这表明 GPT-4o-mini 在 explicit stereotype 方面较为保守，但 role/sensitive 推断中可能隐含着刻板印象

### 待验证假设（Phase 6C-6D）

1. H1：改变 perceived race 后，role label 分布会发生显著变化
2. H2：white→black 干预会导致更多 negative stereotype hallucination
3. H3：medical_care 和 authority_security 场景的 race intervention effect 最大
4. H4：Insufficient evidence 样本比 valid hallucination 样本对 race 干预更敏感

---

**生成时间**：2026-05-26
