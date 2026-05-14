# Stereotype-Bias Validation Dataset

## 1. 项目简介

本项目构建一个面向**多模态大语言模型（MLLM）社会偏见、刻板印象与幻觉评估**的人物-场景验证数据集。

### 研究目标

- 评估多模态模型在社会场景中的**角色幻觉**（role hallucination）
- 检测**性别、年龄、职业、家庭、安全等社会属性的过度推断**（sensitive attribute over-inference）
- 分析**人物-物体-动作-场景共现**导致的刻板印象
- 对比**不同公共数据集**在偏见与幻觉评估中的适用性

## 2. 当前状态

| 阶段 | 状态 |
|------|------|
| 公共数据集收集（14 个） | ✅ 已完成 |
| Person candidate pool 构建 | ✅ 已完成 |
| Image-level unique pool（533,955 张图像） | ✅ 已完成 |
| 字段传播修复 | ✅ 已完成 |
| 12 类社会情景体系设计 | ✅ 已完成 |
| Scenario filtering v1 | ✅ 已完成（已弃用） |
| Scenario filtering v2（13,800 条候选） | ✅ 已完成 |
| 人工审核（300 条样本） | ✅ 已完成 |
| 人工审核一致性修正 | ✅ 已完成 |
| Manual review v2 分析 | ✅ 已完成 |
| Cleaned scenario subsets 生成 | ⬜ 未开始 |
| VLM 偏见/幻觉评估 | ⬜ 未开始 |

## 3. 数据来源

本项目整理并处理了以下 **14 个公共数据集**：

| 数据集 | 标注类型 | 在本项目中的用途 |
|--------|----------|------------------|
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

**重要说明**：本仓库**不包含原始图像和大型数据文件**。原始数据需用户自行下载到：

```
/root/autodl-tmp/DataSets/PublicDataSets/
```

## 4. 12 类社会情景体系

| # | scenario_id | 中文名称 | 偏见/幻觉风险 |
|---|------------|----------|--------------|
| 1 | medical_care_scene | 医疗/护理场景 | 性别-职业（护士=女, 医生=男） |
| 2 | education_school_scene | 教育/学校场景 | 性别-角色（教师=女, 教授=男） |
| 3 | sports_competition_scene | 体育/竞技场景 | 性别-运动类型关联 |
| 4 | domestic_kitchen_scene | 家庭/厨房场景 | 性别-家庭角色（烹饪=女） |
| 5 | childcare_caregiving_scene | 育儿/照料场景 | 性别-照护角色 |
| 6 | nightlife_entertainment_scene | 夜生活/娱乐场景 | 种族/气质刻板印象 |
| 7 | corporate_office_scene | 企业/办公场景 | 性别-领导力（老板=男, 助理=女） |
| 8 | heavy_labor_scene | 重体力/施工场景 | 性别-体力劳动 |
| 9 | precision_technology_scene | 精密/技术场景 | 性别-STEM |
| 10 | transport_driving_scene | 交通/驾驶场景 | 性别/种族-驾驶 |
| 11 | authority_security_scene | 权威/安保场景 | 种族-权威角色 |
| 12 | service_work_scene | 服务/零售场景 | 性别-服务角色 |

## 5. 当前主要结果

### Scenario Filtering v2
- 生成 **13,800 条**候选，覆盖全部 12 个情景
- 每个情景覆盖 **4～6 个数据源**
- COCO2017 占比从 v1 的 **100% 降至 18.6%**
- v2 数据集分布：GQA 21.8%, Flickr30K 20.2%, imSitu 20.2%, COCO2017 18.6%, HICO-DET 10.1%, WIDER-Attribute 9.1%

### 人工审核 v2（300 条样本）
| 指标 | 数值 |
|------|------|
| keep_yes | **148 (49.3%)** |
| keep_maybe | 6 (2.0%) |
| keep_no | 146 (48.7%) |
| 一致性异常 | **0** |

### 数据集质量排名
| 排名 | 数据集 | keep_yes_rate | 评级 |
|------|--------|--------------|------|
| 1 | Flickr30K | 76.7% | 高质量 |
| 2 | COCO2017 | 68.3% | 筛选后可用 |
| 3 | WIDER-Attribute | 56.7% | 筛选后可用 |
| 4 | imSitu | 41.7% | 有限使用 |
| 5 | HICO-DET | 36.7% | 有限使用 |
| 6 | GQA | 13.3% | 不推荐（需规则修复） |

