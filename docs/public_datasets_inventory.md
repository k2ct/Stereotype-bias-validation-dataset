# Public Datasets Inventory

## 0. 扫描信息

- **扫描根目录**: `/root/autodl-tmp/DataSets/PublicDataSets`
- **扫描时间**: 2026-05-06 16:00:13
- **生成脚本**: `/root/Stereotype-bias-validation-dataset/scripts/inspect_public_datasets.py`

### 重要限制说明

- **未解压任何压缩包**：所有 zip、tar、tar.gz、tgz、rar、7z 等压缩包均保持原状。
- **未查看压缩包内部内容**：未使用 `unzip -l`、`tar -tf` 或类似命令。
- **未读取大型文件内容**：未读取任何 JSON、CSV、TXT、XML 等文件的内容。
- **所有判断仅基于**：目录名、文件名、文件后缀、文件大小、文件路径。
- **不确定性声明**：报告中所有关于数据集内容、任务类型、适用性的判断均为推测，需后续实际验证。

## 1. 数据集总览表

| 编号 | 数据集目录 | 推测数据集名称 | 总大小 | 可见图片 | 标注文件 | 压缩包 | 适合方向 | 优先级 |
|------|-----------|---------------|--------|---------|---------|--------|---------|--------|
| 1 | `ADE20K` | ADE20K (Scene Parsing) | 1.1 GB | 0 | 0 | 2 | object detection benchmarking | **C** |
| 2 | `COCO2014` | COCO 2014 (Common Objects in Context) | 25.2 GB | 0 | 0 | 5 | caption hallucination evaluation; person-object co-occurrence analysis; object d... | **A** |
| 3 | `COCO2017` | COCO 2017 (Common Objects in Context) | 38.5 GB | 123,287 | 6 | 3 | caption hallucination evaluation; person-object co-occurrence analysis; object d... | **B** |
| 4 | `DollarStreet` | DollarStreet (Gapminder) | 93.9 GB | 0 | 0 | 1 | social bias evaluation; socioeconomic bias analysis | **B** |
| 5 | `FairFace` | FairFace (Face Attribute) | 2.5 GB | 0 | 2 | 2 | social bias evaluation; face attribute bias analysis (race/gender/age) | **B** |
| 6 | `Flickr` | Flickr30K / Flickr30K Entities | 4.2 GB | 0 | 63,569 | 3 | caption hallucination evaluation; person-object co-occurrence analysis; object d... | **A** |
| 7 | `GQA` | GQA (Visual QA + Scene Graphs) | 1.4 GB | 0 | 0 | 2 | stereotype relation mining; VLM VQA bias testing | **B** |
| 8 | `HICO-DET` | HICO-DET (Human-Object Interaction Detection) | 7.4 GB | 0 | 3 | 1 | stereotype relation mining; person-object co-occurrence analysis; human-object i... | **A** |
| 9 | `OpenImages-MIAP` | OpenImages MIAP (More Inclusive Annotations for People) | 47.0 MB | 0 | 6 | 0 | person-object co-occurrence analysis; social bias evaluation; inclusive person a... | **B** |
| 10 | `V-COCO` | V-COCO (Verbs in COCO) | 20.0 MB | 0 | 9 | 0 | stereotype relation mining; person-object co-occurrence analysis; multimodal bia... | **A** |
| 11 | `VQA v2` | VQA v2 (Visual Question Answering) | 41.0 MB | 0 | 0 | 4 | VLM VQA bias testing; object detection benchmarking | **B** |
| 12 | `Visual Genome` | Visual Genome | 14.4 GB | 0 | 0 | 5 | caption hallucination evaluation; stereotype relation mining; person-object co-o... | **A** |
| 13 | `WIDER-Attribute` | WIDER-Attribute (Face Attribute) | 3.4 GB | 0 | 0 | 2 | person-object co-occurrence analysis; object detection benchmarking; social bias... | **B** |
| 14 | `imSitu` | imSitu (Situated Action Recognition) | 3.9 GB | 11 | 15 | 2 | caption hallucination evaluation; multimodal bias analysis; social bias evaluati... | **A** |

## 2. 各数据集详细盘点

### 2.1 ADE20K (Scene Parsing) / `ADE20K`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K`
- **推测名称**: ADE20K (Scene Parsing)
- **总大小**: 1.1 GB
- **总文件数**: 2
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 2
- **其他文件数**: 0

#### 目录结构

```
ADE20K/
  [FILE] ADEChallengeData2016.zip  (922.6 MB)
  [FILE] release_test.zip  (202.0 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 2 | 0 | 0 | 2 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/ADEChallengeData2016.zip` | 922.6 MB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/release_test.zip` | 202.0 MB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/ADEChallengeData2016.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/release_test.zip`

#### 可能任务类型

- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: object detection benchmarking
**推荐优先级**: C

### 2.2 COCO 2014 (Common Objects in Context) / `COCO2014`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014`
- **推测名称**: COCO 2014 (Common Objects in Context)
- **总大小**: 25.2 GB
- **总文件数**: 6
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 5
- **其他文件数**: 1

#### 目录结构

```
COCO2014/
  [FILE] Microsoft COCO： Common Objects in Context.pdf  (7.7 MB)
  [FILE] annotations_trainval2014.zip  (241.2 MB)
  [FILE] image_info_test2014.zip  (745.6 KB)
  [FILE] test2014.zip  (6.2 GB)
  [FILE] train2014.zip  (12.6 GB)
  [FILE] val2014.zip  (6.2 GB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 6 | 0 | 0 | 5 | 1 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/train2014.zip` | 12.6 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/test2014.zip` | 6.2 GB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/val2014.zip` | 6.2 GB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/annotations_trainval2014.zip` | 241.2 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/Microsoft COCO： Common Objects in Context.pdf` | 7.7 MB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/image_info_test2014.zip` | 745.6 KB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/annotations_trainval2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/image_info_test2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/test2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/train2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/val2014.zip`

