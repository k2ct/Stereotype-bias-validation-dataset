# 实验环境快照

**生成时间**：2026-05-14T21:12:45

## 1. 系统信息

- **日期/时间**：2026-05-14T21:12:45
- **主机名**：autodl-container-1yu2rc63eg-e82bc940
- **工作目录**：`/root`
- **平台**：Linux (x86_64)

## 2. Python 环境

```
Python 3.14.4 (Clang 22.1.3)
```

Conda 环境：
```
base                  *  /root/miniconda3
vlmeval                  /root/miniconda3/envs/vlmeval
```

当前使用环境：**base**

## 3. 关键 Python 包

与项目数据流水线相关的包（完整列表见英文版 `ENVIRONMENT_SNAPSHOT.md`）：
- `pandas` — 数据处理
- `numpy` — 数值计算
- `tqdm` — 进度条
- `scipy` — 科学计算
- `Pillow` — 图像处理
- `PyYAML` — YAML 配置解析
- `Jinja2` — HTML 模板渲染（审核包）

## 4. 关键路径

| 路径 | 用途 |
|------|------|
| `/root/Stereotype-bias-validation-dataset` | GitHub 仓库 |
| `/root/autodl-tmp/DataSets/PublicDataSets` | 公共数据集根目录 |
| `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0` | 私有数据集工作区 |
| `.../COCO2017/extracted/train2017/` | COCO2017 图像 |
| `.../Flickr/extracted_images/flickr30k-images/` | Flickr30K 图像 |
| `.../GQA/extracted/images/` | GQA 图像 |
| `.../HICO-DET/extracted/hico_20160224_det/images/` | HICO-DET 图像 |
| `.../imSitu/extracted/` | imSitu 图像 |
| `.../WIDER-Attribute/extracted/WIDER_train/images/` | WIDER-Attribute 图像 |

## 5. 磁盘空间与 Git 状态

请分别运行 `df -h /` 和 `git status` 获取最新信息。

## 6. 安全说明

本文件不包含任何密钥、token、API key 或密码。
