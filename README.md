<div align="center">

# FabRx: 트렌치 MOSFET 자율 진단·보정 가상 팹

**공정 이상이 생기면 원인을 확률로 추정하고, 보정안을 내고, 사람이 승인하는 가상 팹 PoC**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![NVIDIA Jetson](https://img.shields.io/badge/Jetson%20Orin-76B900?logo=nvidia&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO26n--seg-111F68)
![Silvaco TCAD](https://img.shields.io/badge/Silvaco%20TCAD-0055A4)
![Unity](https://img.shields.io/badge/Unity-000000?logo=unity&logoColor=white)

포스코 온디바이스 AI 교육 1기 · 팀 프로젝트(4조)

</div>

![아키텍처](FabRx_기술아키텍처_흐름도.png)

## 한눈에 보기

| | |
|---|---|
| 대상 | 트렌치 파워 MOSFET (AOD4184 기준) |
| 문제 | 공정 이상이 생겼을 때 원인을 찾고 보정값을 정하려면 실제 웨이퍼 실험이나 TCAD 시뮬레이션을 반복해야 해서 시간과 비용이 크다 |
| 해결 | TCAD 합성 데이터로 학습한 서로게이트 모델이 전기특성을 즉시 예측하고, 진단 에이전트가 원인과 보정안을 내고, 엔지니어가 승인한다 |
| 외관 검사 | 직접 촬영한 MOSFET 사진으로 YOLO 분할 모델을 학습해 Jetson에서 양품/불량(Crash, Bend)을 판정 |
| 관제 | Unity 3D 가상 팹에서 공정 설비, AOI 결과, 진단·보정 승인 화면을 제공 |

## 내가 맡은 부분

| 구성요소 | 내용 | 폴더 |
|---|---|---|
| 서로게이트 모델 | 공정 노브 3개(산화막 두께, 바디 도즈, 에피 도핑)로 Vth, gm, Id(4V), BV와 불확실도를 예측하는 **2단 가우시안 프로세스**. 학습 영역 밖 입력에는 값을 내지 않는다 | [`최종ML/`](최종ML), [`ML/`](ML) |
| 진단 에이전트 | 측정값에서 노브별 원인을 베이지안 격자 사후분포로 추정. **확신이 70% 미만이면 "구분 불가"로 답하고** 다음에 무엇을 측정할지 권고 | [`진단에이전트/`](진단에이전트) |
| TCAD 재검증 생략 로직 | 임계값 5개(보정 후 규격 확률, 원인 확률, 보정량, 에피 이탈 확률, 보정 후 노브 범위)를 모두 넘으면 TCAD 재검증을 생략 | [`진단에이전트/`](진단에이전트), [`TCAD서비스/`](TCAD서비스) |
| Jetson 서비스화 | 모델을 HTTP 서비스로 만들어 Jetson Orin에서 구동. 모든 응답에 `requires_human_approval` 포함 | [`통신/`](통신), [`최종ML/`](최종ML) |

## 결과

TCAD 합성 데이터, 가정한 측정 잡음, 5-겹 교차검증 기준이에요.

| 항목 | 결과 |
|---|---|
| 서로게이트 오차 | Vth **2.19 mV**, gm **0.56%**, Id(4V) **1.02%**, BV **0.156 V** (BV는 목표 0.15 V에 근소 미달) |
| 모델 비교 | 같은 데이터·같은 6가지 시험으로 GP, MLP 앙상블, TabPFN, LightGBM 등을 비교. 학습 범위 밖에서 GP가 가장 덜 틀림 (LightGBM은 18배 더 틀림) |
| 진단 | 웨이퍼 25장 + BV 측정 조건에서 **86%를 판정, 판정한 것 중 95% 정답** |
| 보정 효과 | Vth 불량 60개 중 85%가 보정 후 규격 안으로 |
| Jetson 응답 | 서로게이트 약 6 ms, 진단 약 3.5~3.8초. 서비스 시험 39개 통과 |

## 외관 검사(AOI)와 관제 화면

AOI, Gateway, Unity는 팀원들과 함께 만든 부분이라 팀 통합 레포에 있어요. → **[posco-team4](https://github.com/ann-star20/posco-team4)**

- **AOI 모델**: YOLOv8n-seg에서 YOLO26n-seg로 교체해 파인튜닝한 2단계 분할 모델. ① 부품 분할(body, lead, tab) → ② 결함 분할(crash, bend)
- **성능**: 학습 시 Mask mAP50-95 부품 0.901, 결함 0.655. Jetson에서 따로 떼어 둔 42장으로 재검증한 결함 모델은 0.563 (배포 해상도를 1024에서 640으로 줄인 영향으로 추정)
- **Unity**: 스토커, 산화로, 엘립소미터, 이온주입기, AOI 설비를 3D로 구성하고 OK/NG 관리자 화면과 진단·보정 승인 화면을 제공

## 한계와 다음 단계

- 서로게이트와 진단은 **TCAD 합성 데이터로만 검증**했다. 실제 측정값과의 일치는 확인하지 못했다.
- BV를 측정하지 않으면 에피 도핑을 구분할 수 없어 판정 비율이 약 50%에 머문다.
- TCAD 검증 서비스는 코드를 구현했지만 기본은 가짜 계산이고, 실제 TCAD 연동은 확인하지 않았다.
- AOI는 TensorRT로 변환한 뒤의 정확도 검증이 끝나지 않았다.

## 폴더 구조

```
최종ML/          2단 GP 서로게이트, Jetson 검증·벤치마크
ML/              EDA, 모델 비교, 학습 데이터 생성
진단에이전트/     베이지안 진단 에이전트, 평가 스크립트
TCAD서비스/       TCAD 재검증 서비스 (모의 서버 포함)
통신/            모델 서비스, Gateway 연동 명세
프로젝트_개요.md   배경, 범위, 정량 결과 상세
```

## 📄 자료

| 파일 | 내용 |
|---|---|
| [시연영상_FabRx.mp4](docs/시연영상_FabRx.mp4) | Unity 가상 팹과 공정 판정 화면을 보여주는 시연 영상 (4분 30초) |
| [최종발표자료_FabRx.pdf](docs/최종발표자료_FabRx.pdf) | 팀 프로젝트 최종 발표 자료 |
| [발표자료_TCAD_서로게이트_모델선정.pdf](docs/발표자료_TCAD_서로게이트_모델선정.pdf) | TCAD 서로게이트 모델 선정 발표 |
| [보고서_TCAD_서로게이트_모델선정.pdf](docs/보고서_TCAD_서로게이트_모델선정.pdf) | TCAD 서로게이트 모델 선정 통합 보고서 |
| [보고서_최종모델_채택.pdf](docs/보고서_최종모델_채택.pdf) | 최종 모델 채택 보고서 |