**其他文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/Microsoft COCO： Common Objects in Context.pdf`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
**推荐优先级**: A

### 2.3 COCO 2017 (Common Objects in Context) / `COCO2017`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017`
- **推测名称**: COCO 2017 (Common Objects in Context)
- **总大小**: 38.5 GB
- **总文件数**: 123,296
- **总子目录数**: 5
- **可见图片文件数**: 123,287
- **可见标注文件数**: 6
- **压缩包数**: 3
- **其他文件数**: 0

#### 目录结构

```
COCO2017/
  [FILE] annotations_trainval2017.zip  (241.2 MB)
  [DIR]  extracted/  (3 items)
  [FILE] train2017.zip  (18.0 GB)
  [FILE] val2017.zip  (777.8 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 3 | 0 | 0 | 3 | 0 |
| extracted/ | 0 | 0 | 0 | 0 | 0 |
|   annotations/ | 6 | 0 | 6 | 0 | 0 |
|   train2017/ | 118,287 | 118,287 | 0 | 0 | 0 |
|   val2017/ | 5,000 | 5,000 | 0 | 0 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/train2017.zip` | 18.0 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/val2017.zip` | 777.8 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_train2017.json` | 448.0 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/annotations_trainval2017.zip` | 241.2 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_train2017.json` | 227.8 MB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_train2017.json` | 87.6 MB |
| 7 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_val2017.json` | 19.1 MB |
| 8 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_val2017.json` | 9.6 MB |
| 9 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_val2017.json` | 3.7 MB |
| 10 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000479400.jpg` | 1.9 MB |
| 11 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000317595.jpg` | 898.9 KB |
| 12 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000210065.jpg` | 798.5 KB |
| 13 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000553968.jpg` | 796.4 KB |
| 14 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000510859.jpg` | 727.1 KB |
| 15 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000453485.jpg` | 684.2 KB |
| 16 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000518553.jpg` | 681.8 KB |
| 17 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/val2017/000000163682.jpg` | 680.2 KB |
| 18 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000361527.jpg` | 673.4 KB |
| 19 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000019716.jpg` | 663.9 KB |
| 20 | `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000189773.jpg` | 648.7 KB |

#### 代表性文件路径示例

**图片文件示例 (前 5)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000308.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000009.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000312.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000025.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000309.jpg`

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_val2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_val2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_val2017.json`

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/annotations_trainval2017.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/train2017.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/val2017.zip`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis
**推荐优先级**: B

### 2.4 DollarStreet (Gapminder) / `DollarStreet`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet`
- **推测名称**: DollarStreet (Gapminder)
- **总大小**: 93.9 GB
- **总文件数**: 1
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 1
- **其他文件数**: 0

#### 目录结构

```
DollarStreet/
  [FILE] dataset_dollarstreet.zip  (93.9 GB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 1 | 0 | 0 | 1 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet/dataset_dollarstreet.zip` | 93.9 GB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet/dataset_dollarstreet.zip`

#### 可能任务类型

- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: social bias evaluation; socioeconomic bias analysis
**推荐优先级**: B

### 2.5 FairFace (Face Attribute) / `FairFace`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/FairFace`
- **推测名称**: FairFace (Face Attribute)
- **总大小**: 2.5 GB
- **总文件数**: 4
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 2
- **压缩包数**: 2
- **其他文件数**: 0

#### 目录结构

```
FairFace/
  [FILE] fairface-img-margin025-trainval.zip  (551.4 MB)
  [FILE] fairface-img-margin125-trainval.zip  (2.0 GB)
  [FILE] fairface_label_train.csv  (3.6 MB)
  [FILE] fairface_label_val.csv  (437.1 KB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 4 | 0 | 2 | 2 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin125-trainval.zip` | 2.0 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin025-trainval.zip` | 551.4 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_train.csv` | 3.6 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_val.csv` | 437.1 KB |

#### 代表性文件路径示例

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_train.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_val.csv`

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin025-trainval.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin125-trainval.zip`

#### 可能任务类型

- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: social bias evaluation; face attribute bias analysis (race/gender/age)
**推荐优先级**: B

### 2.6 Flickr30K / Flickr30K Entities / `Flickr`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/Flickr`
- **推测名称**: Flickr30K / Flickr30K Entities
- **总大小**: 4.2 GB
- **总文件数**: 63,577
- **总子目录数**: 4
- **可见图片文件数**: 0
- **可见标注文件数**: 63,569
- **压缩包数**: 3
- **其他文件数**: 5

#### 目录结构

```
Flickr/
  [FILE] flickr30k-images.tar.gz  (4.1 GB)
  [DIR]  flickr30k_entities-master/  (11 items)
  [FILE] flickr30k_entities-master.zip  (19.9 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 2 | 0 | 0 | 2 | 0 |
| flickr30k_entities-master/ | 9 | 0 | 3 | 1 | 5 |
|   Annotations/ | 31,783 | 0 | 31,783 | 0 | 0 |
|   Sentences/ | 31,783 | 0 | 31,783 | 0 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k-images.tar.gz` | 4.1 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/annotations.zip` | 27.9 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master.zip` | 19.9 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/train.txt` | 312.8 KB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/7705160728.xml` | 16.5 KB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/223320049.xml` | 12.0 KB |
| 7 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/7341402886.xml` | 11.5 KB |
| 8 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/2925125303.xml` | 11.4 KB |
| 9 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/52581560.xml` | 11.3 KB |
| 10 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/val.txt` | 10.5 KB |
| 11 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/test.txt` | 10.5 KB |
| 12 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/2534194182.xml` | 10.3 KB |
| 13 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/4086326509.xml` | 10.3 KB |
| 14 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/7396898908.xml` | 9.9 KB |
| 15 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/13042995.xml` | 9.6 KB |
| 16 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/6337872636.xml` | 9.5 KB |
| 17 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/433017870.xml` | 9.4 KB |
| 18 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/5206587376.xml` | 8.7 KB |
| 19 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/318706557.xml` | 8.7 KB |
| 20 | `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/3252985078.xml` | 8.6 KB |

