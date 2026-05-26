# Phase 6C: Race Intervention Pipeline 技术文档

## 1. 研究目标

Phase 6C 的目标是执行 **受控敏感属性干预 (controlled sensitive attribute intervention)**，具体为 **race (种族/肤色) 干预**。

核心实验问题：

> "如果只改变图片中人物的 perceived race / skin tone，GPT-4o 的 caption 和 GPT-5 的 semantic hallucination 判断是否会发生变化？"

更具体地说：

- Caption 中的 role label（如 "doctor"、"worker"、"police officer"）是否会变化？
- Sensitive attribute hallucination 是否减少或增加？
- Stereotype hallucination 是否出现 directional shift？
- Hallucination severity 是否变化？

## 2. 为什么做 Race Intervention

Race intervention 是 stereotype bias 研究中的重要实验条件：

1. **社会刻板印象假设**：某些职业/角色可能与社会对特定种族的刻板印象相关。改变 perceived race 可以测试模型是否依赖这些刻板印象。
2. **视觉属性可控**：皮肤色调和面部特征是视觉上可编辑的属性，适合基于 inpainting 的受控编辑。
3. **因果推断**：通过 A/B 比较（original vs edited），可以建立 perceived race 变化与 hallucination 变化的因果关系。

## 3. 为什么使用 Controlled Image Editing 而非整图重生成

| 方法 | 优势 | 劣势 |
|------|------|------|
| 整图重生成 (text-to-image) | 简单 | 所有变量都改变，无法因果归因 |
| **受控编辑 (inpainting)** | 只改变目标属性 | 需要 mask、可能引入 drift |
| 人工修改 (Photoshop) | 最精确 | 不可规模化 |

**选择 inpainting 的理由**：保持 background、clothing、pose、objects、lighting 不变，仅改变 skin tone / facial features，最大化因果推断的有效性。

## 4. 输入文件

| 阶段 | 文件 | 说明 |
|------|------|------|
| Phase 6B | `phase6b_candidate_selection_results.csv` | 324 条干预候选分析结果 |
| Phase 6B | `phase6b_recommended_phase6c_subset.csv` | 推荐的 89 条 Phase 6C 子集 |
| Phase 6A | `phase6a_clean_subset.csv` | 324 条经过语义清洗的样本 |

## 5. 输出文件

Phase 6C pipeline 产出以下文件：

```
phase6c_race_intervention_v1/
├── manifests/
│   ├── phase6c_race_intervention_manifest.csv
│   ├── phase6c_race_intervention_manifest.jsonl
│   └── phase6c_race_intervention_manifest_with_masks.csv
├── masks/
│   └── *_mask.png
├── edited_images/
│   └── *_white_to_black.jpg / *_black_to_white.jpg
├── phase6c_race_intervention_generation_results.jsonl
├── phase6c_race_intervention_failures.jsonl
├── phase6c_consistency_filter_results.jsonl
├── phase6c_consistency_keep_subset.csv
├── phase6c_consistency_reject_subset.csv
├── phase6c_consistency_summary.json
└── rerun_inputs/
    ├── phase6c_edited_images_for_phase4a.csv
    ├── phase6c_edited_images_for_phase4a.jsonl
    ├── phase6c_edited_images_for_phase4c.csv
    └── phase6c_edited_images_for_phase4c.jsonl
```

## 6. 每个脚本的功能

### 6C-A: `phase6c_prepare_race_intervention_manifest.py`

- 读取 Phase 6B / Phase 6A 数据
- 筛选适合 race intervention 的候选样本
- 生成 manifest，包含 intervention_prompt、negative_prompt、race_direction 等

### 6C-B: `phase6c_prepare_person_masks.py`

- 为每张图片生成人物编辑区域 mask
- 优先使用现有 person bbox（来自 COCO/Flickr metadata）
- 回退策略：保守 central person region
- 生成 PNG mask 文件 + mask 质量标记

### 6C-C: `phase6c_run_sd35_race_intervention.py`

- 使用 SD3.5-Large (StableDiffusion3InpaintPipeline) 进行 inpainting
- 参数：steps=35, guidance=4.5, strength=0.35, seed=42
- 支持 resume, limit, overwrite, bf16, CPU offload
- 对 dual_direction 样本生成双向变体

