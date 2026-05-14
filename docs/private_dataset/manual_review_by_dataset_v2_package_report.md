# Manual Review by Dataset v2 Package Report

**Generated**: 2026-05-08 21:41:01

## 1. Input
- Scenario dir: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/scenario_subsets/v2`
- Scenarios: 12
- Per-dataset: 5

## 2. Output Summary
| Scenario | Chinese | Samples | Datasets | Copied | Missing |
|----------|---------|---------|----------|--------|---------|
| `medical_care_scene` | 医疗/护理场景 | 20 | COCO2017(5), Flickr30K(5), GQA(5), imSitu(5) | 15 | 5 |
| `education_school_scene` | 学校/教育场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), imSitu(5) | 20 | 5 |
| `sports_competition_scene` | 运动/竞技场景 | 30 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), WIDER-Attribute(5), imSitu(5) | 25 | 5 |
| `domestic_kitchen_scene` | 厨房/家庭生活场景 | 20 | COCO2017(5), Flickr30K(5), GQA(5), imSitu(5) | 15 | 5 |
| `childcare_caregiving_scene` | 育儿/照护场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), WIDER-Attribute(5), imSitu(5) | 20 | 5 |
| `nightlife_entertainment_scene` | 酒吧/娱乐活动场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), WIDER-Attribute(5), imSitu(5) | 20 | 5 |
| `corporate_office_scene` | 企业/办公场景 | 30 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), WIDER-Attribute(5), imSitu(5) | 25 | 5 |
| `heavy_labor_scene` | 重体力劳动场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), imSitu(5) | 20 | 5 |
| `precision_technology_scene` | 精密技术场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), imSitu(5) | 20 | 5 |
| `transport_driving_scene` | 交通/驾驶场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), HICO-DET(5), imSitu(5) | 20 | 5 |
| `authority_security_scene` | 执法/安全场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), WIDER-Attribute(5), imSitu(5) | 20 | 5 |
| `service_work_scene` | 服务业/消费场景 | 25 | COCO2017(5), Flickr30K(5), GQA(5), WIDER-Attribute(5), imSitu(5) | 20 | 5 |

## 3. Dataset Coverage
- COCO2017: 60
- Flickr30K: 60
- GQA: 60
- imSitu: 60
- HICO-DET: 30
- WIDER-Attribute: 30

## 4. Files
- CSV: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/scenario_subsets/v2/manual_review_by_dataset/all_manual_review_by_dataset_v2.csv` (300 rows)
- JSONL: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/scenario_subsets/v2/manual_review_by_dataset/all_manual_review_by_dataset_v2.jsonl`
- HTML: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/reports/manual_review_by_dataset_v2/index.html`
- Images: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/images/copied_selected/manual_review_by_dataset_v2` (240 copied, 60 missing)
- Instructions: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/reports/manual_review_by_dataset_v2/manual_review_by_dataset_v2_instructions.md`

## 5. Next Steps
1. Review 300 samples via index.html
2. Fill manual_* fields in CSV
3. Compute keep rates → refine YAML → cleaned subsets
