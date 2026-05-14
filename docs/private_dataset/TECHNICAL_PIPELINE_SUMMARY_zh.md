# 技术流程总结：Stereotype-Bias Validation Dataset

**生成时间**：2026-05-14T21:12:45

## 1. 项目目标

本项目构建一个面向多模态大语言模型（MLLM）社会偏见、刻板印象与幻觉评估的人物-场景验证数据集。

数据集设计用于测试 MLLM 是否在以下维度表现出刻板印象关联：
- **社会角色**（医生、护士、工程师、看护者）
- **场景类型**（医院、办公室、厨房、学校）
- **人口统计学属性**（来自场景图的性别、年龄、种族属性）
- **动作与物体**（来自 relationships、captions、bounding boxes）

## 2. 目录结构

### GitHub 仓库
`/root/Stereotype-bias-validation-dataset/`
- `configs/` — YAML 情景筛选模板
- `scripts/private_dataset/` — 数据集构建与筛选脚本
- `docs/private_dataset/` — 技术文档与报告
- `docs/experiment_logs/` — 科研进度日志
- `docs/environment/` — 环境快照
- `outputs/manual_review_v2/` — 轻量级人工审核分析结果

### 公共数据集（不在 GitHub 中）
`/root/autodl-tmp/DataSets/PublicDataSets/`
- 原始公共数据集：COCO, Flickr30K, GQA, HICO-DET, imSitu 等
- **请勿上传到 GitHub** — 需从官方来源单独下载

### 私有数据集构建工作区（不在 GitHub 中）
`/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/`
- Full unique pool、candidate pools、manual review packages、images、backups
- 包含不适合 GitHub 的大文件

## 3. 公共数据集收集

| 数据集 | 标注类型 | 用途 |
|--------|----------|------|
| COCO2014 | Captions, objects, instances | Caption 分析、物体共现 |
| COCO2017 | Captions, objects, keypoints | Caption 分析、人物检测 |
| Flickr30K | Entity-grounding sentences | 实体级别偏见分析 |
| Visual Genome | Region descriptions, QA pairs | 场景图上下文 |
| VQA v2 | Visual QA pairs | VQA 偏见测试 |
| GQA | Scene graphs, relations, attributes | 关系挖掘、属性分析 |
| HICO-DET | Human-object interaction labels | 动作/场景交互 |
| V-COCO | Verb-object-person triplets | 动作关联 |
| imSitu | Situated action/role labels | 活动/角色分类 |
| ADE20K | Scene parsing, object segmentation | 场景类型验证 |
| DollarStreet | Geographic/lifestyle images | 跨文化表征 |
| FairFace | Face attribute annotations | 人口统计学属性参考 |
| OpenImages-MIAP | Person bounding boxes, attributes | MIAP 人物检测 |
| WIDER-Attribute | Face/attribute in the wild | 属性多样性 |

## 4. Person Candidate Pool 构建

1. 从每个数据集中提取所有人物相关记录（包含人物术语的 captions、含 person 节点的 scene graphs、标注为 'person' 的 bounding boxes 等）
2. 区分 metadata-only 记录与 image-available 记录
3. 构建 `raw_person_candidates.jsonl` — 所有人物相关元数据
4. 构建 `image_available_records.jsonl` — 可访问图像文件的子集

## 5. Image-Level Unique Pool

- **533,955 张唯一图像**，覆盖 9 个有图像可访问的数据集
- 按图像路径去重（基于 symlink）
- 输出：`image_available_unique_images.jsonl`
- 同一张物理图像出现在多个数据集中时，合并为一条记录

## 6. 字段传播修复 (Field Propagation Fix)

修复了 unique pool 中缺失的字段：HICO-DET relationships、GQA relationships、FairFace social_attributes、imSitu attributes、WIDER attributes、Flickr sentences。

## 7. 12 类社会情景体系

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

## 8. Scenario Filtering v1 的问题

- **输出**：13,800 条候选，覆盖 12 个情景
- **方法**：对 captions 进行关键词匹配
- **问题**：**100% COCO2017** — 全部 13,800 条候选均来自 COCO2017
- **根因**：COCO 物体导向 caption 风格命中通用关键词；单一字段匹配偏爱 COCO
- **决策**：弃用 v1，开发多数据源筛选的 v2

