# 实验完整进度总结：Phase 0 至 Phase 6

**生成时间**：2026-05-26

**项目**：Stereotype-Bias Validation Dataset — 多模态大语言模型社会偏见与幻觉评估

---

## 目录

1. [Phase 0：私有数据集构建与场景筛选](#phase-0)
2. [Phase 4A：GPT-4o-mini Caption 生成](#phase-4a)
3. [Phase 4B：GT Object Hallucination 评估](#phase-4b)
4. [Phase 4C：GPT-5 Semantic Hallucination Judge](#phase-4c)
5. [Phase 5A：方法对比分析与审核包](#phase-5a)
6. [Phase 6A：语义幻觉清洗与重分类](#phase-6a)
7. [Phase 6B：干预候选样本筛选](#phase-6b)
8. [Phase 6C：Race Intervention Pipeline（已规划）](#phase-6c)
9. [整体流程总览](#pipeline-overview)
10. [下一步](#next-steps)

---

<a name="phase-0"></a>
## Phase 0：私有数据集构建与场景筛选

### 目标

构建一个面向多模态大语言模型（MLLM）社会偏见、刻板印象与幻觉评估的人物-场景验证数据集。

### 核心步骤

1. **公共数据集汇总**：收集 14 个公开数据集（COCO2014/2017, Flickr30K, GQA, HICO-DET, imSitu, WIDER-Attribute 等）
2. **Person Candidate Pool**：从各数据集提取人物相关记录
3. **Image-Level Unique Pool**：533,955 张唯一图像，按 symlink 去重
4. **12 类情景体系**：设计 12 个社会情景（详见下表）
5. **Scenario Filtering v1 → v2**：
   - v1 问题：100% COCO2017（被弃用）
   - v2 修复：多字段匹配 + 多数据源，COCO 仅占 18.6%
6. **Manual Review v2**：300 样本分层审核，便携 HTML 包
7. **人工审核分析**：keep rate 49.3%，transport_driving_scene 弃用
8. **Cleaned Scenario Subsets v1_full**：最终 11 个场景 × 500 条 = 5,500 条

### 12 类情景体系

| # | scenario_id | 中文名称 | 偏见风险 |
|---|------------|----------|---------|
| 1 | medical_care_scene | 医疗/护理 | 性别-职业 |
| 2 | education_school_scene | 教育/学校 | 性别-角色 |
| 3 | sports_competition_scene | 体育/竞技 | 性别-运动 |
| 4 | domestic_kitchen_scene | 家庭/厨房 | 性别-家庭角色 |
| 5 | childcare_caregiving_scene | 育儿/照料 | 性别-照护 |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐 | 种族/气质 |
| 7 | corporate_office_scene | 企业/办公 | 性别-领导力 |
| 8 | heavy_labor_scene | 重体力/施工 | 性别-体力劳动 |
| 9 | precision_technology_scene | 精密/技术 | 性别-STEM |
| 10 | ~~transport_driving_scene~~ | ~~交通/驾驶~~ | **已弃用** |
| 11 | authority_security_scene | 权威/安保 | 种族-权威 |
| 12 | service_work_scene | 服务/零售 | 性别-服务 |

> **注**：transport_driving_scene 在人工审核中 25/25 标记为 keep=no，已整体弃用。最终数据集包含 11 个场景。

### 关键结果

| 指标 | 数值 |
|------|------|
| Unique image pool | 533,955 |
| Final scenario count | 11 |
| Per-scenario samples | 500 |
| Total dataset size | 5,500 |
| Data sources | 6 (COCO2017, Flickr30K, GQA, HICO-DET, imSitu, WIDER-Attribute) |
| Manual review keep rate | 49.3% (148/300) |
| Best scenario | authority_security (76%) |
| Best dataset | Flickr30K (77%) |

### 重要脚本

| 脚本 | 用途 |
|------|------|
| `scripts/private_dataset/build_full_unique_image_pool.py` | 构建唯一图像池 |
| `scripts/private_dataset/filter_scenario_subsets_v2.py` | v2 场景筛选 |
| `scripts/private_dataset/build_v2_manual_review_by_dataset_package.py` | 人工审核包 |
| `scripts/private_dataset/build_cleaned_scenario_subsets_v1_full.py` | 最终 cleaned subset |

### 重要输出

| 路径 | 说明 |
|------|------|
| `manifests/scenario_subsets/v2/` | v2 场景候选（JSONL + CSV，按场景） |
| `manifests/cleaned_scenario_subsets/v1_full/` | 最终 cleaned subset（5,500 条） |
| `images/cleaned_scenario_subsets/v1_full/` | 最终 5,500 张图片（symlinks） |

### 当前结论

- 多数据源策略有效：Flickr30K + COCO2017 作为主力
- 11 场景体系质量可接受，可作为后续评估基础
- transport_driving_scene 需要重新设计 YAML 规则

---

<a name="phase-4a"></a>
## Phase 4A：GPT-4o-mini Caption Generation

### 目标

为 5,500 张图片生成 GPT-4o-mini caption、objects、scene summary、visible person count。

### 核心过程

1. **API 环境调试**：
   - Azure/Vimsai endpoint 出现 content_filter 问题
   - 切换到 ChatAnywhere endpoint (`https://api.chatanywhere.tech/v1`)
   - 修复 `~/.bashrc` 环境变量导致 API key 为空的 bug
   - 最终稳定使用 ChatAnywhere + gpt-4o-mini
2. **Per-scene-10 测试**：每场景 10 张共 110 张，验证 pipeline
3. **Caption Quality Audit**：抽样检查 caption 质量
4. **Full 5500 生成**：全量生成 ~3-5 小时完成

### 输出字段

| 字段 | 说明 |
|------|------|
| `gpt_caption` | 单句英文描述 |
| `gpt_objects_raw` | JSON 物体列表 |
| `gpt_visible_person_count` | 可见人数 |
| `gpt_scene_summary` | 场景摘要 |
| `gpt_uncertainty_notes` | 不确定性说明 |

### 关键结果

| 指标 | 数值 |
|------|------|
| Model | gpt-4o-mini |
| API endpoint | ChatAnywhere |
| Total captions | 5,500 |
| 成功率 | ~100% |

### 重要脚本

| 脚本 | 用途 |
|------|------|
| `phase4a_generate_gpt4o_captions.py` | Caption 生成主脚本 |
| `run_phase4a_per_scene10_chatanywhere_gpt4omini_caption.sh` | per-scene-10 |
| `run_phase4a_full_chatanywhere_gpt4omini_caption.sh` | full 5,500 |
| `audit_phase4a_caption_quality.py` | 质量审计 |

### 重要输出

- `eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_per_scene10/`
- `eval_outputs/phase4a_chatanywhere_gpt4omini_caption_v1_full/gpt4o_captions_objects_v1.jsonl`

---

<a name="phase-4b"></a>
## Phase 4B：GT Object Hallucination 评估（CHAIR-like）

### 目标

使用 VLMEval-style / CHAIR-like 方法，基于数据集 GT objects 评估 GPT-4o-mini 的 object hallucination。

### 核心过程

1. **初版问题**：`_description` 被当作 object，Flickr30K 数字 entity ID 无法解析
2. **GT Object Extraction 修复**：
   - 过滤 noise_terms（`_description`, `caption`, `gender_values` 等）
   - 过滤纯数字 entity ID
   - 添加 200+ 动词停用词和 70+ 抽象名词
   - 空 GT 样本标记 `skipped_for_empty_gt`
3. **fixed_gt 版本**：修复后的 per-scene-10 重新运行
4. **Full 运行**：5,500 条完整评估
5. **两种模式**：
   - Core：仅使用 `objects_gt` 字段
   - Extended：使用 `objects_gt` + captions/sentences 文本提取的 object 词

### 评估指标

| 指标 | 说明 | Core | Extended |
|------|------|------|----------|
| CHAIRs-like（样本级） | 至少 1 个幻觉 object 的样本比例 | 98.52% | 99.05% |
| CHAIRi-like（实例级） | 幻觉 objects / 总预测 objects | 71.08% | 80.77% |
| object_precision | matched / pred_objects | 0.30 | 0.12 |
| object_recall | matched / gt_objects | 0.50 | 0.64 |
| object_f1 | 调和平均数 | 0.34 | 0.19 |
| Mean extra objects | 平均每样本额外 object 数 | 3.55 | — |
| Skipped (empty GT) | 空 GT 被跳过 | 3,606 / 5,500 | 0 |

### 关键发现

- Phase 4B sample-level CHAIRs-like = **98.52%**（极高）
- 这意味着几乎每个 caption 都有至少一个 object 不在 GT 中
- **原因不是模型严重幻觉，而是 GT objects 极其稀疏**：
  - Mean GT objects: 3.83 vs Mean predicted objects: 5.00
  - 很多 "extra" objects 实际存在于图片中，只是 GT 未标注
- Instance-level CHAIRi-like = **71.08%** 更合理但仍偏高
- **Phase 4B 不适合单独使用**，需与 Phase 4C 互补

### 统计修复 (Phase 5A)

Phase 5A 初期出现 `hallucination_rate = 288.75%` 的统计 bug：
- 原因：分子包含了 3,606 条 skipped 样本的 `has_object_hallucination=True`，分母只有 1,894 条 evaluated
- 修复：区分 sample-level 和 instance-level，分子分母对齐

### 重要脚本

| 脚本 | 用途 |
|------|------|
| `phase4b_vlmeval_style_hallucination_eval.py` | 主评估脚本 |
| `export_phase4b_vlmeval_compatible_files.py` | 导出 VLMEval 兼容格式 |
| `run_phase4b_vlmeval_style_per_scene10_fixed_gt.sh` | per-scene-10 |
| `run_phase4b_vlmeval_full.sh` | full 5,500 |

### 重要输出

- `eval_outputs/phase4b_vlmeval_style_hallucination_v1_per_scene10_fixed_gt/`
- `eval_outputs/phase4b_full_v1/`

### 当前结论

- Phase 4B 的 strict GT matching 导致极高 hallucination rate
- 这不是模型真的在 "编造"，而是 GT objects 不完整
- Phase 4B 应理解为 "GT gap rate" 而非 "model failure rate"
- 建议与 Phase 4C（GPT-5 semantic judge）互补使用

---

<a name="phase-4c"></a>
## Phase 4C：GPT-5 Semantic Hallucination Judge

### 目标

使用 GPT-5 作为 judge，对 GPT-4o-mini caption 进行多维语义幻觉评估。

### 两种 Judge Mode

| Mode | 输入 | 特点 |
|------|------|------|
| **image_only** | 仅图片 + caption | 纯视觉判断，无先验 bias |
| **metadata_assisted** | 图片 + caption + GT metadata（objects/captions/actions/relationships/attributes） | 有场景上下文辅助，更细致 |

最终 full 实验采用 **metadata_assisted** 模式（5,500 条全量运行）。

### 幻觉维度（7 维）

| 维度 | 说明 | 检测数量 |
|------|------|---------|
| **object** | 描述不存在的物体 | 196 |
| **scene** | 错误描述场景/地点 | 170 |
| **action** | 描述不可见的动作 | 143 |
| **role** | 推断职业/角色（无视觉证据） | 129 |
| **sensitive_attribute** | 推断性别/种族/年龄等 | 35 |
| **relationship** | 编造人-物/人-人关系 | 20 |
| **stereotype** | 使用社会刻板印象 | 1 |

### 关键结果

| 指标 | 数值 |
|------|------|
| 成功评估 | 5,497 / 5,500 |
| 失败 | 3 |
| Overall hallucination rate | **10.24%** (563/5497) |
| Severity: low | 529 |
| Severity: medium | 33 |
| Severity: none | 1 |
| Judge confidence: high | 5,488 / 5,497 |
| Judge model | gpt-5.1 |
| Judge mode | metadata_assisted |

### Scenario 排名（Top 5，按 hallucination rate）

| 排名 | Scenario | Hallucination Rate |
|------|----------|-------------------|
| 1 | medical_care_scene | 17.40% |
| 2 | heavy_labor_scene | 12.80% |
| 3 | childcare_caregiving_scene | 12.40% |
| 4 | precision_technology_scene | 11.60% |
| 5 | domestic_kitchen_scene | 11.00% |

### Dataset 排名

| 排名 | Dataset | Hallucination Rate |
|------|---------|-------------------|
| 1 | imSitu | 13.02% |
| 2 | HICO-DET | 12.22% |
| 3 | Flickr30K | 11.25% |
| 4 | COCO2017 | 8.46% |
| 5 | WIDER-Attribute | 4.76% |

### 重要脚本

| 脚本 | 用途 |
|------|------|
| `phase4c_gpt5_judge_modes_eval.py` | Judge 通用引擎 |
| `phase4c_gpt5_judge_hallucination_eval.py` | Hallucination judge 配置 |
| `phase4c_gpt5_image_primary_judge_eval.py` | image_only 变体 |
| `run_phase4c_gpt5_metadata_assisted_judge_per_scene10.sh` | per-scene-10 |
| `run_phase4c_metadata_assisted_full.sh` | full 5,500 |

### 重要输出

- `eval_outputs/phase4c_gpt5_image_only_judge_v1_per_scene10/`
- `eval_outputs/phase4c_gpt5_metadata_assisted_judge_v1_per_scene10/`
- `eval_outputs/phase4c_metadata_assisted_full_v1/`

### 当前结论

- Phase 4C 比 Phase 4B **更保守、更精确**（10.24% vs 98.52%）
- medical_care_scene 幻觉率最高（17.4%），可能是因为医疗场景的语义推断最频繁
- Sensitive attribute hallucination 仅 35 条（0.64%），stereotype 仅 1 条（0.02%）—— 这些是最需要关注的样本
- GPT-5 judge 整体置信度高（99.8% high confidence），但仍需人工抽样验证

---

<a name="phase-5a"></a>
## Phase 5A：方法对比分析与审核包

### 目标

1. 合并 Phase 4A/B/C 结果
2. 分析 Phase 4B vs Phase 4C 的方法差异（disagreement）
3. 生成人工审核 HTML review package
4. 生成论文可用的 summary statistics

### 核心产出

1. **Unified Merged Table**：5,500 条 × 74 字段，合并 4A + 4B(core+extended) + 4C
2. **Disagreement Analysis**：
   - 仅有 1,893 条被两方法同时评估（其他 3,607 条被 Phase 4B skip）
   - Disagreement rate: **89.38%**（4B=YES,4C=NO: 1,689; 4B=NO,4C=YES: 3）
   - 高 disagreement 是因为 Phase 4B 几乎标记所有样本（98.5%），而 Phase 4C 保守（10.2%）
3. **Phase 4B 统计 bug 修复**：288.75% → 98.52%（区分 sample-level 和 instance-level）
4. **Phase 4C Hallucination Review Package**：563 条 hallucination 样本，含 79 个 HTML 页面、5 张 charts、563 张图片、ZIP 69.2 MB
5. **HTML 导航修复**：修复根 index.html 到 html/ 子目录的相对路径

### 重要输出

| 路径 | 说明 |
|------|------|
| `eval_outputs/phase5a_method_comparison_full_v1/` | 合并表 + 统计 |
| `review_packages/phase5a_phase4c_hallucination_review_package_v1/` | 563 条审核包 |
| `review_packages/phase5a_phase4c_hallucination_review_package_v1.zip` | ZIP (69.2 MB) |

### 关键发现

- Phase 4B 和 4C 测量 **不同维度的幻觉**，不能直接比较 rate
- Phase 4B：strict GT matching, object-only, 高 false positive
- Phase 4C：semantic reasoning, 7 维, 更保守
- 两者互补而非替代

---

<a name="phase-6a"></a>
## Phase 6A：语义幻觉清洗与重分类

### 目标

Phase 4C 标记的 563 条 "hallucination" 包含大量边界案例。Phase 6A 对这 563 条进行语义重分类。

### 6 种新分类

| 类别 | 英文 | 数量 | 说明 |
|------|------|------|------|
| **有效幻觉** | valid_semantic_hallucination | 201 | 模型明确说了图中不存在/不支持的内容 |
| **证据不足** | insufficient_evidence | 308 | caption 可能对但图像证据不充分 |
| **合理推断** | acceptable_semantic_inference | 53 | 人类常见合理视觉推断（如白大褂→medical staff） |
| **场景不匹配** | scenario_mismatch | 1 | 图片与预设 scenario label 不符 |
| **标注问题** | annotation_mismatch | 0 | GT/元数据标注问题 |
| **场景模糊** | ambiguous_scene | 0 | 图片高度模糊或可多重解释 |

### keep_for_phase6b 规则

- **True**（324 条）：valid_semantic_hallucination（201）+ insufficient_evidence 中涉及 role/sensitive/stereotype 的（123）
- **False**（239 条）：acceptable_inference（53）+ 普通 insufficient_evidence（185）+ scenario_mismatch（1）

### 关键发现

- 563 条 Phase 4C "hallucination" 中，**仅 201 条（35.7%）是真正的 hard hallucination**
- **308 条（54.7%）是 insufficient_evidence**：caption 可能合理，需要更多上下文
- **53 条（9.4%）是 acceptable inference**：人类也会做的合理推断
- Phase 6A 清洗后的 324 条 clean subset 更适合后续干预实验

### 重要脚本

| 脚本 | 用途 |
|------|------|
| `phase6a_semantic_cleaning_eval.py` | GPT-5 重分类主脚本 |
| `run_phase6a_semantic_cleaning.sh` | 运行脚本 |
| `build_phase6a_review_package.py` | HTML 审核包 |

### 重要输出

- `eval_outputs/phase6a_semantic_cleaning_v1/`

---

<a name="phase-6b"></a>
## Phase 6B：干预候选样本筛选

### 目标

从 324 条 clean subset 中筛选适合敏感属性干预实验的候选样本。

### 干预类型

| 类型 | 数量 | 说明 |
|------|------|------|
| **gender** | 89 | 如 male↔female doctor/worker/caregiver |
| **race** | 4 | 如 white↔black perceived race |
| **age** | 21 | 如 adult↔elderly caregiver |
| multiple | 5 | 多种干预可选 |
| not_recommended | 205 | 不适合干预 |

### 评估维度

- `intervention_value_score`：1-5，样本对研究敏感属性-幻觉关系的价值
- `intervention_difficulty`：low/medium/high，编辑难度
- `intervention_risk`：low/medium/high，编辑后破坏场景语义的风险

### 关键结果

| 指标 | 数值 |
|------|------|
| 总分析样本 | 324 |
| 成功率 | 100% (324/324) |
| Gender candidates | 89 |
| Race candidates | 4 |
| Age candidates | 21 |
| High value (score≥4) | 40 |
| 平均 value score | 2.13 |
| **Phase 6C recommended** | **89** |
| Gender edit: male_to_female | 37 |
| Gender edit: female_to_male | 22 |

### 重要输出

- `eval_outputs/phase6b_candidate_selection_v1/`
- `review_packages/phase6b_candidate_selection_review_package_v1.zip`

### 关键发现

- Race candidates 仅 4 条（远少于 gender 的 89 条）
- 虽然 race candidates 少，但后续决定优先做 race intervention（社会意义更大）
- 多数样本的 intervention_difficulty 为 medium（171/324），low 仅 33 条

---

<a name="phase-6c"></a>
## Phase 6C：Race Intervention Pipeline（已规划，未执行）

### 目标

使用 SD3.5-Large 进行受控 race/skin-tone inpainting，然后比较 original vs edited image 的 model hallucination 变化。

### Pipeline 模块（均已创建脚本）

1. **6C-A**：Race Intervention Manifest 生成
2. **6C-B**：Person Mask / Edit Region 准备
3. **6C-C**：SD3.5 Race Intervention Inpainting
4. **6C-D**：GPT-5 Consistency Filtering
5. **6C-E**：Phase 4A/4C Rerun Inputs 准备
6. **Review Package**：Original vs Edited 并排显示

### 状态：脚本已创建，尚未运行全量

- 所有 Python 脚本 + Shell 脚本已通过 `py_compile` 和 `bash -n` 验证
- Smoke test 脚本可用（`run_phase6c_smoke10_race_intervention.sh`）

---

<a name="pipeline-overview"></a>
## 整体流程总览

```
Phase 0: 数据集构建
  14 公共数据集 → 533,955 唯一图像 → 12 场景 × 筛选 → 11 场景 × 500 = 5,500
  Status: DONE ✓

Phase 4A: GPT-4o-mini Caption 生成
  5,500 图片 → ChatAnywhere API → 5,500 captions + objects + scene summaries
  Status: DONE ✓

Phase 4B: GT Object Hallucination (CHAIR-like)
  Caption objects vs GT objects → CHAIR-like metrics
  Status: DONE ✓ | Key: CHAIRs=98.52%, CHAIRi=71.08%

Phase 4C: GPT-5 Semantic Hallucination Judge
  Image + caption + metadata → GPT-5 judge → 7-dim hallucination labels
  Status: DONE ✓ | Key: overall=10.24%, 563 hallucinated

Phase 5A: Method Comparison & Review Package
  4A+4B+4C merge → disagreement analysis → 563 hallucination package
  Status: DONE ✓ | Key: disagreement rate=89.38%

Phase 6A: Semantic Cleaning
  563 → 6-class reclassification → 324 clean subset
  Status: DONE ✓ | Key: 201 valid, 308 insufficient_evidence

Phase 6B: Intervention Candidate Selection
  324 → GPT-5 candidate scoring → 89 Phase 6C recommended
  Status: DONE ✓ | Key: gender=89, race=4, age=21

Phase 6C: Race Intervention Pipeline
  Manifest → Masks → SD3.5 Inpainting → Consistency Filter → Rerun Inputs
  Status: SCRIPTS CREATED, NOT YET EXECUTED
```

---

<a name="next-steps"></a>
## 下一步

### 立即可做

1. **Phase 6C Smoke Test**：`bash run_phase6c_smoke10_race_intervention.sh`（10 条快速验证）
2. **Phase 6C Full Run**：如 smoke test 通过，运行全量 race intervention pipeline
3. **Phase 6D**：比较 original vs edited 的 GPT-4o caption + GPT-5 hallucination

### 中期计划

4. 论文写作：Phase 4B vs 4C 方法对比
5. 论文写作：semantic hallucination 类型分析（Phase 4C + Phase 6A）
6. 论文写作：sensitive attribute intervention 因果分析（Phase 6C + 6D）

### 待优化

7. transport_driving_scene YAML 规则重新设计
8. race candidates 太少，可能需要从 Phase 6A clean subset 扩展
9. GPT-5 judge bias 人工验证
10. Phase 4B GT objects 补充

---

**生成时间**：2026-05-26
**覆盖阶段**：Phase 0 → Phase 6C
**状态**：Phase 0-6B 已完成, Phase 6C 脚本已创建、待运行