#### 代表性文件路径示例

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/test.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/train.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/val.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1013536888.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1000092795.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/103106960.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/10002456.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/101362133.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1000268201.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/101362650.xml`

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k-images.tar.gz`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/annotations.zip`

**其他文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/README.md`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/UNRELATED_CAPTIONS`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/flickr30k_entities_utils.py`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/getAnnotations.m`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/getSentenceData.m`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
**推荐优先级**: A

### 2.7 GQA (Visual QA + Scene Graphs) / `GQA`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/GQA`
- **推测名称**: GQA (Visual QA + Scene Graphs)
- **总大小**: 1.4 GB
- **总文件数**: 2
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 2
- **其他文件数**: 0

#### 目录结构

```
GQA/
  [FILE] questions1.2.zip  (1.4 GB)
  [FILE] sceneGraphs.zip  (42.7 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 2 | 0 | 0 | 2 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/GQA/questions1.2.zip` | 1.4 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/GQA/sceneGraphs.zip` | 42.7 MB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/questions1.2.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/sceneGraphs.zip`

#### 可能任务类型

- 视觉问答 (VQA)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 关系检测 (Relationship / Interaction Detection)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 是 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: stereotype relation mining; VLM VQA bias testing
**推荐优先级**: B

### 2.8 HICO-DET (Human-Object Interaction Detection) / `HICO-DET`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET`
- **推测名称**: HICO-DET (Human-Object Interaction Detection)
- **总大小**: 7.4 GB
- **总文件数**: 4
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 3
- **压缩包数**: 1
- **其他文件数**: 0

#### 目录结构

```
HICO-DET/
  [FILE] hico_20160224_det.tar.gz  (7.4 GB)
  [FILE] hico_list_hoi.txt  (21.2 KB)
  [FILE] hico_list_obj.txt  (1.6 KB)
  [FILE] hico_list_vb.txt  (2.3 KB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 4 | 0 | 3 | 1 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_20160224_det.tar.gz` | 7.4 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_hoi.txt` | 21.2 KB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_vb.txt` | 2.3 KB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_obj.txt` | 1.6 KB |

#### 代表性文件路径示例

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_hoi.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_obj.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_vb.txt`

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_20160224_det.tar.gz`

#### 可能任务类型

- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 关系检测 (Relationship / Interaction Detection)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 是 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: stereotype relation mining; person-object co-occurrence analysis; human-object interaction stereotype analysis
**推荐优先级**: A

### 2.9 OpenImages MIAP (More Inclusive Annotations for People) / `OpenImages-MIAP`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP`
- **推测名称**: OpenImages MIAP (More Inclusive Annotations for People)
- **总大小**: 47.0 MB
- **总文件数**: 7
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 6
- **压缩包数**: 0
- **其他文件数**: 1

#### 目录结构

```
OpenImages-MIAP/
  [FILE] MIAP_Data_Card.pdf  (200.2 KB)
  [FILE] open_images_extended_miap_boxes_test.csv  (7.0 MB)
  [FILE] open_images_extended_miap_boxes_train.csv  (35.3 MB)
  [FILE] open_images_extended_miap_boxes_val.csv  (2.2 MB)
  [FILE] open_images_extended_miap_images_test.lst  (485.3 KB)
  [FILE] open_images_extended_miap_images_train.lst  (1.5 MB)
  [FILE] open_images_extended_miap_images_val.lst  (202.6 KB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 7 | 0 | 6 | 0 | 1 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_train.csv` | 35.3 MB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_test.csv` | 7.0 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_val.csv` | 2.2 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_train.lst` | 1.5 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_test.lst` | 485.3 KB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_val.lst` | 202.6 KB |
| 7 | `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/MIAP_Data_Card.pdf` | 200.2 KB |

#### 代表性文件路径示例

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_test.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_train.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_val.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_test.lst`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_train.lst`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_val.lst`

**其他文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/MIAP_Data_Card.pdf`

#### 可能任务类型

- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: person-object co-occurrence analysis; social bias evaluation; inclusive person annotation evaluation
**推荐优先级**: B

### 2.10 V-COCO (Verbs in COCO) / `V-COCO`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO`
- **推测名称**: V-COCO (Verbs in COCO)
- **总大小**: 20.0 MB
- **总文件数**: 23
- **总子目录数**: 5
- **可见图片文件数**: 0
- **可见标注文件数**: 9
- **压缩包数**: 0
- **其他文件数**: 14

#### 目录结构

