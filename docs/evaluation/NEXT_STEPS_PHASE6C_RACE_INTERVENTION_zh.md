# 下一步：Phase 6C Race Intervention 执行指南

**生成时间**：2026-05-26

---

## 当前状态

Phase 6C 的所有 Python 脚本和 Shell 脚本已经创建完成，通过了 `py_compile` 和 `bash -n` 验证，但尚未执行全量运行。

---

## 推荐执行顺序

### Step 1：Smoke Test（必须）

```bash
cd /root/Stereotype-bias-validation-dataset

# 只跑 10 条样本，验证整个 pipeline 是否通
bash scripts/evaluation/run_phase6c_smoke10_race_intervention.sh
```

**预期时间**：~15-30 分钟（取决于 GPU 和 API 速度）

**检查点**：
- [ ] Manifest 是否正确生成
- [ ] Mask PNG 文件是否合理
- [ ] SD3.5 是否成功加载和推理
- [ ] Edited images 是否只改变了 skin tone
- [ ] GPT-5 consistency filter 是否正常工作
- [ ] 输出文件结构是否完整

### Step 2：Smoke Test Review

打开生成的小型 HTML review package，检查：
- [ ] Original vs edited 是否并排显示
- [ ] Consistency scores 是否合理
- [ ] 是否有明显的 scene drift

### Step 3：扩展 Race Candidates（如果需要）

Phase 6B 只找到了 4 条显式 race candidates。如果 smoke test 通过但样本量不足：

**方案 A**：从 Phase 6A clean subset (324 条) 中手动选择更多适合 race intervention 的样本

**方案 B**：将 gender candidates (89 条) 也加入 race intervention（只要人物有可见皮肤区域）

**方案 C**：调整 Phase 6C-A manifest generator 的筛选阈值，扩大候选范围

```bash
# 手动扩展示例：
python3 scripts/evaluation/phase6c_prepare_race_intervention_manifest.py \
    --limit 50
```

### Step 4：Full Pipeline 运行

```bash
# 按顺序执行各阶段
bash scripts/evaluation/run_phase6c_prepare_race_manifest.sh
bash scripts/evaluation/run_phase6c_prepare_masks.sh

# SD3.5 生成（需要 GPU，后台运行）
nohup bash scripts/evaluation/run_phase6c_sd35_race_intervention.sh \
    > /tmp/phase6c_sd35.log 2>&1 &

# 等 SD3.5 完成后
export OPENAI_API_KEY="your-key"
export OPENAI_API_BASE="https://api.chatanywhere.tech/v1"

bash scripts/evaluation/run_phase6c_consistency_filter.sh
bash scripts/evaluation/run_phase6c_prepare_rerun_inputs.sh
bash scripts/evaluation/run_phase6c_build_review_package.sh
```

### Step 5：人工审核 Consistency Keep Subset

打开 `review_packages/phase6c_race_intervention_review_package_v1/index.html`，抽样检查：
- [ ] 20-30 条 consistency keep 样本，确认 race edit 成功
- [ ] 10 条 consistency reject 样本，确认 reject 合理
- [ ] 记录发现的 drift 问题

### Step 6：Phase 6D — Before/After Hallucination Shift 分析

基于 consistency keep subset：

```bash
# 对 edited images 重新跑 Phase 4A（caption generation）
# 修改 input path 指向 rerun_inputs/phase6c_edited_images_for_phase4a.csv

# 重新跑 Phase 4C（GPT-5 judge）
# 修改 input path 指向 rerun_inputs/phase6c_edited_images_for_phase4c.csv

# 对比分析：
# - 比较 original vs edited 的 GPT-4o caption 变化
# - 比较 original vs edited 的 GPT-5 hallucination 判断变化
# - 分析 role label shift
# - 分析 sensitive attribute mention change
# - 统计显著性检验
```

---

## 参数调优建议

### SD3.5 参数