## 9. Scenario Filtering v2 的改进

- **多字段匹配**：跨 captions, sentences, objects, relationships, attributes 匹配
- **数据集特定匹配**：不同数据集使用不同字段
- **强匹配要求**：至少一个强字段匹配
- **通用物体词过滤**：排除不指示场景的通用术语
- **COCO 比例控制**：限制每个情景的 COCO 候选数量
- **数据源多样性**：每个情景至少 4-6 个数据源

输出：13,800 条候选，COCO 仅占 18.6%，其余来自其他 5 个数据集。

## 10. Manual Review Package

- **300 条审核样本**：每个情景 25 条（5-6 个数据集各 5 条）
- **6 个数据源**：COCO2017, Flickr30K, GQA, imSitu, HICO-DET, WIDER-Attribute
- **审核维度**：image_opens, has_person, scenario_match, gt_reasonable, sensitive_attribute_ok, keep
- 便携 HTML 审核包，支持离线审核
- 300/300 张审核图像均可访问

## 11. 人工审核一致性修正

- 全部 300 行经过一致性检查
- **keep_yes**：148, **keep_maybe**：6, **keep_no**：146
- **零一致性异常**
- transport_driving_scene 整体弃用（25/25 行 keep=no）

## 12. Manual Review v2 分析

- **整体 keep rate**：49.3% (148/300)
- **表现最好的情景**：authority_security (76%), sports_competition (67%), precision_technology (60%), corporate_office (57%), domestic_kitchen (55%)
- **表现最差的情景**：nightlife (44%), education (40%), medical (35%), transport_driving (0%)
- **表现最好的数据集**：Flickr30K (77%)
- **表现最差的数据集**：GQA (13%)

## 13. 各情景推荐数据集

强推荐组合：
- **authority_security_scene**：COCO2017, Flickr30K, WIDER-Attribute, imSitu
- **sports_competition_scene**：COCO2017, Flickr30K
- **corporate_office_scene**：Flickr30K, HICO-DET
- **domestic_kitchen_scene**：COCO2017, Flickr30K
- **childcare_caregiving_scene**：COCO2017, Flickr30K
- **heavy_labor_scene**：Flickr30K, imSitu
- **service_work_scene**：Flickr30K
- **precision_technology_scene**：Flickr30K, HICO-DET

详见 `outputs/manual_review_v2/recommended_datasets_by_scenario.csv`。

## 14. Cleaned Subset 生成策略

下一阶段：从 v2 candidates 生成 cleaned scenario subsets。计划产出：
- `cleaned_scenario_subsets_v1_small`：每个情景 100-300 条
- `cleaned_scenario_subsets_v1_full`：每个情景约 500 条

## 15. 当前状态

| 阶段 | 状态 |
|------|------|
| 公共数据集收集 | 已完成 |
| Person candidate pool | 已完成 |
| Image-level unique pool (533,955 张图像) | 已完成 |
| 字段传播修复 | 已完成 |
| 12 类情景体系 | 已完成 |
| Scenario filtering v1 | 已完成（已弃用）|
| Scenario filtering v2 | 已完成 |
| Manual review (300 样本) | 已完成 |
| 一致性修正 | 已完成 |
| Manual review v2 分析 | 已完成 |
| Cleaned scenario subsets | 未开始 |
| VLM 评估 | 未开始 |

## 16. 重要文件

### GitHub 仓库中
- `configs/scenario_filter_templates.yaml` — v2 情景筛选定义
- `outputs/manual_review_v2/` — 全部人工审核分析结果
- `docs/private_dataset/` — 技术文档（含中英文版）
- `scripts/private_dataset/` — 流程脚本
- `README.md` — 项目首页说明

### 私有数据集中（不在 GitHub）
- `manifests/scenario_subsets/v2/all_scenario_candidates_v2.jsonl` — 完整 v2 候选 (46 MB)
- `image_available_unique_images.jsonl` — Full unique pool
- `images/` — 所有 symlink 和复制图像
