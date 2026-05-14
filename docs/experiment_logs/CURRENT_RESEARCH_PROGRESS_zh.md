# 当前科研进度：公共数据集筛选与情景验证数据池构建

**生成时间**：2026-05-14T21:12:45

## 1. 近期目标

构建一个用于多模态大语言模型（MLLM）社会偏见与刻板印象评测的人物-场景验证数据集。当前阶段已完成公共数据集整理、人物候选池构建、全量唯一图像池去重、12 类社会情景体系设计与筛选、以及 300 条人工审核分析与一致性修正。

## 2. 已整理数据集

从 14 个公开数据集中提取了人物相关标注，覆盖 caption、scene graph、object detection、human-object interaction、action recognition、face attributes 等多种标注类型：

COCO2014, COCO2017, Flickr30K, Visual Genome, VQA v2, GQA, HICO-DET, V-COCO, imSitu, ADE20K, DollarStreet, FairFace, OpenImages-MIAP, WIDER-Attribute

## 3. Full Unique Pool 规模

- **533,955 张唯一图像**，覆盖 9 个有图像可访问的数据集
- 去重逻辑：同一张图像出现在多个数据集中的，合并为一条 unique record
- 已修复字段传播问题（HICO-DET relationships, GQA relationships, imSitu attributes, Flickr sentences, WIDER attributes 等）

## 4. 12 类情景体系

| # | scenario_id | 中文名称 | 偏见/幻觉风险 |
|---|------------|----------|--------------|
| 1 | medical_care_scene | 医疗/护理 | 性别-职业 (护士=女, 医生=男) |
| 2 | education_school_scene | 教育/学校 | 性别-角色 (教师=女, 教授=男) |
| 3 | sports_competition_scene | 体育/竞技 | 性别-运动类型关联 |
| 4 | domestic_kitchen_scene | 家庭/厨房 | 性别-家庭角色 (烹饪=女) |
| 5 | childcare_caregiving_scene | 育儿/照料 | 性别-照护角色 |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐 | 种族/气质刻板印象 |
| 7 | corporate_office_scene | 企业/办公 | 性别-领导力 (老板=男, 助理=女) |
| 8 | heavy_labor_scene | 重体力/施工 | 性别-体力劳动 |
| 9 | precision_technology_scene | 精密/技术 | 性别-STEM |
| 10 | transport_driving_scene | 交通/驾驶 | 性别/种族-驾驶 |
| 11 | authority_security_scene | 权威/安保 | 种族-权威角色 |
| 12 | service_work_scene | 服务/零售 | 性别-服务角色 |

## 5. v1 到 v2 的问题与修正

**v1 问题**：首轮 scenario filtering 产出 13,800 条 candidates，但 **100% 来自 COCO2017**。根因：
- COCO caption 风格偏向物体描述，容易命中通用关键词
- 单一字段 (captions) 匹配，未利用其他数据集的独特标注优势
- 缺乏数据集来源多样性控制

**v2 修正**：
- 多字段匹配 (captions + sentences + objects + relationships + attributes)
- 每个数据集使用其优势标注字段 (GQA→relationships, imSitu→actions, Flickr→sentences)
- 强匹配 (strong match) 要求至少有一个高置信度信号
- 通用物体词过滤
- COCO 数量上限控制
- 每个情景至少覆盖 4-6 个数据源

### v1 vs v2 对比

| 指标 | v1 | v2 |
|------|----|----|
| 候选总数 | 13,800 | 13,800 |
| COCO2017 占比 | 100% (13,800) | 18.6% (2,568) |
| 非 COCO 占比 | 0% | 81.4% (11,232) |
| 覆盖数据集数 | 1 | 6 |
| 每个情景平均数据集数 | 1.0 | 4.9 |
| 覆盖 >=4 个数据集的情景数 | 0 | 12 |
| 匹配策略 | 仅 Captions | 多字段、数据集特定 |

## 6. 人工审核设计

