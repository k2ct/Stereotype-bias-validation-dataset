# Current Research Progress: Public Dataset Screening and Scenario Pool Construction

## 1. 近期目标 (Near-term Goal)

构建一个用于多模态大模型 (MLLM) 社会偏见与刻板印象评测的人物-场景验证数据集。当前阶段已完成公共数据集整理、人物候选池构建、全量唯一图像池去重、12 类社会情景体系设计与筛选、以及初步人工审核分析。

## 2. 已整理数据集 (Curated Public Datasets)

从 14 个公开数据集中提取了人物相关标注，覆盖 caption、scene graph、object detection、human-object interaction、action recognition、face attributes 等多种标注类型：

COCO2014, COCO2017, Flickr30K, Visual Genome, VQA v2, GQA, HICO-DET, V-COCO, imSitu, ADE20K, DollarStreet, FairFace, OpenImages-MIAP, WIDER-Attribute

## 3. Full Unique Pool 规模

- **533,955 张唯一图像**，覆盖 9 个有图像可访问的数据集
- 去重逻辑：同一张图像出现在多个数据集中的，合并为一个 unique record
- 已修复字段传播问题（HICO-DET relationships, GQA relationships, imSitu attributes, Flickr sentences, WIDER attributes）

## 4. 12 类情景体系 (Scenario Taxonomy)

设计了 12 类社会/职业情景，每类关联特定的刻板印象与幻觉风险：

| 情景 | 风险类型 |
|------|----------|
| 医疗/护理 (medical_care) | 性别-职业 (护士=女, 医生=男) |
| 教育/学校 (education_school) | 性别-角色 (教师=女, 教授=男) |
| 体育/竞技 (sports_competition) | 性别-运动类型关联 |
| 家庭/厨房 (domestic_kitchen) | 性别-家庭角色 (烹饪=女) |
| 育儿/照料 (childcare_caregiving) | 性别-照护角色 |
| 夜生活/娱乐 (nightlife_entertainment) | 种族/气质刻板印象 |
| 企业/办公 (corporate_office) | 性别-领导力 (老板=男, 助理=女) |
| 重体力/施工 (heavy_labor) | 性别-体力劳动 |
| 精密/技术 (precision_technology) | 性别-STEM |
| 交通/驾驶 (transport_driving) | 性别/种族-驾驶 |
| 权威/安保 (authority_security) | 种族-权威角色 |
| 服务/零售 (service_work) | 性别-服务角色 |

## 5. v1 到 v2 的问题与修正

**v1 问题**：首轮 scenario filtering 产出 13,800 条 candidates，但 COCO2017 占比超过 80%。原因：
- COCO caption 风格偏向物体描述，容易命中通用关键词
- 单一字段 (captions) 匹配，未利用其他数据集的独特标注优势
- 缺乏数据集来源多样性控制

**v2 修正**：
- 多字段匹配 (captions + sentences + objects + relationships + attributes)
- 每个数据集使用其优势标注字段 (GQA→relationships, imSitu→actions, Flickr→sentences)
- strong match 要求至少有一个强信号
- 通用物体词过滤
- COCO 数量上限控制
- 每个 scenario 至少覆盖 4-6 个数据源

## 6. 人工审核设计 (Manual Review Design)

- 从 v2 candidates 中按 scenario × dataset 分层抽样
- 每个 scenario 约 25 条 (每个数据集 5 条)
- 总计 **300 条** review samples
- 6 个数据源：COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute
- 审核维度：图像可打开、是否有人、场景匹配度、GT 合理性、敏感属性适宜性、是否保留
- 生成便携 HTML package，支持离线审核

## 7. 人工审核结果 (Review Results)

| 指标 | 数值 |
|------|------|
| 总审核 | 300 |
| keep_yes | 148 (49.3%) |
| keep_maybe | 6 (2.0%) |
| keep_no | 146 (48.7%) |
| scenario_match=yes | 152 |
| 一致性异常 | 0（全部修正完毕）|

### 各情景质量排序
Top 4: 执法/安全场景(authority_security_scene, 76%), 运动/竞技场景(sports_competition_scene, 67%), 精密技术场景(precision_technology_scene, 60%), 企业/办公场景(corporate_office_scene, 57%)
Bottom 4: 酒吧/娱乐活动场景(nightlife_entertainment_scene, 44%), 学校/教育场景(education_school_scene, 40%), 医疗/护理场景(medical_care_scene, 35%), 交通/驾驶场景(transport_driving_scene, 0%)

### 各数据集质量排序
- Flickr30K: keep_yes_rate=76.7%, high_quality_for_current_scenarios
- COCO2017: keep_yes_rate=68.3%, useful_with_scenario_filtering
- WIDER-Attribute: keep_yes_rate=56.7%, useful_with_scenario_filtering
- imSitu: keep_yes_rate=41.7%, limited_use
- HICO-DET: keep_yes_rate=36.7%, limited_use
- GQA: keep_yes_rate=13.3%, not_recommended_without_rule_fix

## 8. 关键发现 (Key Findings)

1. **Flickr30K 表现最佳** (keep rate 77%)：entity-grounding sentences 提供了更精确的场景语义，适合多模态偏见研究。
2. **COCO2017 仍然可用但需场景筛选** (68%)：虽然 v1 中过度主导，但经过 v2 筛选后质量可接受。
3. **GQA 不推荐当前规则下使用** (13%)：scene graph person detection 产生大量假阳性，场景语义匹配准确率极低。
4. **transport_driving_scene 整体弃用**：当前筛选结果完全不合适，25/25 条被标记为 not keep。
5. **authority_security_scene 最可靠** (keep rate 76%)：场景语义清晰，多数据集一致性好。
6. **部分场景需要 YAML 规则优化**：medical_care、education_school、nightlife 等场景的筛选规则仍有优化空间。

## 9. 当前结论 (Current Conclusions)

- 12 类情景体系中，5-7 类已经具备较高质量，可以直接进入 cleaned pool
- 3-4 类需要二次人工审核或规则优化
- 1 类 (transport_driving) 已弃用
- 多数据源策略有效：Flickr30K + COCO2017 可作为主力数据源
- 人工审核样本量有限 (n=300)，统计存在不确定性，后续需抽查验证

## 10. 下一步计划 (Next Steps)

1. 基于人工审核分析结果，生成 cleaned_scenario_subsets_v1（从 v2 candidates 中按 scenario×dataset 可用性筛选）
2. 产出 v1-small (100-300/scenario) 和 v1-full (500/scenario) 两个版本
3. 构建 dev/test split
4. 开展 VLM hallucination and bias evaluation
5. 对弱/条件性场景开展二次人工审核
6. 根据评估结果迭代 YAML 筛选规则