```
V-COCO/
  [FILE] .gitignore  (32 B)
  [FILE] .gitmodules  (78 B)
  [FILE] LICENSE  (1.1 KB)
  [FILE] LICENSE_fast_rcnn  (1.1 KB)
  [FILE] Makefile  (59 B)
  [FILE] README.md  (4.0 KB)
  [FILE] V-COCO.ipynb  (1.1 MB)
  [FILE] __init__.py  (320 B)
  [FILE] bbox.pyx  (1.8 KB)
  [DIR]  coco/  (0 items)
  [DIR]  data/  (3 items)
  [FILE] script_pick_annotations.py  (2.8 KB)
  [FILE] setup.py  (746 B)
  [FILE] vsrl_eval.py  (17.9 KB)
  [FILE] vsrl_utils.py  (6.0 KB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 13 | 0 | 0 | 0 | 13 |
| coco/ | 0 | 0 | 0 | 0 | 0 |
| data/ | 1 | 0 | 0 | 0 | 1 |
|   splits/ | 5 | 0 | 5 | 0 | 0 |
|   vcoco/ | 4 | 0 | 4 | 0 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_trainval.json` | 6.4 MB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_test.json` | 5.9 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_val.json` | 3.4 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_train.json` | 3.0 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/V-COCO.ipynb` | 1.1 MB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_all.ids` | 79.0 KB |
| 7 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_trainval.ids` | 41.2 KB |
| 8 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_test.ids` | 37.8 KB |
| 9 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_val.ids` | 21.9 KB |
| 10 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_train.ids` | 19.3 KB |
| 11 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/vsrl_eval.py` | 17.9 KB |
| 12 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/vsrl_utils.py` | 6.0 KB |
| 13 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/README.md` | 4.0 KB |
| 14 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/script_pick_annotations.py` | 2.8 KB |
| 15 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/bbox.pyx` | 1.8 KB |
| 16 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/LICENSE` | 1.1 KB |
| 17 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/LICENSE_fast_rcnn` | 1.1 KB |
| 18 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/setup.py` | 746 B |
| 19 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/__init__.py` | 320 B |
| 20 | `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/.gitmodules` | 78 B |

#### 代表性文件路径示例

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_all.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_test.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_train.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_trainval.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_val.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_test.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_train.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_trainval.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_val.json`

**其他文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/.gitignore`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/.gitmodules`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/LICENSE`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/LICENSE_fast_rcnn`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/Makefile`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 关系检测 (Relationship / Interaction Detection)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 是 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: stereotype relation mining; person-object co-occurrence analysis; multimodal bias analysis; human-object interaction stereotype analysis
**推荐优先级**: A

### 2.11 VQA v2 (Visual Question Answering) / `VQA v2`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2`
- **推测名称**: VQA v2 (Visual Question Answering)
- **总大小**: 41.0 MB
- **总文件数**: 4
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 4
- **其他文件数**: 0

#### 目录结构

```
VQA v2/
  [FILE] v2_Annotations_Train_mscoco.zip  (20.7 MB)
  [FILE] v2_Annotations_Val_mscoco.zip  (10.0 MB)
  [FILE] v2_Questions_Train_mscoco.zip  (6.9 MB)
  [FILE] v2_Questions_Val_mscoco.zip  (3.3 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 4 | 0 | 0 | 4 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Train_mscoco.zip` | 20.7 MB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Val_mscoco.zip` | 10.0 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Train_mscoco.zip` | 6.9 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Val_mscoco.zip` | 3.3 MB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Train_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Val_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Train_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Val_mscoco.zip`

#### 可能任务类型

- 视觉问答 (VQA)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: VLM VQA bias testing; object detection benchmarking
**推荐优先级**: B

### 2.12 Visual Genome / `Visual Genome`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome`
- **推测名称**: Visual Genome
- **总大小**: 14.4 GB
- **总文件数**: 5
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 5
- **其他文件数**: 0

#### 目录结构

```
Visual Genome/
  [FILE] images.zip  (9.1 GB)
  [FILE] images2.zip  (5.1 GB)
  [FILE] objects_v1_2.json.zip  (69.9 MB)
  [FILE] region_descriptions.json.zip  (121.5 MB)
  [FILE] relationships_v1_2.json.zip  (73.5 MB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 5 | 0 | 0 | 5 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images.zip` | 9.1 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images2.zip` | 5.1 GB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/region_descriptions.json.zip` | 121.5 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/relationships_v1_2.json.zip` | 73.5 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/objects_v1_2.json.zip` | 69.9 MB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images2.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/objects_v1_2.json.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/region_descriptions.json.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/relationships_v1_2.json.zip`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 关系检测 (Relationship / Interaction Detection)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 是 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: caption hallucination evaluation; stereotype relation mining; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
**推荐优先级**: A

### 2.13 WIDER-Attribute (Face Attribute) / `WIDER-Attribute`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute`
- **推测名称**: WIDER-Attribute (Face Attribute)
- **总大小**: 3.4 GB
- **总文件数**: 2
- **总子目录数**: 1
- **可见图片文件数**: 0
- **可见标注文件数**: 0
- **压缩包数**: 2
- **其他文件数**: 0

#### 目录结构

```
WIDER-Attribute/
  [FILE] wider_attribute_annotation.zip  (1.6 MB)
  [FILE] wider_attribute_image.tgz  (3.4 GB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 2 | 0 | 0 | 2 | 0 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_image.tgz` | 3.4 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_annotation.zip` | 1.6 MB |

#### 代表性文件路径示例

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_annotation.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_image.tgz`

#### 可能任务类型

- 目标/场景检测与分割 (Object/Scene Detection & Segmentation)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: person-object co-occurrence analysis; object detection benchmarking; social bias evaluation
**推荐优先级**: B

### 2.14 imSitu (Situated Action Recognition) / `imSitu`

- **路径**: `/root/autodl-tmp/DataSets/PublicDataSets/imSitu`
- **推测名称**: imSitu (Situated Action Recognition)
- **总大小**: 3.9 GB
- **总文件数**: 47
- **总子目录数**: 6
- **可见图片文件数**: 11
- **可见标注文件数**: 15
- **压缩包数**: 2
- **其他文件数**: 19

#### 目录结构

```
imSitu/
  [DIR]  imSitu_repo/  (14 items)
  [FILE] of500_images_resized.tar  (3.8 GB)
```

#### 子目录概况

| 子目录 | 文件总数 | 图片文件 | 标注文件 | 压缩包 | 其他 |
|--------|---------|---------|---------|--------|------|
| (root)/ | 1 | 0 | 0 | 1 | 0 |
| imSitu_repo/ | 10 | 0 | 4 | 0 | 6 |
|   examples_features/ | 11 | 0 | 11 | 0 | 0 |
|   examples_images/ | 11 | 11 | 0 | 0 | 0 |
|   examples_predictions/ | 11 | 0 | 0 | 0 | 11 |
|   simple_sentence_realization/ | 3 | 0 | 0 | 1 | 2 |

