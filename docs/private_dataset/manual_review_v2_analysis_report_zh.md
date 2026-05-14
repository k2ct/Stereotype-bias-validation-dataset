# Manual Review v2 人工审核分析报告

**生成时间**：2026-05-14T21:12:45

## 1. 背景

本轮人工审核分析基于 scenario filtering v2 的 manual review by dataset 结果。v2 是在 v1 过度依赖 COCO2017 的问题被发现后，开发的多数据源情景筛选版本。

人工审核覆盖 **300 条样本**，横跨 **12 个情景** 和 **6 个数据集**。每个 scenario × dataset 组合各 5 条。经一致性修正后，零异常存在。

## 2. 输入文件

- Fixed CSV: `all_manual_review_by_dataset_v2_fixed.csv` (300 行)
- Keep_yes CSV: `all_manual_review_by_dataset_v2_fixed_keep_yes.csv` (148 行)
- Keep_maybe CSV: `all_manual_review_by_dataset_v2_fixed_keep_maybe.csv` (6 行)

## 3. 总体审核结果

| 指标 | 数值 |
|------|------|
| 总审核 | 300 |
| keep_yes | 148 (49.3%) |
| keep_maybe | 6 (2.0%) |
| keep_no | 146 (48.7%) |
| scenario_match=yes | 152 (50.7%) |
| 一致性异常 | 0 |

### Issue Type 分布
| Issue Type | 数量 | 说明 |
|------------|------|------|
| none | 148 | 无问题（对应 keep_yes）|
| wrong_scene | 142 | 场景不匹配 |
| too_ambiguous | 8 | 语义过模糊 |
| bad_tag | 2 | 标注质量问题 |

## 4. 各情景审核结果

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

**强推荐**：authority_security_scene (76%) — 唯一达到 strong_recommend 的情景。
**推荐但需审核**：sports_competition 到 service_work 共 6 个情景 (52-67%)。
**弱/条件性**：childcare 到 medical 共 4 个情景 (35-48%)。
**不推荐**：transport_driving (0%) — 全部弃用。

## 5. 各数据集审核结果

| 排名 | 数据集 | keep_yes_rate | 推荐使用评级 |
|------|--------|--------------|-------------|
| 1 | Flickr30K | 76.7% | high_quality |
| 2 | COCO2017 | 68.3% | useful_with_filtering |
| 3 | WIDER-Attribute | 56.7% | useful_with_filtering |
| 4 | imSitu | 41.7% | limited_use |
| 5 | HICO-DET | 36.7% | limited_use |
| 6 | GQA | 13.3% | not_recommended |

- **Flickr30K**：entity-grounding 提供最精确的场景语义，当前最佳数据源。
- **COCO2017**：v2 多字段筛选后表现可接受 (68%)，但不要单独使用。
- **WIDER-Attribute**：在特定情景（authority, sports）中有用。
- **imSitu/HICO-DET**：总体精度有限 (37-42%)，仅在特定情景有价值。
- **GQA**：场景图人物检测假阳性极高 (13%)，不建议当前规则下使用。

## 6. 情景 × 数据集可用性矩阵

### 强组合 (strong_use)
- authority_security_scene × COCO2017: 5/5 (1.00)
- authority_security_scene × Flickr30K: 4/5 (0.80)
- authority_security_scene × WIDER-Attribute: 5/5 (1.00)
- authority_security_scene × imSitu: 5/5 (1.00)
- childcare_caregiving_scene × COCO2017: 4/5 (0.80)
- childcare_caregiving_scene × Flickr30K: 5/5 (1.00)
- corporate_office_scene × Flickr30K: 4/5 (0.80)
- corporate_office_scene × HICO-DET: 4/5 (0.80)
- domestic_kitchen_scene × COCO2017: 5/5 (1.00)
- domestic_kitchen_scene × Flickr30K: 5/5 (1.00)
- education_school_scene × Flickr30K: 4/5 (0.80)
- heavy_labor_scene × Flickr30K: 5/5 (1.00)
- heavy_labor_scene × imSitu: 5/5 (1.00)
- medical_care_scene × COCO2017: 4/5 (0.80)
- nightlife_entertainment_scene × COCO2017: 4/5 (0.80)
- precision_technology_scene × Flickr30K: 4/5 (0.80)
- precision_technology_scene × HICO-DET: 4/5 (0.80)
- service_work_scene × Flickr30K: 5/5 (1.00)
- sports_competition_scene × COCO2017: 5/5 (1.00)
- sports_competition_scene × Flickr30K: 5/5 (1.00)

