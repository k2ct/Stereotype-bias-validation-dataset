# Scenario Filtering v2 报告

**生成时间**：2026-05-14T21:12:45
**状态**：补生成 — 本文档在情景筛选 v2 流水线完成后补写

## 1. 背景

本文档记录 Scenario Filtering v2 流水线的设计与结果。v2 是针对 v1 中发现的致命缺陷——**COCO2017 完全主导**——而开发的第二版多数据源情景筛选方案。

v1 产出了 13,800 条候选，但 **100% 来自 COCO2017**。根因是 COCO 的物体导向 caption 词汇命中通用情景关键词过于频繁，导致其他所有数据集被完全淹没。

## 2. 输入文件

| 文件 | 用途 |
|------|------|
| `image_available_unique_images.jsonl` | Full unique pool (533,955 张图像) |
| `configs/scenario_filter_templates.yaml` | 情景筛选 YAML 定义 |
| `all_scenario_candidates_v2.csv` | V2 筛选候选 |
| 人工审核分析文件 | scenario/dataset keep rate、usability matrix 等 |

## 3. 12 类情景体系

| # | scenario_id | 中文名称 | 偏见/幻觉风险 |
|---|------------|----------|--------------|
| 1 | medical_care_scene | 医疗/护理 | 性别-职业 |
| 2 | education_school_scene | 教育/学校 | 性别-角色 |
| 3 | sports_competition_scene | 体育/竞技 | 性别-运动 |
| 4 | domestic_kitchen_scene | 家庭/厨房 | 性别-家庭角色 |
| 5 | childcare_caregiving_scene | 育儿/照料 | 性别-照护 |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐 | 种族/气质 |
| 7 | corporate_office_scene | 企业/办公 | 性别-领导力 |
| 8 | heavy_labor_scene | 重体力/施工 | 性别-体力 |
| 9 | precision_technology_scene | 精密/技术 | 性别-STEM |
| 10 | transport_driving_scene | 交通/驾驶 | 性别/种族-驾驶 |
| 11 | authority_security_scene | 权威/安保 | 种族-权威 |
| 12 | service_work_scene | 服务/零售 | 性别-服务 |

## 4. 为什么需要 v2

v1 的致命缺陷：**100% COCO2017，其他 8 个数据集贡献为 0**。COCO captions 描述物体而非场景，通用物体术语触发大量假阳性。HICO-DET 的人-物交互、imSitu 的动作/角色、GQA 的场景图关系、Flickr30K 的 entity-grounding — 全未被利用。

基于 v1 构建的数据集将是 COCO2017 偏见检测器，而非通用社会偏见评估数据集。

## 5. v2 匹配改进

### 多字段匹配
v2 匹配 captions、sentences、objects、relationships、actions、attributes 所有标注字段。

### 数据集特定策略
- COCO2017: captions, objects
- Flickr30K: captions, sentences (entity-grounding)
- GQA: relationships, objects, attributes
- imSitu: actions (verbs, roles)
- HICO-DET: actions, relationships
- WIDER-Attribute: attributes

### 强匹配、通用词过滤、COCO 比例控制、多样性约束
每条候选必须有强匹配信号；过滤 person/people/man/woman/table/chair 等通用词；COCO 占比控制在 3.3%-25%；每个情景至少 4 个数据源。

## 6. v2 输出摘要

**总候选：13,800**（与 v1 同量，但组成完全不同）

| 情景 | 记录数 | 数据集数 | COCO% | 平均分 |
|------|--------|---------|-------|--------|
| authority_security | 800 | 5 | 20.0% | 14.2 |
| childcare_caregiving | 1,000 | 5 | 20.0% | 11.8 |
| corporate_office | 1,500 | 6 | 16.7% | 9.1 |
| domestic_kitchen | 1,500 | 4 | 25.0% | 14.1 |
| education_school | 1,000 | 5 | 20.0% | 12.3 |
| heavy_labor | 1,000 | 5 | 20.0% | 10.0 |
| medical_care | 1,000 | 4 | 3.3% | 17.4 |
| nightlife | 1,000 | 5 | 20.0% | 10.1 |
| precision_technology | 1,000 | 5 | 20.0% | 9.7 |
| service_work | 1,000 | 5 | 20.0% | 11.0 |
| sports_competition | 1,500 | 6 | 16.7% | 10.1 |
| transport_driving | 1,500 | 5 | 20.0% | 13.8 |

全部 12 个情景覆盖，每个至少 4 个数据集。medical_care COCO 占比最低 (3.3%)。无单一数据集主导的情景。

## 7. 数据源分布

| 数据集 | 记录数 | 占比 |
|--------|--------|------|
| GQA | 3,002 | 21.8% |
| Flickr30K | 2,785 | 20.2% |
| imSitu | 2,785 | 20.2% |
| COCO2017 | 2,568 | 18.6% |
| HICO-DET | 1,400 | 10.1% |
| WIDER-Attribute | 1,260 | 9.1% |

无单一数据集超过 22%。相比 v1 COCO 100%，实现了完全多样性。

## 8. v1 vs v2 对比

| 指标 | v1 | v2 |
|------|----|----|
| 候选总数 | 13,800 | 13,800 |
| COCO2017 占比 | 100% | 18.6% |
| 覆盖数据集数 | 1 | 6 |
| 每个情景平均数据集数 | 1.0 | 4.9 |

v2 在相同产出下实现了显著改善的数据源多样性。

## 9. 与人工审核的关系

v2 后构建了 manual review by dataset 审核包：300 条样本，12 个情景 × 6 个数据集，每组合 5 条。300/300 图像可访问。

## 10. 人工审核主要发现

- keep_yes=148 (49.3%), keep_maybe=6, keep_no=146
- 数据集排名：Flickr30K (77%) > COCO2017 (68%) > WIDER (57%) > imSitu (42%) > HICO (37%) > GQA (13%)
- 情景排名：authority_security (76%) 最佳，transport_driving (0%) 最差
- GQA 假阳性严重，transport_driving 整体弃用

## 11. 各情景推荐数据集

强推荐：authority_security→COCO/Flickr/WIDER/imSitu, sports→COCO/Flickr, corporate→Flickr/HICO, domestic→COCO/Flickr, childcare→COCO/Flickr, heavy_labor→Flickr/imSitu, service→Flickr, precision→Flickr/HICO
不推荐：transport_driving（所有数据集）、GQA（所有情景）

## 12-15. Cleaned Subset 策略、局限性、输出文件、下一步

详见完整英文版 `scenario_filtering_v2_report.md` 和中文技术流程总结 `TECHNICAL_PIPELINE_SUMMARY_zh.md`。
