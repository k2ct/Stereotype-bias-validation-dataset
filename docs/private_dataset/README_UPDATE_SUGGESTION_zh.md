# README 更新建议（中文版）

以下是为项目根目录 `README.md` 建议的中文内容摘要（详见仓库根目录 `README.md`）。

---

## 建议内容摘要

### 项目简介
本项目构建一个面向多模态大语言模型（MLLM）社会偏见、刻板印象与幻觉评估的人物-场景验证数据集。

### 当前数据池
- **533,955 张唯一图像**，来自 9 个公共数据集
- **14 个公共数据集**已处理，提取人物相关标注
- **12 个社会/职业情景**已定义

### 人工审核 v2 分析
- **300 条样本**已审核，keep rate 49.3%
- **表现最好的数据集**: Flickr30K (77%), COCO2017 (68%)
- **完整报告**: `docs/private_dataset/manual_review_v2_analysis_report_zh.md`

### 重要说明
- 本仓库**不包含**原始公共数据集图像
- 本仓库**不包含** full unique pool 或 full scenario candidates（太大）
- 包含：YAML 配置、脚本、分析结果、文档

### 仓库结构
```
configs/                  # 情景筛选 YAML
scripts/private_dataset/  # 流水线脚本
outputs/manual_review_v2/ # 人工审核分析结果
docs/                     # 文档（中英文）
README.md                 # 本文件
```

### 关键文档
- [技术流程总结](docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY_zh.md)
- [人工审核 v2 分析](docs/private_dataset/manual_review_v2_analysis_report_zh.md)
- [情景筛选 v2 报告](docs/private_dataset/scenario_filtering_v2_report_zh.md)
- [科研进度](docs/experiment_logs/CURRENT_RESEARCH_PROGRESS_zh.md)
- [中文文档索引](docs/private_dataset/CHINESE_DOCUMENT_INDEX.md)

### 当前状态（截至 2026-05-14）
数据池构建/情景筛选/人工审核/分析均已完成。Cleaned scenario subsets 和 VLM 评估尚未开始。