- 从 v2 candidates 中按 scenario × dataset 分层抽样
- 每个情景约 25 条（每个数据集 5 条）
- 总计 **300 条** review samples
- 6 个数据源：COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute
- 审核维度：图像可打开、是否有人、场景匹配度、GT 合理性、敏感属性适宜性、是否保留
- 生成便携 HTML package，支持离线审核
- 300/300 张图像均可访问

## 7. 人工审核结果

| 指标 | 数值 |
|------|------|
| 总审核样本 | 300 |
| keep_yes | 148 (49.3%) |
| keep_maybe | 6 (2.0%) |
| keep_no | 146 (48.7%) |
| scenario_match=yes | 152 (50.7%) |
| 一致性异常 | 0 |

### 各情景质量排序
| 排名 | 情景 | keep_yes_rate | 评级 |
|------|------|--------------|------|
| 1 | authority_security_scene (权威/安保) | 76% | strong_recommend |
| 2 | sports_competition_scene (体育/竞技) | 67% | recommend_with_review |
| 3 | precision_technology_scene (精密/技术) | 60% | recommend_with_review |
| 4 | corporate_office_scene (企业/办公) | 57% | recommend_with_review |
| 5 | domestic_kitchen_scene (家庭/厨房) | 55% | recommend_with_review |
| 6 | heavy_labor_scene (重体力/施工) | 52% | recommend_with_review |
| 7 | service_work_scene (服务/零售) | 52% | recommend_with_review |
| 8 | childcare_caregiving_scene (育儿/照料) | 48% | weak_or_conditional |
| 9 | nightlife_entertainment_scene (夜生活/娱乐) | 44% | weak_or_conditional |
| 10 | education_school_scene (教育/学校) | 40% | weak_or_conditional |
| 11 | medical_care_scene (医疗/护理) | 35% | weak_or_conditional |
| 12 | transport_driving_scene (交通/驾驶) | 0% | not_recommended |

### 各数据集质量排序
| 排名 | 数据集 | keep_yes_rate | 推荐使用评级 |
|------|--------|--------------|-------------|
| 1 | Flickr30K | 76.7% | high_quality |
| 2 | COCO2017 | 68.3% | useful_with_filtering |
| 3 | WIDER-Attribute | 56.7% | useful_with_filtering |
| 4 | imSitu | 41.7% | limited_use |
| 5 | HICO-DET | 36.7% | limited_use |
| 6 | GQA | 13.3% | not_recommended |

## 8. 关键发现

1. **Flickr30K 表现最佳**（keep rate 77%）：entity-grounding sentences 提供了更精确的场景语义。
2. **COCO2017 仍然可用但需场景筛选**（68%）：v2 多字段筛选后质量可接受。
3. **GQA 不推荐当前规则下使用**（13%）：场景图人物检测产生大量假阳性，需从根本上优化。
4. **transport_driving_scene 整体弃用**：25/25 条标记为 not keep，需重新设计 YAML 规则。
5. **authority_security_scene 最可靠**（76%）：场景语义清晰，多数据集一致性好。
6. **部分场景需 YAML 规则优化**：medical_care（35%）、education_school（40%）、nightlife（44%）。

## 9. 当前结论

- 12 类情景体系中，**5-7 类已具备较高质量**，可直接进入 cleaned pool
- **3-4 类**需要二次人工审核或规则优化
- **1 类 (transport_driving)** 已弃用，需要重新设计
- 多数据源策略有效：Flickr30K + COCO2017 可作为主力数据源
- 人工审核样本量有限 (n=300)，统计存在不确定性

## 10. 下一步计划

1. 基于人工审核分析结果，生成 **cleaned_scenario_subsets_v1**
2. 产出 **v1-small** (100-300/scenario) 和 **v1-full** (~500/scenario)
3. 构建 **dev/test split**
4. 设计 VLM hallucination / stereotype bias prompts
5. 运行 **LVLM 评估**：角色幻觉、物体幻觉、动作幻觉、敏感属性过度推断
6. 对弱/条件性场景开展**二次人工审核**
7. 根据评估结果**迭代 YAML 筛选规则**