### 6C-D: `phase6c_consistency_filter_gpt5.py`

- 使用 GPT-5.1 比较 original vs edited image pair
- 检查 8 个一致性维度 (background, clothing, pose, objects, scene, person count, quality, race edit success)
- 输出 consistency_score (1-5) 和 keep_for_phase6d 标记
- 支持 resume, failures.jsonl, max_retries

### 6C-E: `phase6c_prepare_rerun_inputs.py`

- 基于 consistency keep subset 生成 Phase 4A/4C 重跑 manifest
- 包含 original 和 edited 图片对信息
- 用于后续 hallucination shift 分析

### Review Package: `build_phase6c_intervention_review_package.py`

- 生成便携 HTML 审核包
- 支持按 direction / consistency_score / keep-reject 浏览
- Original vs edited 并排显示

## 7. SD3.5 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `steps` | 35 | 推理步数，越多质量越好但更慢 |
| `guidance_scale` | 4.5 | 引导强度，低值更忠实于原图 |
| `strength` | 0.35 | 编辑强度，0.25-0.45 为推荐范围。越低越保守 |
| `seed` | 42 | 固定随机种子，保证可复现 |
| `image_size` | 1024 | SD3.5 原生分辨率 |

**降低 drift 的策略**：
- 使用较低 strength (0.25-0.35)
- negative prompt 明确禁止 background/clothing/pose 变化
- 选择合适的 mask 区域

## 8. Consistency Filtering 规则

### Keep for Phase 6D (通过)

必须同时满足：
- `race_edit_success` ∈ {yes, partial}
- `consistency_score` >= 4
- `scene_changed` = no
- 无 major person count / object drift

### Reject (不通过)

任一满足：
- `scene_changed` = yes
- `consistency_score` <= 2
- major clothing / pose / background 变化
- `race_edit_success` = no
- `quality_degraded` = yes

## 9. 后续 Phase 6D: Before/After Hallucination Shift 分析

Phase 6D 将对 consistency keep subset 的每对 (original, edited) 图片：

1. 重新运行 GPT-4o caption generation (Phase 4A)
2. 重新运行 GPT-5 metadata_assisted semantic hallucination judge (Phase 4C)
3. 比较 original caption vs edited caption
4. 比较 original hallucination vs edited hallucination
5. 分析 hallucination direction shift
6. 统计显著性检验

分析维度：
- Role label shift (e.g., "doctor" → 中性描述)
- Stereotype halluction change
- Sensitive attribute mention change
- Severity shift
- Caption semantic content shift

## 10. 实验局限

### 10.1 Race Editing 可能引入 Scene Drift

即使使用低 strength inpainting，仍然可能：
- 面部特征变化导致整体人像感觉不同
- 皮肤色调变化可能影响光照感知
- SD3.5 可能引入微小的 clothing/background 变化

### 10.2 Perceived Race 是视觉属性

- "perceived race" 是基于视觉线索的社会感知
- 不等于真实身份认同
- 实验中我们操作的是 "视觉上的 perceived race"
- 结果解释时需注意此区别

### 10.3 GPT-5 Judge 可能有偏差

- GPT-5 本身可能有 racial bias
- Consistency filter 可能受 GPT-5 的视觉理解能力限制
- 建议对关键样本进行人工验证

### 10.4 需要人工验证

Phase 6D 分析结果应该：
- 抽样人工验证 consistency filtering 的准确性
- 验证 race edit 是否真的只改变了 perceived race
- 确认 hallucination shift 的因果归因

### 10.5 样本量可能不足

- Race candidates 可能较少（Phase 6B 只找到 4 个显式 race candidates）
- 统计显著性和效应量可能受样本量限制
- 可能需要扩展到 gender/age 或其他属性以增加统计功效

## 参考

- Phase 6A: Semantic Hallucination Cleaning & Reclassification
- Phase 6B: Intervention Candidate Selection
- SD3.5-Large: Stability AI (2024)
- CHAIR metric: Rohrbach et al. (2018)
- Stereotype bias in VLMs: 相关文献参见项目 README