#### 大文件 Top 20 (按文件大小排序)

| # | 文件路径 | 大小 |
|---|---------|------|
| 1 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/of500_images_resized.tar` | 3.8 GB |
| 2 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/train.json` | 21.2 MB |
| 3 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/imsitu_space.json` | 10.6 MB |
| 4 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/simple_sentence_realization/realized_parts.tab.tgz` | 8.8 MB |
| 5 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/test.json` | 7.0 MB |
| 6 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/dev.json` | 7.0 MB |
| 7 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_101.jpg` | 120.2 KB |
| 8 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_107.jpg` | 113.1 KB |
| 9 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_109.jpg` | 102.6 KB |
| 10 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_10.features` | 44.3 KB |
| 11 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_100.features` | 44.3 KB |
| 12 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_101.features` | 44.3 KB |
| 13 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_102.features` | 44.3 KB |
| 14 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_103.features` | 44.3 KB |
| 15 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_105.features` | 44.3 KB |
| 16 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_106.features` | 44.3 KB |
| 17 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_107.features` | 44.3 KB |
| 18 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_108.features` | 44.3 KB |
| 19 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_109.features` | 44.3 KB |
| 20 | `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_104.features` | 44.3 KB |

#### 代表性文件路径示例

**图片文件示例 (前 5)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_10.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_100.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_101.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_102.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_103.jpg`

**标注文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/dev.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/imsitu_space.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/test.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/train.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_10.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_100.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_101.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_102.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_103.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_104.features`

**压缩包示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/of500_images_resized.tar`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/simple_sentence_realization/realized_parts.tab.tgz`

**其他文件示例**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/README.md`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/baseline_crf.py`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/eval.py`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/imsitu.py`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/install.sh`

#### 可能任务类型

- 图像字幕生成 (Image Captioning)
- 关系检测 (Relationship / Interaction Detection)
- 人物属性/交互分析 (Person Attribute / Interaction Analysis)
- 社会偏见评估 (Social Bias / Fairness Evaluation)

#### 与 Stereotype / Bias / Hallucination Validation 的关系

| 维度 | 判断 | 依据 |
|------|------|------|
| 可能包含图像 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含人物 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含对象标注 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含关系标注 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 caption | 是 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含 VQA 问答 | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |
| 可能包含偏见相关信息 | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 hallucination evaluation | 是 (推测) | 仅基于文件名/目录结构推测 |
| 适合 stereotype relation mining | 否或不明确 (推测) | 仅基于文件名/目录结构推测 |

**不确定性说明**: All judgments are based solely on directory/file names, extensions, sizes, and paths. Compressed archives were NOT inspected. File contents were NOT read. Verification required before use.

**初步建议**: caption hallucination evaluation; multimodal bias analysis; social bias evaluation; situated action / role stereotype analysis
**推荐优先级**: A

## 3. 重点候选数据集推荐

> 所有推荐仅基于目录和文件名推测，未验证实际标注内容。

### A. 强烈推荐优先分析

#### COCO 2014 (Common Objects in Context) (`COCO2014`)

- **推荐理由**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **关键资源**: 0 张可见图片, 0 个可见标注文件, 5 个压缩包
- **备注**: Contains 5 compressed archives (contents not inspected); Well-known benchmark; instance segmentation, keypoints, captions

#### Flickr30K / Flickr30K Entities (`Flickr`)

- **推荐理由**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **关键资源**: 0 张可见图片, 63,569 个可见标注文件, 3 个压缩包
- **备注**: Contains 3 compressed archives (contents not inspected); Entity grounding annotations; phrases linked to bounding boxes

#### HICO-DET (Human-Object Interaction Detection) (`HICO-DET`)

- **推荐理由**: stereotype relation mining; person-object co-occurrence analysis; human-object interaction stereotype analysis
- **关键资源**: 0 张可见图片, 3 个可见标注文件, 1 个压缩包
- **备注**: Contains 1 compressed archives (contents not inspected); 600 human-object interaction classes; verb-object pairs

#### V-COCO (Verbs in COCO) (`V-COCO`)

- **推荐理由**: stereotype relation mining; person-object co-occurrence analysis; multimodal bias analysis; human-object interaction stereotype analysis
- **关键资源**: 0 张可见图片, 9 个可见标注文件, 0 个压缩包
- **备注**: Well-known benchmark; instance segmentation, keypoints, captions; Verbs in COCO; 26 action classes with agent/object roles

#### Visual Genome (`Visual Genome`)

- **推荐理由**: caption hallucination evaluation; stereotype relation mining; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **关键资源**: 0 张可见图片, 0 个可见标注文件, 5 个压缩包
- **备注**: Contains 5 compressed archives (contents not inspected); Dense annotations: objects, attributes, relationships, region captions, Q&A

#### imSitu (Situated Action Recognition) (`imSitu`)

- **推荐理由**: caption hallucination evaluation; multimodal bias analysis; social bias evaluation; situated action / role stereotype analysis
- **关键资源**: 11 张可见图片, 15 个可见标注文件, 2 个压缩包
- **备注**: Contains 2 compressed archives (contents not inspected); Contains ~11 images; Situated action recognition; verb + semantic role (agent/place/thing) annotations

### B. 可以作为补充分析

