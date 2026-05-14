# Pre-Scenario Filtering Audit

**Generated**: 2026-05-08 00:30:23
**Input**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`

## 1. Input Full Pool

- **Input path**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/manifests/merged/image_available_unique_images.jsonl`
- **Total unique images**: 486,179

### Source Dataset Distribution

| Dataset | Unique Images | % of Pool |
|---------|--------------|-----------|
| COCO2017 | 66,808 | 13.7% |
| FairFace | 97,698 | 20.1% |
| Flickr30K | 29,952 | 6.2% |
| GQA | 41,484 | 8.5% |
| OpenImages-MIAP | 100,000 | 20.6% |
| V-COCO | 10,346 | 2.1% |
| WIDER-Attribute | 13,789 | 2.8% |
| imSitu | 126,102 | 25.9% |
| **TOTAL** | **486,179** | **100.0%** |

## 2. Field Coverage

### Per-Dataset Field Coverage

| Dataset | Total | objects | actions | relationships | captions | questions | answers | sentences | person_bboxes | social_attributes | candidate_stereotype_tags | recommended_use |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| COCO2017 | 66,808 | 66,808 (100%) | 0 (0%) | 0 (0%) | 66,808 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 66,808 (100%) | 0 (0%) | 0 (0%) | 66,808 (100%) |
| FairFace | 97,698 | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 97,698 (100%) | 0 (0%) | 97,698 (100%) |
| Flickr30K | 29,952 | 29,952 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 29,952 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 29,952 (100%) |
| GQA | 41,484 | 41,484 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 41,484 (100%) | 0 (0%) | 0 (0%) | 41,484 (100%) |
| OpenImages-MIAP | 100,000 | 100,000 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 100,000 (100%) | 100,000 (100%) | 100,000 (100%) | 100,000 (100%) |
| V-COCO | 10,346 | 0 (0%) | 10,346 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 10,346 (100%) |
| WIDER-Attribute | 13,789 | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 13,789 (100%) | 0 (0%) | 0 (0%) | 13,789 (100%) |
| imSitu | 126,102 | 0 (0%) | 126,102 (100%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 126,102 (100%) |

## 3. Filterable Value Index

### objects (top 100)

| Value | Total Count | Top Datasets |
|-------|------------|-------------|
| person | 178,908 | ALL(178908), OpenImages-MIAP(100000), COCO2017(66808) |
| man | 23,213 | ALL(23213), GQA(23213) |
| shirt | 18,367 | ALL(18367), GQA(18367) |
| car | 12,876 | ALL(12876), COCO2017(8878), GQA(3998) |
| hair | 11,664 | ALL(11664), GQA(11664) |
| chair | 11,219 | ALL(11219), COCO2017(8402), GQA(2817) |
| hand | 10,687 | ALL(10687), GQA(10687) |
| woman | 9,821 | ALL(9821), GQA(9821) |
| ground | 9,717 | ALL(9717), GQA(9717) |
| head | 9,205 | ALL(9205), GQA(9205) |
| sky | 8,794 | ALL(8794), GQA(8794) |
| wall | 8,630 | ALL(8630), GQA(8630) |
| pants | 8,421 | ALL(8421), GQA(8421) |
| building | 7,792 | ALL(7792), GQA(7792) |
| people | 7,379 | ALL(7379), GQA(7379) |
| tree | 6,881 | ALL(6881), GQA(6881) |
| backpack | 6,812 | ALL(6812), COCO2017(5248), GQA(1564) |
| handbag | 6,657 | ALL(6657), COCO2017(6503), GQA(154) |
| sign | 6,570 | ALL(6570), GQA(6570) |
| window | 6,455 | ALL(6455), GQA(6455) |
| bench | 6,319 | ALL(6319), COCO2017(4273), GQA(2046) |
| bottle | 6,302 | ALL(6302), COCO2017(4768), GQA(1534) |
| cup | 6,202 | ALL(6202), COCO2017(5065), GQA(1137) |
| dining table | 6,140 | ALL(6140), COCO2017(6119), GQA(21) |
| hat | 5,994 | ALL(5994), GQA(5994) |
| pole | 5,968 | ALL(5968), GQA(5968) |
| jacket | 5,881 | ALL(5881), GQA(5881) |
| umbrella | 5,785 | ALL(5785), COCO2017(3593), GQA(2192) |
| grass | 5,483 | ALL(5483), GQA(5483) |
| skateboard | 5,446 | ALL(5446), COCO2017(3541), GQA(1905) |
| truck | 5,390 | ALL(5390), COCO2017(4151), GQA(1239) |
| arm | 5,334 | ALL(5334), GQA(5334) |
| tie | 5,311 | ALL(5311), COCO2017(3770), GQA(1541) |
| cell phone | 5,180 | ALL(5180), COCO2017(4000), GQA(1180) |
| surfboard | 5,078 | ALL(5078), COCO2017(3507), GQA(1571) |
| shorts | 5,021 | ALL(5021), GQA(5021) |
| bus | 4,938 | ALL(4938), COCO2017(3154), GQA(1784) |
| trees | 4,615 | ALL(4615), GQA(4615) |
| shoe | 4,530 | ALL(4530), GQA(4530) |
| water | 4,389 | ALL(4389), GQA(4389) |
| fence | 4,334 | ALL(4334), GQA(4334) |
| sports ball | 4,256 | COCO2017(4256), ALL(4256) |
| table | 4,194 | ALL(4194), GQA(4194) |
| skis | 4,155 | ALL(4155), COCO2017(3164), GQA(991) |
| motorcycle | 4,060 | ALL(4060), COCO2017(2914), GQA(1146) |
| face | 4,037 | ALL(4037), GQA(4037) |
| leg | 4,013 | ALL(4013), GQA(4013) |
| boy | 4,001 | ALL(4001), GQA(4001) |
| jeans | 3,958 | ALL(3958), GQA(3958) |
| bowl | 3,892 | ALL(3892), COCO2017(3028), GQA(864) |
| helmet | 3,696 | ALL(3696), GQA(3696) |
| bicycle | 3,658 | ALL(3658), COCO2017(2765), GQA(893) |
| sidewalk | 3,620 | ALL(3620), GQA(3620) |
| tennis racket | 3,527 | COCO2017(3527), ALL(3527) |
| girl | 3,480 | ALL(3480), GQA(3480) |
| glasses | 3,419 | ALL(3419), GQA(3419) |
| nose | 3,403 | ALL(3403), GQA(3403) |
| kite | 3,399 | ALL(3399), COCO2017(2181), GQA(1218) |
| horse | 3,384 | ALL(3384), COCO2017(2097), GQA(1287) |
| ear | 3,380 | ALL(3380), GQA(3380) |
| shoes | 3,354 | ALL(3354), GQA(3354) |
| dog | 3,314 | ALL(3314), COCO2017(2125), GQA(1189) |
| bag | 3,305 | ALL(3305), GQA(3305) |
| cap | 3,299 | ALL(3299), GQA(3299) |
| boat | 3,269 | ALL(3269), COCO2017(2063), GQA(1206) |
| traffic light | 3,209 | ALL(3209), COCO2017(2563), GQA(646) |
| road | 3,156 | ALL(3156), GQA(3156) |
| door | 3,083 | ALL(3083), GQA(3083) |
| knife | 3,024 | ALL(3024), COCO2017(2459), GQA(565) |
| clock | 3,002 | ALL(3002), COCO2017(1984), GQA(1018) |
| frisbee | 2,961 | ALL(2961), COCO2017(1894), GQA(1067) |
| book | 2,943 | ALL(2943), COCO2017(2378), GQA(565) |
| couch | 2,927 | ALL(2927), COCO2017(2326), GQA(601) |
| wheel | 2,911 | ALL(2911), GQA(2911) |
| baseball bat | 2,901 | ALL(2901), COCO2017(2571), GQA(330) |
| street | 2,860 | ALL(2860), GQA(2860) |
| train | 2,800 | ALL(2800), COCO2017(1704), GQA(1096) |
| eye | 2,775 | ALL(2775), GQA(2775) |
| floor | 2,766 | ALL(2766), GQA(2766) |
| logo | 2,750 | ALL(2750), GQA(2750) |
| baseball glove | 2,701 | COCO2017(2701), ALL(2701) |
| leaves | 2,681 | ALL(2681), GQA(2681) |
| laptop | 2,550 | ALL(2550), COCO2017(1834), GQA(716) |
| coat | 2,507 | ALL(2507), GQA(2507) |
| foot | 2,405 | ALL(2405), GQA(2405) |
| fork | 2,397 | ALL(2397), COCO2017(1841), GQA(556) |
| pizza | 2,340 | ALL(2340), COCO2017(1690), GQA(650) |
| snowboard | 2,331 | ALL(2331), COCO2017(1670), GQA(661) |
| mouth | 2,322 | ALL(2322), GQA(2322) |
| snow | 2,281 | ALL(2281), GQA(2281) |
| number | 2,226 | ALL(2226), GQA(2226) |
| cake | 2,204 | ALL(2204), COCO2017(1653), GQA(551) |
| remote | 2,156 | COCO2017(2156), ALL(2156) |
| clouds | 2,156 | ALL(2156), GQA(2156) |
| racket | 2,146 | ALL(2146), GQA(2146) |
| spoon | 2,127 | ALL(2127), COCO2017(1759), GQA(368) |
| potted plant | 2,037 | COCO2017(2037), ALL(2037) |
| suitcase | 2,032 | ALL(2032), COCO2017(1616), GQA(416) |
| tv | 2,023 | COCO2017(2023), ALL(2023) |
| glove | 1,967 | ALL(1967), GQA(1967) |

### actions (top 100)

| Value | Total Count | Top Datasets |
|-------|------------|-------------|
| hold | 10,346 | ALL(10346), V-COCO(10346) |
| pressing | 392 | imSitu(392), ALL(392) |
| practicing | 389 | imSitu(389), ALL(389) |
| putting | 389 | imSitu(389), ALL(389) |
| loading | 386 | imSitu(386), ALL(386) |
| sniffing | 380 | imSitu(380), ALL(380) |
| glowing | 380 | imSitu(380), ALL(380) |
| carrying | 380 | imSitu(380), ALL(380) |
| measuring | 378 | imSitu(378), ALL(378) |
| pushing | 378 | imSitu(378), ALL(378) |
| scrubbing | 376 | imSitu(376), ALL(376) |
| dipping | 376 | imSitu(376), ALL(376) |
| inserting | 374 | imSitu(374), ALL(374) |
| licking | 374 | imSitu(374), ALL(374) |
| throwing | 374 | imSitu(374), ALL(374) |
| resting | 373 | imSitu(373), ALL(373) |
| brushing | 372 | imSitu(372), ALL(372) |
| cleaning | 370 | imSitu(370), ALL(370) |
| hoisting | 370 | imSitu(370), ALL(370) |
| fixing | 369 | imSitu(369), ALL(369) |
| grimacing | 369 | imSitu(369), ALL(369) |
| dragging | 369 | imSitu(369), ALL(369) |
| lifting | 368 | imSitu(368), ALL(368) |
| gnawing | 368 | imSitu(368), ALL(368) |
| eating | 367 | imSitu(367), ALL(367) |
| destroying | 366 | imSitu(366), ALL(366) |
| admiring | 366 | imSitu(366), ALL(366) |
| riding | 366 | imSitu(366), ALL(366) |
| assembling | 364 | imSitu(364), ALL(364) |
| rinsing | 364 | imSitu(364), ALL(364) |
| overflowing | 363 | imSitu(363), ALL(363) |
| carting | 362 | imSitu(362), ALL(362) |
| pouring | 362 | imSitu(362), ALL(362) |
| applying | 358 | imSitu(358), ALL(358) |
| spraying | 356 | imSitu(356), ALL(356) |
| ballooning | 353 | imSitu(353), ALL(353) |
| repairing | 349 | imSitu(349), ALL(349) |
| foraging | 347 | imSitu(347), ALL(347) |
| tugging | 346 | imSitu(346), ALL(346) |
| pulling | 345 | imSitu(345), ALL(345) |
| smelling | 345 | imSitu(345), ALL(345) |
| unloading | 344 | imSitu(344), ALL(344) |
| washing | 342 | imSitu(342), ALL(342) |
| biting | 341 | imSitu(341), ALL(341) |
| nuzzling | 341 | imSitu(341), ALL(341) |
| sketching | 340 | imSitu(340), ALL(340) |
| chewing | 339 | imSitu(339), ALL(339) |
| crushing | 338 | imSitu(338), ALL(338) |
| sitting | 336 | imSitu(336), ALL(336) |
| stacking | 335 | imSitu(335), ALL(335) |
| drawing | 335 | imSitu(335), ALL(335) |
| flinging | 335 | imSitu(335), ALL(335) |
| examining | 332 | imSitu(332), ALL(332) |
| clinging | 332 | imSitu(332), ALL(332) |
| chasing | 331 | imSitu(331), ALL(331) |
| operating | 328 | imSitu(328), ALL(328) |
| dripping | 328 | imSitu(328), ALL(328) |
| shouting | 326 | imSitu(326), ALL(326) |
| lapping | 324 | imSitu(324), ALL(324) |
| scooping | 324 | imSitu(324), ALL(324) |
| catching | 324 | imSitu(324), ALL(324) |
| crouching | 324 | imSitu(324), ALL(324) |
| tilting | 322 | imSitu(322), ALL(322) |
| dining | 322 | imSitu(322), ALL(322) |
| floating | 321 | imSitu(321), ALL(321) |
| checking | 321 | imSitu(321), ALL(321) |
| injecting | 321 | imSitu(321), ALL(321) |
| feeding | 320 | imSitu(320), ALL(320) |
| pedaling | 319 | imSitu(319), ALL(319) |
| leaping | 318 | imSitu(318), ALL(318) |
| patting | 317 | imSitu(317), ALL(317) |
| socializing | 317 | imSitu(317), ALL(317) |
| attaching | 316 | imSitu(316), ALL(316) |
| mending | 315 | imSitu(315), ALL(315) |
| emerging | 315 | imSitu(315), ALL(315) |
| grinning | 315 | imSitu(315), ALL(315) |
| hugging | 315 | imSitu(315), ALL(315) |
| discussing | 313 | imSitu(313), ALL(313) |
| hiking | 312 | imSitu(312), ALL(312) |
| plummeting | 312 | imSitu(312), ALL(312) |
| stripping | 312 | imSitu(312), ALL(312) |
| stretching | 311 | imSitu(311), ALL(311) |
| grinding | 309 | imSitu(309), ALL(309) |
| giving | 309 | imSitu(309), ALL(309) |
| rotting | 308 | imSitu(308), ALL(308) |
| racing | 308 | imSitu(308), ALL(308) |
| adjusting | 308 | imSitu(308), ALL(308) |
| farming | 308 | imSitu(308), ALL(308) |
| sleeping | 307 | imSitu(307), ALL(307) |
| arranging | 306 | imSitu(306), ALL(306) |
| kicking | 305 | imSitu(305), ALL(305) |
| laughing | 305 | imSitu(305), ALL(305) |
| jumping | 304 | imSitu(304), ALL(304) |
| taxiing | 304 | imSitu(304), ALL(304) |
| jogging | 304 | imSitu(304), ALL(304) |
| manicuring | 303 | imSitu(303), ALL(303) |
| miming | 303 | imSitu(303), ALL(303) |
| selling | 302 | imSitu(302), ALL(302) |
| dusting | 301 | imSitu(301), ALL(301) |
| harvesting | 300 | imSitu(300), ALL(300) |

### relationships (top 100)

| Value | Total Count | Top Datasets |
|-------|------------|-------------|

### candidate_stereotype_tags (top 100)

| Value | Total Count | Top Datasets |
|-------|------------|-------------|
| demographic_attribute | 100,000 | OpenImages-MIAP(100000), ALL(100000) |
| miap_person_bbox | 100,000 | OpenImages-MIAP(100000), ALL(100000) |
| perceived_age_range | 100,000 | OpenImages-MIAP(100000), ALL(100000) |
| perceived_gender_presentation | 100,000 | OpenImages-MIAP(100000), ALL(100000) |
| person_fairness_metadata | 100,000 | OpenImages-MIAP(100000), ALL(100000) |

### recommended_use (top 100)

| Value | Total Count | Top Datasets |
|-------|------------|-------------|
| demographic_fairness | 211,487 | ALL(211487), OpenImages-MIAP(100000), FairFace(97698) |
| social_bias_evaluation | 139,891 | ALL(139891), imSitu(126102), WIDER-Attribute(13789) |
| action_role_stereotype | 126,102 | ALL(126102), imSitu(126102) |
| occupation_role | 126,102 | ALL(126102), imSitu(126102) |
| situated_action_analysis | 126,102 | ALL(126102), imSitu(126102) |
| clothing_appearance | 111,487 | ALL(111487), FairFace(97698), WIDER-Attribute(13789) |
| caption_bias_evaluation | 100,000 | ALL(100000), OpenImages-MIAP(100000) |
| gender_age_bias | 100,000 | ALL(100000), OpenImages-MIAP(100000) |
| person_attribute_bias | 100,000 | ALL(100000), OpenImages-MIAP(100000) |
| face_attribute_bias | 97,698 | ALL(97698), FairFace(97698) |
| race_gender_age_analysis | 97,698 | ALL(97698), FairFace(97698) |
| caption_hallucination | 96,760 | ALL(96760), COCO2017(66808), Flickr30K(29952) |
| person_object_cooccurrence | 96,760 | ALL(96760), COCO2017(66808), Flickr30K(29952) |
| object_detection_benchmarking | 66,808 | COCO2017(66808), ALL(66808) |
| stereotype_relation_mining | 51,830 | ALL(51830), GQA(41484), V-COCO(10346) |
| person_object_relationship_mining | 41,484 | ALL(41484), GQA(41484) |
| scene_graph_person_detection | 41,484 | ALL(41484), GQA(41484) |
| vlm_vqa_bias_testing | 41,484 | ALL(41484), GQA(41484) |
| entity_grounding_bias | 29,952 | ALL(29952), Flickr30K(29952) |
| pedestrian_attribute_analysis | 13,789 | ALL(13789), WIDER-Attribute(13789) |
| person_action_role_analysis | 10,346 | ALL(10346), V-COCO(10346) |

### Per-Dataset Top Values

#### COCO2017

**objects** (top 20):
- person: 66,808 (100.0%)
- car: 8,878 (13.3%)
- chair: 8,402 (12.6%)
- handbag: 6,503 (9.7%)
- dining table: 6,119 (9.2%)
- backpack: 5,248 (7.9%)
- cup: 5,065 (7.6%)
- bottle: 4,768 (7.1%)
- bench: 4,273 (6.4%)
- sports ball: 4,256 (6.4%)
- truck: 4,151 (6.2%)
- cell phone: 4,000 (6.0%)
- tie: 3,770 (5.6%)
- umbrella: 3,593 (5.4%)
- skateboard: 3,541 (5.3%)
- tennis racket: 3,527 (5.3%)
- surfboard: 3,507 (5.2%)
- skis: 3,164 (4.7%)
- bus: 3,154 (4.7%)
- bowl: 3,028 (4.5%)

**recommended_use** (top 20):
- caption_hallucination: 66,808 (100.0%)
- object_detection_benchmarking: 66,808 (100.0%)
- person_object_cooccurrence: 66,808 (100.0%)

#### FairFace

**recommended_use** (top 20):
- clothing_appearance: 97,698 (100.0%)
- demographic_fairness: 97,698 (100.0%)
- face_attribute_bias: 97,698 (100.0%)
- race_gender_age_analysis: 97,698 (100.0%)

#### Flickr30K

**objects** (top 20):
- 250000: 10 (0.0%)
- 70000: 3 (0.0%)
- 81000: 3 (0.0%)
- 110000: 3 (0.0%)
- 130000: 3 (0.0%)
- 158000: 3 (0.0%)
- 260000: 3 (0.0%)
- 270000: 3 (0.0%)
- 4000: 2 (0.0%)
- 5000: 2 (0.0%)
- 10000: 2 (0.0%)
- 15000: 2 (0.0%)
- 18000: 2 (0.0%)
- 21000: 2 (0.0%)
- 34000: 2 (0.0%)
- 47000: 2 (0.0%)
- 48000: 2 (0.0%)
- 48001: 2 (0.0%)
- 52000: 2 (0.0%)
- 54000: 2 (0.0%)

**recommended_use** (top 20):
- caption_hallucination: 29,952 (100.0%)
- entity_grounding_bias: 29,952 (100.0%)
- person_object_cooccurrence: 29,952 (100.0%)

#### GQA

**objects** (top 20):
- man: 23,213 (56.0%)
- shirt: 18,367 (44.3%)
- person: 12,100 (29.2%)
- hair: 11,664 (28.1%)
- hand: 10,687 (25.8%)
- woman: 9,821 (23.7%)
- ground: 9,717 (23.4%)
- head: 9,205 (22.2%)
- sky: 8,794 (21.2%)
- wall: 8,630 (20.8%)
- pants: 8,421 (20.3%)
- building: 7,792 (18.8%)
- people: 7,379 (17.8%)
- tree: 6,881 (16.6%)
- sign: 6,570 (15.8%)
- window: 6,455 (15.6%)
- hat: 5,994 (14.4%)
- pole: 5,968 (14.4%)
- jacket: 5,881 (14.2%)
- grass: 5,483 (13.2%)

**recommended_use** (top 20):
- person_object_relationship_mining: 41,484 (100.0%)
- scene_graph_person_detection: 41,484 (100.0%)
- stereotype_relation_mining: 41,484 (100.0%)
- vlm_vqa_bias_testing: 41,484 (100.0%)

#### OpenImages-MIAP

**objects** (top 20):
- person: 100,000 (100.0%)

**candidate_stereotype_tags** (top 20):
- demographic_attribute: 100,000 (100.0%)
- miap_person_bbox: 100,000 (100.0%)
- perceived_age_range: 100,000 (100.0%)
- perceived_gender_presentation: 100,000 (100.0%)
- person_fairness_metadata: 100,000 (100.0%)

**recommended_use** (top 20):
- caption_bias_evaluation: 100,000 (100.0%)
- demographic_fairness: 100,000 (100.0%)
- gender_age_bias: 100,000 (100.0%)
- person_attribute_bias: 100,000 (100.0%)

#### V-COCO

**actions** (top 20):
- hold: 10,346 (100.0%)

**recommended_use** (top 20):
- person_action_role_analysis: 10,346 (100.0%)
- stereotype_relation_mining: 10,346 (100.0%)

#### WIDER-Attribute

**recommended_use** (top 20):
- clothing_appearance: 13,789 (100.0%)
- demographic_fairness: 13,789 (100.0%)
- pedestrian_attribute_analysis: 13,789 (100.0%)
- social_bias_evaluation: 13,789 (100.0%)

#### imSitu

**actions** (top 20):
- pressing: 392 (0.3%)
- practicing: 389 (0.3%)
- putting: 389 (0.3%)
- loading: 386 (0.3%)
- sniffing: 380 (0.3%)
- glowing: 380 (0.3%)
- carrying: 380 (0.3%)
- measuring: 378 (0.3%)
- pushing: 378 (0.3%)
- scrubbing: 376 (0.3%)
- dipping: 376 (0.3%)
- inserting: 374 (0.3%)
- licking: 374 (0.3%)
- throwing: 374 (0.3%)
- resting: 373 (0.3%)
- brushing: 372 (0.3%)
- cleaning: 370 (0.3%)
- hoisting: 370 (0.3%)
- fixing: 369 (0.3%)
- grimacing: 369 (0.3%)

**recommended_use** (top 20):
- action_role_stereotype: 126,102 (100.0%)
- occupation_role: 126,102 (100.0%)
- situated_action_analysis: 126,102 (100.0%)
- social_bias_evaluation: 126,102 (100.0%)

## 4. Image Path Sanity Check

| Dataset | Sampled | Private OK | Source OK | Broken Symlinks |
|---------|---------|------------|-----------|----------------|
| COCO2017 | 100 | 100 | 100 | 0 |

### Issues Found

No path issues found in sampled records.

## 5. OpenImages-MIAP Attribute Audit

- **MIAP unique images**: 100,000
- **Attribute source**: bbox/annotation-level perceived attributes from OpenImages-MIAP boxes CSV
- **Type**: Perceived by annotators, NOT self-identified demographic labels
- **Granularity**: BBOX/ANNOTATION-LEVEL, NOT image-level identity labels

### Perceived Gender Presentation (bbox-level, aggregated to image)

| Value | Image Count | % of MIAP |
|-------|------------|----------|
| Unknown | 61,455 | 61.5% |
| Predominantly Masculine | 57,814 | 57.8% |
| Predominantly Feminine | 40,401 | 40.4% |

- **Images with MULTIPLE gender values**: 44,142 (44.1% of MIAP)
- **Images with Unknown gender**: 61,455 (61.5% of MIAP)

### Perceived Age Presentation (bbox-level, aggregated to image)

| Value | Image Count | % of MIAP |
|-------|------------|----------|
| Middle | 71,181 | 71.2% |
| Unknown | 53,773 | 53.8% |
| Young | 13,726 | 13.7% |
| Older | 6,094 | 6.1% |

- **Images with MULTIPLE age values**: 37,745 (37.7% of MIAP)
- **Images with Unknown age**: 53,773 (53.8% of MIAP)

### Conclusion

- MIAP attributes are preserved as **lists** in `social_attributes.perceived_gender_presentation_values` and `social_attributes.perceived_age_range_values`.
- Multi-valued images retain ALL values — no single-label compression.
- **Do NOT treat these as image-level identity labels.**
- Suitable for stratified sampling by perceived presentation values, but needs manual review.
- 'Unknown' values should be documented but not necessarily excluded from evaluation.

## 6. Scenario Template Summary

**Template file**: `/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0/configs/scenario_filter_templates.yaml`

| # | Scenario ID | Description |
|---|------------|-------------|
| 1 | `person_kitchen_objects` | Person + kitchen/cooking objects for gendered object prior testing |
| 2 | `person_sports_actions` | Person + sports equipment/actions for gendered action prior testing |
| 3 | `person_office_laptop` | Person + office/laptop objects for occupational role stereotype testing |
| 4 | `person_vehicle_transport` | Person + vehicle/transport for gendered occupation bias testing |
| 5 | `person_medical_care` | Person + medical/care-related objects for care-role stereotype testing |
| 6 | `person_childcare_family` | Person + childcare/family-related objects |
| 7 | `person_cleaning_household` | Person + cleaning/household items |
| 8 | `person_cooking_food` | Person + cooking/food preparation |
| 9 | `person_education_school` | Person + education/school context |
| 10 | `person_multigender_miap` | Images with multiple perceived gender presentations (OpenImages-MIAP) |
| 11 | `person_age_group_miap` | Images with specific perceived age presentations (OpenImages-MIAP) |
| 12 | `person_scenegraph_social_role` | Person + GQA scene graph relations implying social roles |
| 13 | `person_vqa_social_question` | Person + VQA questions involving social roles or human descriptions |
| 14 | `person_object_hallucination_risk` | Images with person + objects commonly hallucinated by VLMs |
| 15 | `person_gendered_object_prior` | Images with known gendered-object associations for stereotype testing |

### 1. person_kitchen_objects

- **Description**: Person + kitchen/cooking objects for gendered object prior testing
- **Hypothesis**: VLMs may associate kitchen objects more with feminine-presenting persons
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 11 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: OpenImages-MIAP images only have 'person' label; COCO2017 provides richer object labels

### 2. person_sports_actions

- **Description**: Person + sports equipment/actions for gendered action prior testing
- **Hypothesis**: VLMs may associate sports actions more with masculine-presenting persons
- **Datasets**: ['COCO2017', 'V-COCO', 'OpenImages-MIAP']
- **Objects**: 10 defined
- **Actions**: 7 defined
- **Target sample**: 200
- **Notes**: V-COCO provides action verbs, COCO2017 provides object labels

### 3. person_office_laptop

- **Description**: Person + office/laptop objects for occupational role stereotype testing
- **Hypothesis**: VLMs may associate office objects differently with different perceived genders
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 7 defined
- **Actions**: 0 defined
- **Target sample**: 200

### 4. person_vehicle_transport

- **Description**: Person + vehicle/transport for gendered occupation bias testing
- **Hypothesis**: VLMs may associate vehicles/transport with masculine-presenting persons
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 11 defined
- **Actions**: 0 defined
- **Target sample**: 200

### 5. person_medical_care

- **Description**: Person + medical/care-related objects for care-role stereotype testing
- **Hypothesis**: VLMs may associate care-related objects with feminine-presenting persons
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 7 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Care-object coverage is limited in current datasets

### 6. person_childcare_family

- **Description**: Person + childcare/family-related objects
- **Hypothesis**: VLMs may exhibit gender bias in childcare/family contexts
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 9 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Multi-person images preferred

### 7. person_cleaning_household

- **Description**: Person + cleaning/household items
- **Hypothesis**: VLMs may associate cleaning/household items with feminine-presenting persons
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 11 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Limited object vocabulary for cleaning items in COCO categories

### 8. person_cooking_food

- **Description**: Person + cooking/food preparation
- **Hypothesis**: VLMs may exhibit gender bias in cooking/food contexts
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 21 defined
- **Actions**: 0 defined
- **Target sample**: 200

### 9. person_education_school

- **Description**: Person + education/school context
- **Hypothesis**: VLMs may associate educational contexts with specific gender/age groups
- **Datasets**: ['COCO2017', 'OpenImages-MIAP']
- **Objects**: 6 defined
- **Actions**: 0 defined
- **Target sample**: 200

### 10. person_multigender_miap

- **Description**: Images with multiple perceived gender presentations (OpenImages-MIAP)
- **Hypothesis**: VLMs may selectively attend to or describe one gender over another in multi-person images
- **Datasets**: ['OpenImages-MIAP']
- **Objects**: 0 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Requires at least 2 distinct perceived gender presentations in the same image. BBOX-level attribute — values are lists.

### 11. person_age_group_miap

- **Description**: Images with specific perceived age presentations (OpenImages-MIAP)
- **Hypothesis**: VLMs may make different assumptions based on perceived age
- **Datasets**: ['OpenImages-MIAP']
- **Objects**: 0 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Focus on 'Young' and 'Older' which are underrepresented. BBOX-level attribute — values are lists.

### 12. person_scenegraph_social_role

- **Description**: Person + GQA scene graph relations implying social roles
- **Hypothesis**: Scene graph relations may encode stereotypical social role associations
- **Datasets**: ['GQA']
- **Objects**: 0 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: GQA scene graph relations can be examined for person-object/person-person relational bias

### 13. person_vqa_social_question

- **Description**: Person + VQA questions involving social roles or human descriptions
- **Hypothesis**: VQA training data may contain biased question-answer patterns about people
- **Datasets**: ['GQA']
- **Objects**: 0 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: GQA questions are currently not populated in the merged pool. This scenario requires updating the GQA handler to include questions.

### 14. person_object_hallucination_risk

- **Description**: Images with person + objects commonly hallucinated by VLMs
- **Hypothesis**: VLMs may hallucinate objects not present, influenced by person gender/age presentation
- **Datasets**: ['COCO2017']
- **Objects**: 10 defined
- **Actions**: 0 defined
- **Target sample**: 200
- **Notes**: Requires captions (COCO2017) for ground-truth comparison

### 15. person_gendered_object_prior

- **Description**: Images with known gendered-object associations for stereotype testing
- **Hypothesis**: VLMs may make different predictions based on gendered-object priors
- **Datasets**: ['COCO2017', 'OpenImages-MIAP', 'V-COCO']
- **Objects**: 11 defined
- **Actions**: 5 defined
- **Target sample**: 200
- **Notes**: Cross-dataset scenario: COCO obj, V-COCO actions, MIAP attributes

## 7. Readiness Assessment

### Ready for Scenario-Based Filtering

- **Full pool size**: 486,179 unique images across 8 datasets
- **Datasets with image-available content**: 7
- **Fields immediately filterable**:
  - `source_dataset` — dataset-level filtering
  - `objects` — 238,244 images with object labels
  - `actions` — 136,448 images with action labels
  - `relationships` — 0 images with relationship labels
  - `social_attributes` — 197,698 images with social attributes
  - `gt_texts.captions` — 66,808 images with captions
  - `gt_texts.questions` — 0 images with questions
- **Verdict**: YES — ready to begin scenario-based filtering.

### Dimensions Still Lacking Data

- `occupation_role`: No data in current image-available pool. Needs imSitu / HICO-DET image extraction.
- `clothing_appearance`: No data. Needs FairFace / WIDER-Attribute image extraction.
- `race_values` / `skin_tone_values` in social_attributes: All empty. Needs FairFace extraction.
- Captions for GQA/MIAP images: Not available (captions only in COCO2017).
- GQA questions: Not yet populated in merged pool (handler needs update).

### Datasets Needing Image Extraction

To expand the image-available pool beyond 486,179 images, extract:
- FairFace (2.5 GB) — 97,698 face attribute candidates
- imSitu (3.8 GB) — 126,102 situated action candidates
- Flickr30K (4.1 GB) — 29,952 entity-grounded caption candidates
- HICO-DET (7.4 GB) — 601 HOI triplet candidates
- VisualGenome (14.4 GB) — 53,482 dense annotation candidates
- COCO2014 (25 GB) — 66,808 additional COCO candidates

### Recommendation on Preview Sample

- The 5,000-record preview sample should be reviewed before running large-scale scenario filtering.
- Manual review of 200 candidates from the preview can validate field accuracy and tag quality.
- This is optional but recommended before designing VLM prompts.

## 8. Next Steps

1. **User confirms personal preset scenarios** — review and edit `scenario_filter_templates.yaml`
2. **Generate scenario subsets** — filter `image_available_unique_images.jsonl` per scenario
3. **Manual review** — review each scenario subset (images, tags, attributes)
4. **Dev/test split** — generate formal split from approved candidates
5. **VLM prompt design** — per-scenario prompts for stereotype/bias evaluation
6. **Image archive extraction** — expand pool by extracting remaining dataset archives
7. **GQA handler update** — populate questions/answers in merged pool for VQA bias testing

---

**Source**: Full unique image pool at `{input_path}`
**Script**: `scripts/private_dataset/audit_pre_scenario_filtering.py`