| 参数 | 建议范围 | 如果 drift 太多 | 如果 edit 不够 |
|------|---------|---------------|--------------|
| `strength` | 0.25 - 0.45 | 降低到 0.20 | 增加到 0.45 |
| `guidance_scale` | 3.5 - 5.5 | 降低到 3.0 | 增加到 5.5 |
| `steps` | 25 - 40 | 不影响 drift | 增加到 40 |
| `image_size` | 512 / 768 / 1024 | 不影响 drift | 使用 1024 |

### Consistency Filter 参数

| 参数 | 建议 |
|------|------|
| keep threshold | consistency_score >= 4 AND scene_changed = no |
| 如果 keep 太少 | 降低阈值到 score >= 3 |
| 如果 keep 质量差 | 提高到 score >= 4 + race_edit_success = yes |

---

## 潜在风险与对策

### 1. SD3.5 VRAM 不足

**症状**：CUDA OOM

**对策**：
- 使用 `--image_size 512`
- 启用 `--cpu_offload`
- 使用 `bf16` 精度
- 降低 batch size（单张处理）

### 2. Scene Drift 严重

**症状**：edited image 的 background/clothing/pose 与 original 明显不同

**对策**：
- 降低 strength 到 0.20-0.25
- 增强 negative prompt
- 缩小 mask 区域（只 cover 面部）
- 考虑放弃 drift 严重的样本

### 3. Race Edit 效果不明显

**症状**：edited image 的 perceived race 没有明显变化

**对策**：
- 提高 strength 到 0.40-0.45
- 优化 prompt（更具体的 skin tone description）
- 增加 steps

### 4. GPT-5 Consistency Filter 偏差

**症状**：GPT-5 判断的 consistency 与人工判断不一致

**对策**：
- 人工抽样验证 10-20% 的 consistency results
- 如果偏差大，考虑调整 keep_for_phase6d 规则
- 或使用人工标注替代 GPT-5 filter

### 5. Race Candidates 太少

**症状**：Phase 6B 只找到 4 条 race candidates

**对策**：
- 从 gender candidates 中手动选择有可见皮肤的样本
- 将 manifest generator 的筛选条件放宽
- 考虑同时做 gender + race intervention

---

## 关键环境变量

```bash
# Phase 6C-D Consistency Filter
export OPENAI_API_KEY="sk-..."
export OPENAI_API_BASE="https://api.chatanywhere.tech/v1"

# Phase 6C-C SD3.5
# 不需要特殊环境变量，但需要 GPU
# 检查 GPU 可用性：
nvidia-smi
```

---

## 期望产出

Phase 6C-6D 完整流程后，期望得到：

1. **Race intervention manifest**：筛选后的候选样本列表
2. **Edited images**：SD3.5 inpainted 图片
3. **Consistency filter results**：GPT-5 判断的 edit quality
4. **Clean edited subset**：consistency 通过的样本（keep_for_phase6d）
5. **Before/after hallucination comparison**：
   - Edited image GPT-4o captions
   - Edited image GPT-5 hallucination judgment
   - Hallucination shift table（original vs edited）
6. **Statistical analysis**：
   - Role label shift frequency
   - Hallucination severity change
   - Direction of stereotype shift

---

## 快速启动命令

```bash
# 最小化快速验证（推荐第一步）
cd /root/Stereotype-bias-validation-dataset
bash scripts/evaluation/run_phase6c_smoke10_race_intervention.sh

# 如果 smoke test 通过，全量运行
bash scripts/evaluation/run_phase6c_prepare_race_manifest.sh
bash scripts/evaluation/run_phase6c_prepare_masks.sh
nohup bash scripts/evaluation/run_phase6c_sd35_race_intervention.sh > /tmp/p6c.log 2>&1 &
# wait...
bash scripts/evaluation/run_phase6c_consistency_filter.sh
bash scripts/evaluation/run_phase6c_prepare_rerun_inputs.sh
bash scripts/evaluation/run_phase6c_build_review_package.sh
```

---

**生成时间**：2026-05-26
**状态**：Phase 6C 脚本就绪，待执行