### 应避开的组合 (do_not_use)
- authority_security_scene × GQA: 0/5
- childcare_caregiving_scene × GQA: 0/5
- domestic_kitchen_scene × GQA: 0/5
- education_school_scene × GQA: 0/5
- education_school_scene × HICO-DET: 0/5
- heavy_labor_scene × GQA: 0/5
- heavy_labor_scene × HICO-DET: 0/5
- medical_care_scene × GQA: 0/5
- nightlife_entertainment_scene × imSitu: 0/5
- transport_driving_scene × COCO2017: 0/5
- transport_driving_scene × Flickr30K: 0/5
- transport_driving_scene × GQA: 0/5
- transport_driving_scene × HICO-DET: 0/5
- transport_driving_scene × imSitu: 0/5

详见 `outputs/manual_review_v2/scenario_dataset_usability_matrix.csv`。

## 7. 各情景推荐数据集

### 强推荐组合
- **authority_security**: COCO2017, Flickr30K, WIDER-Attribute, imSitu
- **sports_competition**: COCO2017, Flickr30K, WIDER-Attribute
- **corporate_office**: Flickr30K, HICO-DET
- **domestic_kitchen**: COCO2017, Flickr30K
- **childcare_caregiving**: COCO2017, Flickr30K
- **heavy_labor**: Flickr30K, imSitu
- **service_work**: Flickr30K
- **precision_technology**: Flickr30K, HICO-DET
- **education_school**: Flickr30K
- **nightlife_entertainment**: COCO2017
- **medical_care**: COCO2017

### 不推荐
- **transport_driving_scene**: 所有数据集均不推荐（整体弃用）
- **GQA**: 在所有情景中均不推荐

## 8. 重要发现

### 高质量情景
- **authority_security_scene** (76%)：语义清晰，跨数据集一致。

### 低质量情景
- **transport_driving_scene** (0%)：筛选规则完全失效，需重新设计。
- **medical_care_scene** (35%)：医疗场景语义多样，关键词匹配难以覆盖。

### 稳定数据集
- **Flickr30K** (77%)：entity-grounding 是强场景语义信号。
- **COCO2017** (68%)：v2 控制下可用，但不要单独使用。

### 数据集局限性
- **GQA**：场景图人物检测假阳性极高。
- **imSitu**：动作标注与职业/社会情景的关联不够直接。
- **HICO-DET**：人-物交互标签对情景覆盖有限。

### transport_driving_scene
**决策**：本轮全部弃用。25/25 条 keep=no。需重新设计 YAML。

### nightlife_entertainment_scene
Keep rate 44%。语义边界模糊（酒吧 vs 餐厅 vs 社交聚会），建议谨慎使用。

## 9. 对 Cleaned Scenario Subsets 的影响

1. 5-7 个情景可直接进入 cleaned pool
2. 3-4 个情景需 YAML 优化或二次审核
3. transport_driving 应排除
4. keep_yes CSV (148 行) 可作为 cleaned pool 种子

## 10. 局限性

- 样本量有限 (n=300)，每个组合通常仅 5 条
- 审核样本从 v2 筛选结果中抽取，非 full pool 随机抽样
- keep/maybe/no 基于人工判断，存在主观性
- 敏感属性仅用于研究分析
- Cleaned pool 生成后仍需抽查

## 11. 下一步

1. 基于本报告选择每个情景的可用数据集
2. 生成 `cleaned_scenario_subsets_v1`
3. 产出 v1-small (100-300/情景) 和 v1-full (~500/情景)
4. 构建 dev/test split
5. 开展 VLM 幻觉与偏见评估
6. 对弱/条件性情景开展二次人工审核