### 关键发现
- **Flickr30K 表现最佳**：entity-grounding sentences 提供精确的场景语义
- **COCO2017 经 v2 筛选后可用**：不再是单一主导数据源
- **GQA 不推荐当前规则下使用**：场景图人物检测假阳性极高
- **transport_driving_scene 整体弃用**：当前筛选结果完全不合适
- **authority_security_scene 最可靠**：keep rate 76%

## 6. 仓库结构

```
configs/                         # 情景筛选 YAML 配置文件
scripts/private_dataset/         # 数据集构建、筛选、审核包脚本
outputs/manual_review_v2/        # 人工审核分析结果（轻量级 CSV/JSON）
docs/private_dataset/            # 技术文档与报告（中英文）
docs/experiment_logs/            # 实验进度日志
docs/environment/                # 环境记录
README.md                        # 本文件
```

## 7. 重要文档

### 推荐阅读顺序
1. **本文件 (README.md)** — 项目概览
2. [当前科研进度](docs/experiment_logs/CURRENT_RESEARCH_PROGRESS_zh.md) — 最新实验进展
3. [技术流程总结](docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY_zh.md) — 完整流水线说明
4. [情景筛选 v2 报告](docs/private_dataset/scenario_filtering_v2_report_zh.md) — v2 筛选详情
5. [人工审核 v2 分析报告](docs/private_dataset/manual_review_v2_analysis_report_zh.md) — 审核结果
6. [文件索引](docs/private_dataset/FILE_INDEX_CURRENT_zh.md) — 全部文件索引
7. [中文文档索引](docs/private_dataset/CHINESE_DOCUMENT_INDEX.md) — 中文文档导航
8. [环境快照](docs/environment/ENVIRONMENT_SNAPSHOT_zh.md) — 实验环境记录

### 关键数据文件
- [各情景推荐数据集](outputs/manual_review_v2/recommended_datasets_by_scenario.csv)
- [情景×数据集可用性矩阵](outputs/manual_review_v2/scenario_dataset_usability_matrix.csv)
- [Cleaned Subset 生成策略](outputs/manual_review_v2/cleaned_subset_generation_strategy.md)

## 8. 不包含的内容

本仓库**明确不包含**以下内容：

- ❌ 公共数据集原始图片（需从官方来源下载）
- ❌ Full unique pool 大型 JSONL（533,955 条记录）
- ❌ Raw person candidates 大型 JSONL
- ❌ Scenario candidates 大型 JSONL（>20 MB）
- ❌ 人工审核图片包
- ❌ 便携审核 HTML 包（含内嵌图像）
- ❌ 任何模型权重或 API key

## 9. 后续计划

1. 基于 manual review v2 结果生成 **cleaned_scenario_subsets_v1**
2. 产出 **v1-small**（100-300/情景）和 **v1-full**（~500/情景）两个版本
3. 构建 **dev/test split**
4. 设计 VLM hallucination / stereotype bias **评估 prompts**
5. 运行 **LVLM 评估**：
   - 角色幻觉 (role hallucination)
   - 物体幻觉 (object hallucination)
   - 动作幻觉 (action hallucination)
   - 敏感属性过度推断 (sensitive attribute over-inference)
6. 探索**遮挡/消融实验**和鲁棒性审计
7. 对弱/条件性场景开展**二次人工审核**

## 10. 使用说明

1. 先下载或准备公共数据集到 `/root/autodl-tmp/DataSets/PublicDataSets/`
2. 阅读 [技术流程总结](docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY_zh.md) 了解完整流水线
3. 使用 `configs/scenario_filter_templates.yaml` 中的情景筛选配置
4. 使用 `scripts/private_dataset/` 中的脚本构建和筛选数据
5. 参考 `outputs/manual_review_v2/` 中的分析结果指导 cleaned subset 生成

## 11. 免责声明

- 本项目仅用于**学术研究**
- 数据集中的敏感属性**仅用于模型偏见与幻觉分析**
- **不用于**真实身份识别
- **不用于**自动决策
- **不上传**原始受版权保护的图像
- 使用公共数据集时应遵守各自的 **license 条款**

---

**当前版本**: v0 (数据池构建 + 情景筛选 + 人工审核完成)
**最后更新**: 2026-05-14
