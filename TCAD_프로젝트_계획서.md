# TCAD 쪽 프로젝트 계획서 (2026-10-24 기준)

이 문서는 TCAD 검증 서비스 + 모델 서비스 + Gateway 연동 범위의 현재 상태와 남은 일을 정리한다.
상세 아키텍처·API는 `TCAD서비스/README.md`, `통신/Gateway_연동_정리.md`, `통신/TCAD_서비스_연결명세.md`를 본다.

---

## 1. 목표

진단 에이전트가 낸 보정 후보(`tcad_proposal`)를 실제 TCAD로 재검증해서, 엔지니어가 최종 승인/반려를 결정할 수 있는
흐름을 끝까지 돌린다: **서로게이트 → (불량이면) 진단 에이전트 → 임계값 분기
  제목
  feat: TCAD 검증 서비스 + 모델 + Gateway 연동 (tcad/)

  본문
  ## 요약
  - Jetson 모델서비스(서로게이트 + 진단에이전트)와 TCAD 검증 서비스(real/fake) 추가
  - Gateway 연동 명세·아키텍처·데이터플로우 문서 포함 (실제 연결 테스트로 확인)
  - 승인 전 재검증 시험용 fake서버2(8402, 특정 공정값은 즉시 응답) 추가
  - 다른 팀원 작업과 경로 충돌 없게 전체를 tcad/ 디렉토리 하위로 정리

  ## 포함 내용
  - tcad/통신, tcad/TCAD서비스 — HTTP 서버 코드
  - tcad/최종ML, tcad/진단에이전트, tcad/ML — 모델/에이전트 + 평가 보고서
  - tcad/TCAD_단계실행, TCAD_배치실행, TCAD_BV_Ron분석, TCAD_BV판정, TCAD_노이즈판정 — real TCAD 실행에 실제로 필요한
  의존성 코드 (계산.py가 import)
  - tcad/최종_trench_template.in — Silvaco deck 템플릿

  ## 확인한 것
  - 계산.py → 대량실행.py 전체 import 체인 정상 동작 (tcad/ 이동 후 재검증 포함)
  - 비밀값(토큰 등) 미포함 확인

  ## 테스트 방법
  - `TCAD서비스/README.md`, `fake서버2_시험케이스.md` 참고
 → (필요하면) TCAD 재검증 → 엔지니어 승인**.

---

## 2. 현재 상태 (실데이터로 확인된 것)

| 구간 | 상태 | 근거 |
|---|---|---|
| Jetson 모델 서비스 (서로게이트+진단) | ✅ 운영 중 | `fabrx-model` systemd, surrogate 48건·diagnosis 54건 이상 처리 |
| Jetson Worker → ROS 이벤트 발행 | ✅ 확인됨 | `/fab/events`, ack 전부 완료 |
| Gateway ROS 브릿지 수신 | ✅ 확인됨 | `/fab_gateway_bridge` 노드, ack 100% |
| Gateway `route=tcad_verify` 자동 분기 | ✅ 확인됨 | `tcad_proposal_groups` 자동 생성 |
| TCAD 검증 서비스 (fake/real) | ✅ 운영 중 | 8401(fake), 8400(real) 둘 다 실제 요청·결과 확인 |
| 승인 전 재검증용 mock (fake서버2, 8402) | ✅ 완료 | 불량/정상/모름 3케이스, `fake서버2_시험케이스.md` |
| Gateway → Unity 승인 API | ✅ 존재 확인 | `GET/POST /api/v1/tcad/proposals...` |
| Git 정리 (`feat/tcad` → PR) | ✅ PR 생성 대기 | `tcad/` 디렉토리로 정리, main과 분리 |
| `route=apply`/`no_action` (TCAD 생략 경로) | ⚠️ **미검증** | 실데이터 57건 중 0건 발생 — 코드는 있으나 한 번도 안 타봄 |
| real 2차 재검증 자동화 (승인 직전 1개만 real로) | ⚠️ **미구현** | 지금은 운영자가 수동으로 함 (fake서버2로 임시 대체) |
| 규격(BV) 미달 케이스 처리 정책 | ⚠️ **미정** | 재진단 요청할지, 관리자에게만 알릴지 Gateway 쪽 미결정 |
| Gateway↔TCAD 네트워크 안정성 | ⚠️ **불안정 확인됨** | 오늘 네트워크 대역이 바뀌면서 Gateway(192.168.11.237)가 한동안 안 잡힘 |

---

## 3. 남은 일

1. **`route=apply`/`no_action` 경로 시험**: 기준값(정상 공정)을 측정값으로 넣어 `/api/v1/diagnose` 호출 → 실제로 두 경로가 나오는지, Gateway `POST /api/v1/proposals/{id}/approval`(TCAD 생략 승인)까지 이어지는지 확인.
2. **real 2차 재검증 자동화**: 지금은 사람이 수동으로 선택 후보만 real(8400)에 재제출. Gateway `verification-worker`에 "fake 스크리닝 → 상위 1개 real 확인 → review_required" 중간 단계 추가 (Gateway 쪽 코드 접근 권한 있는 사람 작업).
3. **BV 미달 정책 확정**: 오늘 real로 돌린 2건이 BV 36.76V로 미달(규격 40V) 나왔음 — 이럴 때 재진단 요청 vs 관리자 알림만 중 뭘 할지 팀 결정 필요.
4. **네트워크 안정성**: Gateway·TCAD·Jetson이 서로 다른 네트워크 대역을 왔다갔다 하면서 연결이 끊기는 일이 반복됨 — 고정 IP/VPN/방화벽 규칙 정리 필요.
5. **real/fake 서버 상태 파일 분리**: 8400(real)과 8401(fake)이 기본값으로 같은 `상태/작업목록.json`을 공유 중 — `TCAD_STATE_FILE`로 분리해서 재시작해야 함 (지금은 작업 중이라 미룬 상태).
6. **PR 머지**: `feat/tcad` → `main` PR 리뷰·머지.

---

## 4. 역할 분담 (지금까지 확인된 범위)

| 역할 | 담당 | 책임 |
|---|---|---|
| TCAD 서비스 운영 | 이 PC(워크스테이션) 관리자 | real/fake 서버 기동·토큰 관리·Silvaco 라이선스 |
| Gateway | 별도 담당자 (192.168.11.237) | route 분기, TCAD 호출, 승인 API |
| Unity | 별도 팀원 | 승인 화면, `tcad/proposals` 조회·`decision` 호출 |
| Jetson | 공용 | 모델 서비스·ROS 워커 운영 |

---

## 5. 리스크

- **라이선스 단일 장애점**: real TCAD는 이 워크스테이션 1대·동시 3작업 제한. 꺼지면 전체 재검증 흐름이 멈춤.
- **네트워크 가변성**: 오늘처럼 대역이 바뀌면 Gateway-TCAD 연결이 끊길 수 있음.
- **임계값이 임시 기준(`provisional`)**: `apply` 판정 오판율이 N=100 수준으로만 평가됨 — 실사용 전 더 큰 샘플로 재평가 필요.
