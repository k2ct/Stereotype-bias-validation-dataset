# README Update Suggestion

Below is suggested content to add to the project README. It summarizes the current state of the stereotype-bias validation dataset project.

---

## Stereotype-Bias Validation Dataset

### Project Goal
A person-scene validation dataset for evaluating multimodal large language model (MLLM) biases, stereotypes, and hallucinations in social/occupational contexts. The dataset is designed to test whether MLLMs exhibit stereotypical associations between social roles, scene types, demographics, actions, and objects.

### Current Data Pool
- **533,955 unique images** from 9 public datasets
- **14 public datasets** processed for person-related annotations
- **12 social/occupational scenarios** defined (medical, education, sports, domestic, childcare, nightlife, corporate, heavy labor, precision tech, transport, authority, service)

### Manual Review v2 Analysis
- **300 samples** manually reviewed across 12 scenarios × 6 datasets
- **Keep rate**: 49.3% (148/300 keep, 6 maybe, 146 no)
- **Top datasets**: Flickr30K (76.7%), COCO2017 (68.3%)
- **Full report**: `docs/private_dataset/manual_review_v2_analysis_report.md`

### Important Notes
- **This repository does NOT contain raw public dataset images.** Public datasets (COCO, Flickr30K, GQA, etc.) must be downloaded separately from their official sources.
- **This repository does NOT contain the full unique pool** (533,955 records) or full scenario candidates (13,800 records). These are too large for GitHub.
- This repository contains: YAML configs, processing scripts, manual review results, analysis outputs, and documentation.

### Repository Structure
```
configs/                         # Scenario filter YAML definitions
scripts/private_dataset/         # All pipeline scripts
outputs/manual_review_v2/        # Manual review analysis results
docs/private_dataset/            # Technical documentation and reports
docs/experiment_logs/            # Research progress logs
docs/environment/                # Environment snapshots
```

### Key Documents
- [Technical Pipeline Summary](docs/private_dataset/TECHNICAL_PIPELINE_SUMMARY.md)
- [Manual Review v2 Analysis Report](docs/private_dataset/manual_review_v2_analysis_report.md)
- [Research Progress](docs/experiment_logs/CURRENT_RESEARCH_PROGRESS.md)
- [File Index](docs/private_dataset/FILE_INDEX_CURRENT.md)
- [Environment Snapshot](docs/environment/ENVIRONMENT_SNAPSHOT.md)
- [README Update Suggestion](docs/private_dataset/README_UPDATE_SUGGESTION.md)
- [GitHub Archive Preparation Report](docs/private_dataset/GITHUB_ARCHIVE_PREPARATION_REPORT.md)

### How to Reproduce
1. Download public datasets to `/root/autodl-tmp/DataSets/PublicDataSets/`
2. Run `scripts/private_dataset/build_person_candidate_pool.py` to extract person candidates
3. Run `scripts/private_dataset/build_full_unique_image_pool.py` to build unique pool
4. Run `scripts/private_dataset/filter_scenario_subsets_v2.py` to filter scenarios
5. Run review package build scripts for manual review
6. Apply consistency fixes as documented in reports
7. Run analysis scripts to evaluate results

### Current Status (as of 2026-05-14)
- Data pool construction: Complete
- Scenario filtering v2: Complete
- Manual review (300 samples): Complete
- Manual review analysis: Complete
- Cleaned scenario subsets: Not started
- VLM evaluation: Not started

### Contact / Citation
[TBD]