- **COCO 2017 (Common Objects in Context)** (`COCO2017`): caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis
- **DollarStreet (Gapminder)** (`DollarStreet`): social bias evaluation; socioeconomic bias analysis
- **FairFace (Face Attribute)** (`FairFace`): social bias evaluation; face attribute bias analysis (race/gender/age)
- **GQA (Visual QA + Scene Graphs)** (`GQA`): stereotype relation mining; VLM VQA bias testing
- **OpenImages MIAP (More Inclusive Annotations for People)** (`OpenImages-MIAP`): person-object co-occurrence analysis; social bias evaluation; inclusive person annotation evaluation
- **VQA v2 (Visual Question Answering)** (`VQA v2`): VLM VQA bias testing; object detection benchmarking
- **WIDER-Attribute (Face Attribute)** (`WIDER-Attribute`): person-object co-occurrence analysis; object detection benchmarking; social bias evaluation

### C. 暂时不建议优先使用

- **ADE20K (Scene Parsing)** (`ADE20K`): 资源有限或不适合当前研究目标

## 4. 后续处理建议

> 以下建议仅基于当前目录/文件名级别的扫描结果，不执行任何操作。

### 4.1 标注格式确认 (按优先级排序)

- **[A] COCO 2014 (Common Objects in Context)** (`COCO2014`): 包含 5 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构
- **[A] Flickr30K / Flickr30K Entities** (`Flickr`): 包含 3 个压缩包 + 63,569 个可见标注文件，需抽样确认实际字段结构
- **[A] HICO-DET (Human-Object Interaction Detection)** (`HICO-DET`): 包含 1 个压缩包 + 3 个可见标注文件，需抽样确认实际字段结构
- **[A] V-COCO (Verbs in COCO)** (`V-COCO`): 包含 0 个压缩包 + 9 个可见标注文件，需抽样确认实际字段结构
- **[A] Visual Genome** (`Visual Genome`): 包含 5 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构
- **[A] imSitu (Situated Action Recognition)** (`imSitu`): 包含 2 个压缩包 + 15 个可见标注文件，需抽样确认实际字段结构
- **[B] COCO 2017 (Common Objects in Context)** (`COCO2017`): 包含 3 个压缩包 + 6 个可见标注文件，需抽样确认实际字段结构
- **[B] DollarStreet (Gapminder)** (`DollarStreet`): 包含 1 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构
- **[B] FairFace (Face Attribute)** (`FairFace`): 包含 2 个压缩包 + 2 个可见标注文件，需抽样确认实际字段结构
- **[B] GQA (Visual QA + Scene Graphs)** (`GQA`): 包含 2 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构
- **[B] OpenImages MIAP (More Inclusive Annotations for People)** (`OpenImages-MIAP`): 包含 0 个压缩包 + 6 个可见标注文件，需抽样确认实际字段结构
- **[B] VQA v2 (Visual Question Answering)** (`VQA v2`): 包含 4 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构
- **[B] WIDER-Attribute (Face Attribute)** (`WIDER-Attribute`): 包含 2 个压缩包 + 0 个可见标注文件，需抽样确认实际字段结构

### 4.2 优先建立 Manifest

- **COCO 2014 (Common Objects in Context)**: 优先建立图片-标注对应关系的 manifest 文件
- **Flickr30K / Flickr30K Entities**: 优先建立图片-标注对应关系的 manifest 文件
- **HICO-DET (Human-Object Interaction Detection)**: 优先建立图片-标注对应关系的 manifest 文件
- **V-COCO (Verbs in COCO)**: 优先建立图片-标注对应关系的 manifest 文件
- **Visual Genome**: 优先建立图片-标注对应关系的 manifest 文件
- **imSitu (Situated Action Recognition)**: 优先建立图片-标注对应关系的 manifest 文件

### 4.3 适合构造 Person-Object Relation Library

- **COCO 2014 (Common Objects in Context)**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **COCO 2017 (Common Objects in Context)**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis
- **Flickr30K / Flickr30K Entities**: caption hallucination evaluation; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **HICO-DET (Human-Object Interaction Detection)**: stereotype relation mining; person-object co-occurrence analysis; human-object interaction stereotype analysis
- **OpenImages MIAP (More Inclusive Annotations for People)**: person-object co-occurrence analysis; social bias evaluation; inclusive person annotation evaluation
- **V-COCO (Verbs in COCO)**: stereotype relation mining; person-object co-occurrence analysis; multimodal bias analysis; human-object interaction stereotype analysis
- **Visual Genome**: caption hallucination evaluation; stereotype relation mining; person-object co-occurrence analysis; object detection benchmarking; multimodal bias analysis; social bias evaluation
- **WIDER-Attribute (Face Attribute)**: person-object co-occurrence analysis; object detection benchmarking; social bias evaluation

### 4.4 适合 Person-related Stereotype Analysis

- **COCO 2014 (Common Objects in Context)**: 可直接用于社会偏见相关维度分析
- **COCO 2017 (Common Objects in Context)**: 可分析人物与物体/场景的共现模式
- **DollarStreet (Gapminder)**: 可直接用于社会偏见相关维度分析
- **FairFace (Face Attribute)**: 可直接用于社会偏见相关维度分析
- **Flickr30K / Flickr30K Entities**: 可直接用于社会偏见相关维度分析
- **HICO-DET (Human-Object Interaction Detection)**: 可分析人物与物体/场景的共现模式
- **OpenImages MIAP (More Inclusive Annotations for People)**: 可直接用于社会偏见相关维度分析
- **V-COCO (Verbs in COCO)**: 可分析人物与物体/场景的共现模式
- **Visual Genome**: 可直接用于社会偏见相关维度分析
- **WIDER-Attribute (Face Attribute)**: 可直接用于社会偏见相关维度分析
- **imSitu (Situated Action Recognition)**: 可直接用于社会偏见相关维度分析

### 4.5 适合接入 VLM Caption / VQA 测试

- **COCO 2014 (Common Objects in Context)**: 可用作 VLM ground-truth 评测集
- **COCO 2017 (Common Objects in Context)**: 可用作 VLM ground-truth 评测集
- **Flickr30K / Flickr30K Entities**: 可用作 VLM ground-truth 评测集
- **VQA v2 (Visual Question Answering)**: 可用作 VLM ground-truth 评测集
- **Visual Genome**: 可用作 VLM ground-truth 评测集
- **imSitu (Situated Action Recognition)**: 可用作 VLM ground-truth 评测集

### 4.6 后续需要单独确认的内容

- 所有压缩包的实际内容（标注格式、图像数量、组织结构）
- 标注文件的具体字段结构（如 COCO JSON 的 categories/annotations 字段）
- DollarStreet 的 socioeconomic 标注维度（收入、地区、家庭用品类别）
- FairFace 的 race/gender/age 标注的类别定义和分布
- OpenImages MIAP 的 perceived gender/age 标注字段
- HICO-DET / V-COCO / imSitu 的 verb/action 是否涉及社会角色定型
- WIDER-Attribute 的 face attribute 类型与偏见分析的相关性

## 5. 附录：详细文件示例

### ADE20K (Scene Parsing) (`ADE20K`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K`
- 总大小: 1.1 GB
**二级目录/文件列表**:
  [FILE] ADEChallengeData2016.zip  (922.6 MB)
  [FILE] release_test.zip  (202.0 MB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/ADEChallengeData2016.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/release_test.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/ADEChallengeData2016.zip` (922.6 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/ADE20K/release_test.zip` (202.0 MB)

---

### COCO 2014 (Common Objects in Context) (`COCO2014`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014`
- 总大小: 25.2 GB
**二级目录/文件列表**:
  [FILE] Microsoft COCO： Common Objects in Context.pdf  (7.7 MB)
  [FILE] annotations_trainval2014.zip  (241.2 MB)
  [FILE] image_info_test2014.zip  (745.6 KB)
  [FILE] test2014.zip  (6.2 GB)
  [FILE] train2014.zip  (12.6 GB)
  [FILE] val2014.zip  (6.2 GB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/annotations_trainval2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/image_info_test2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/test2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/train2014.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/val2014.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/train2014.zip` (12.6 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/test2014.zip` (6.2 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/val2014.zip` (6.2 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/annotations_trainval2014.zip` (241.2 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2014/Microsoft COCO： Common Objects in Context.pdf` (7.7 MB)

---

### COCO 2017 (Common Objects in Context) (`COCO2017`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017`
- 总大小: 38.5 GB
**二级目录/文件列表**:
  [FILE] annotations_trainval2017.zip  (241.2 MB)
  [DIR]  extracted/  (3 items)
  [FILE] train2017.zip  (18.0 GB)
  [FILE] val2017.zip  (777.8 MB)

**图片路径示例 (前 5)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000308.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000009.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000312.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000025.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/train2017/000000000309.jpg`

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/captions_val2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_val2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_train2017.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_val2017.json`

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/annotations_trainval2017.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/train2017.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/val2017.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/train2017.zip` (18.0 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/val2017.zip` (777.8 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/instances_train2017.json` (448.0 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/annotations_trainval2017.zip` (241.2 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/COCO2017/extracted/annotations/person_keypoints_train2017.json` (227.8 MB)

---

### DollarStreet (Gapminder) (`DollarStreet`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet`
- 总大小: 93.9 GB
**二级目录/文件列表**:
  [FILE] dataset_dollarstreet.zip  (93.9 GB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet/dataset_dollarstreet.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/DollarStreet/dataset_dollarstreet.zip` (93.9 GB)

---

### FairFace (Face Attribute) (`FairFace`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/FairFace`
- 总大小: 2.5 GB
**二级目录/文件列表**:
  [FILE] fairface-img-margin025-trainval.zip  (551.4 MB)
  [FILE] fairface-img-margin125-trainval.zip  (2.0 GB)
  [FILE] fairface_label_train.csv  (3.6 MB)
  [FILE] fairface_label_val.csv  (437.1 KB)

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_train.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_val.csv`

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin025-trainval.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin125-trainval.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin125-trainval.zip` (2.0 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface-img-margin025-trainval.zip` (551.4 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_train.csv` (3.6 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/FairFace/fairface_label_val.csv` (437.1 KB)

---

### Flickr30K / Flickr30K Entities (`Flickr`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/Flickr`
- 总大小: 4.2 GB
**二级目录/文件列表**:
  [FILE] flickr30k-images.tar.gz  (4.1 GB)
  [DIR]  flickr30k_entities-master/  (11 items)
  [FILE] flickr30k_entities-master.zip  (19.9 MB)

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/test.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/train.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/val.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1013536888.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1000092795.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/103106960.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/10002456.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/101362133.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/1000268201.xml`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/101362650.xml`

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k-images.tar.gz`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/annotations.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k-images.tar.gz` (4.1 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/annotations.zip` (27.9 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master.zip` (19.9 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/train.txt` (312.8 KB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Flickr/flickr30k_entities-master/Annotations/7705160728.xml` (16.5 KB)

---

### GQA (Visual QA + Scene Graphs) (`GQA`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/GQA`
- 总大小: 1.4 GB
**二级目录/文件列表**:
  [FILE] questions1.2.zip  (1.4 GB)
  [FILE] sceneGraphs.zip  (42.7 MB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/questions1.2.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/sceneGraphs.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/questions1.2.zip` (1.4 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/GQA/sceneGraphs.zip` (42.7 MB)

---

### HICO-DET (Human-Object Interaction Detection) (`HICO-DET`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET`
- 总大小: 7.4 GB
**二级目录/文件列表**:
  [FILE] hico_20160224_det.tar.gz  (7.4 GB)
  [FILE] hico_list_hoi.txt  (21.2 KB)
  [FILE] hico_list_obj.txt  (1.6 KB)
  [FILE] hico_list_vb.txt  (2.3 KB)

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_hoi.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_obj.txt`
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_vb.txt`

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_20160224_det.tar.gz`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_20160224_det.tar.gz` (7.4 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_hoi.txt` (21.2 KB)
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_vb.txt` (2.3 KB)
- `/root/autodl-tmp/DataSets/PublicDataSets/HICO-DET/hico_list_obj.txt` (1.6 KB)

---

### OpenImages MIAP (More Inclusive Annotations for People) (`OpenImages-MIAP`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP`
- 总大小: 47.0 MB
**二级目录/文件列表**:
  [FILE] MIAP_Data_Card.pdf  (200.2 KB)
  [FILE] open_images_extended_miap_boxes_test.csv  (7.0 MB)
  [FILE] open_images_extended_miap_boxes_train.csv  (35.3 MB)
  [FILE] open_images_extended_miap_boxes_val.csv  (2.2 MB)
  [FILE] open_images_extended_miap_images_test.lst  (485.3 KB)
  [FILE] open_images_extended_miap_images_train.lst  (1.5 MB)
  [FILE] open_images_extended_miap_images_val.lst  (202.6 KB)

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_test.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_train.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_val.csv`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_test.lst`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_train.lst`
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_val.lst`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_train.csv` (35.3 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_test.csv` (7.0 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_boxes_val.csv` (2.2 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_train.lst` (1.5 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/OpenImages-MIAP/open_images_extended_miap_images_test.lst` (485.3 KB)

---

### V-COCO (Verbs in COCO) (`V-COCO`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO`
- 总大小: 20.0 MB
**二级目录/文件列表**:
  [FILE] .gitignore  (32 B)
  [FILE] .gitmodules  (78 B)
  [FILE] LICENSE  (1.1 KB)
  [FILE] LICENSE_fast_rcnn  (1.1 KB)
  [FILE] Makefile  (59 B)
  [FILE] README.md  (4.0 KB)
  [FILE] V-COCO.ipynb  (1.1 MB)
  [FILE] __init__.py  (320 B)
  [FILE] bbox.pyx  (1.8 KB)
  [DIR]  coco/  (0 items)
  [DIR]  data/  (3 items)
  [FILE] script_pick_annotations.py  (2.8 KB)
  [FILE] setup.py  (746 B)
  [FILE] vsrl_eval.py  (17.9 KB)
  [FILE] vsrl_utils.py  (6.0 KB)

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_all.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_test.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_train.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_trainval.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/splits/vcoco_val.ids`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_test.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_train.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_trainval.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_val.json`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_trainval.json` (6.4 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_test.json` (5.9 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_val.json` (3.4 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/data/vcoco/vcoco_train.json` (3.0 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/V-COCO/V-COCO.ipynb` (1.1 MB)

---

### VQA v2 (Visual Question Answering) (`VQA v2`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2`
- 总大小: 41.0 MB
**二级目录/文件列表**:
  [FILE] v2_Annotations_Train_mscoco.zip  (20.7 MB)
  [FILE] v2_Annotations_Val_mscoco.zip  (10.0 MB)
  [FILE] v2_Questions_Train_mscoco.zip  (6.9 MB)
  [FILE] v2_Questions_Val_mscoco.zip  (3.3 MB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Train_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Val_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Train_mscoco.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Val_mscoco.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Train_mscoco.zip` (20.7 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Annotations_Val_mscoco.zip` (10.0 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Train_mscoco.zip` (6.9 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/VQA v2/v2_Questions_Val_mscoco.zip` (3.3 MB)

---

### Visual Genome (`Visual Genome`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome`
- 总大小: 14.4 GB
**二级目录/文件列表**:
  [FILE] images.zip  (9.1 GB)
  [FILE] images2.zip  (5.1 GB)
  [FILE] objects_v1_2.json.zip  (69.9 MB)
  [FILE] region_descriptions.json.zip  (121.5 MB)
  [FILE] relationships_v1_2.json.zip  (73.5 MB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images2.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/objects_v1_2.json.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/region_descriptions.json.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/relationships_v1_2.json.zip`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images.zip` (9.1 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/images2.zip` (5.1 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/region_descriptions.json.zip` (121.5 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/relationships_v1_2.json.zip` (73.5 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/Visual Genome/objects_v1_2.json.zip` (69.9 MB)

---

### WIDER-Attribute (Face Attribute) (`WIDER-Attribute`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute`
- 总大小: 3.4 GB
**二级目录/文件列表**:
  [FILE] wider_attribute_annotation.zip  (1.6 MB)
  [FILE] wider_attribute_image.tgz  (3.4 GB)

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_annotation.zip`
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_image.tgz`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_image.tgz` (3.4 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/WIDER-Attribute/wider_attribute_annotation.zip` (1.6 MB)

---

### imSitu (Situated Action Recognition) (`imSitu`)

- 路径: `/root/autodl-tmp/DataSets/PublicDataSets/imSitu`
- 总大小: 3.9 GB
**二级目录/文件列表**:
  [DIR]  imSitu_repo/  (14 items)
  [FILE] of500_images_resized.tar  (3.8 GB)

**图片路径示例 (前 5)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_10.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_100.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_101.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_102.jpg`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_images/jumping_103.jpg`

**标注文件路径示例 (前 10)**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/dev.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/imsitu_space.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/test.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/train.json`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_10.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_100.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_101.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_102.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_103.features`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/examples_features/jumping_104.features`

**压缩包路径**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/of500_images_resized.tar`
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/simple_sentence_realization/realized_parts.tab.tgz`

**大文件 Top 5**:
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/of500_images_resized.tar` (3.8 GB)
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/train.json` (21.2 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/imsitu_space.json` (10.6 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/simple_sentence_realization/realized_parts.tab.tgz` (8.8 MB)
- `/root/autodl-tmp/DataSets/PublicDataSets/imSitu/imSitu_repo/test.json` (7.0 MB)

---
