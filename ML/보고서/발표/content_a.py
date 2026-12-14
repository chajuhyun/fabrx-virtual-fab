"""슬라이드 내용 1부: 표지, 요약, 1 서론, 2 데이터, 3 EDA"""
import numpy as np

from ppt_kit import *   # noqa
from content_s import build_struct

S0, S1, S2, S3 = "요약", "1 서론", "2 데이터", "3 EDA"


def build_a(deck):
    CV = R.INFO["교차검증"]
    # ---------------------------------------------------------------- 표지
    title_slide(deck, "TCAD 합성 데이터 기반\n서로게이트 모델 개발 및 선정",
                "학습 데이터 EDA → 후보 16종 비교 → 과적합·성능 분석 → 최종 모델 선정",
                ["FabRx · 자율 진단·보정안 제시 가상 팹", "트렌치 파워 MOSFET: 노브 3개 → Vth, gm, Id(4V), BV", "2026년 10월 · 모든 수치는 TCAD 합성 데이터 기준"])

    # ---------------------------------------------------------------- 한눈에 보기
    deck.section("요약")
    s = frame(deck, "한눈에 보기: 16종 비교 끝에 2단 GP를 선정했다", S0, "TCAD를 대신해 노브 3개에서 전기 특성 4개와 불확실도를 즉시 계산하는 서로게이트", notes=N("요약"))
    kp = [("185점", "학습 데이터\n(대량 실행 + 단일 노브, BV는 88점)", NAVY), ("16종", "같은 데이터·같은 시험으로\n비교한 후보 모델", TEAL),
          ("약 0.4 ms", "서로게이트 1점 (TCAD는\n약 20~30분)", CORAL), ("94~98 %", "보정 후 ±2σ 포함률\n(이상적 95 %)", AMBER)]
    for i, (b, l, c) in enumerate(kp):
        kpi(s, 0.6 + i * 3.08, 1.75, 2.88, 1.95, b, l, color=c, bsize=34, lsize=13)
    s.text(0.6, 3.85, 12.1, 0.4, "선정 모델(2단 GP)의 교차검증 오차: 학습에 쓰지 않은 143개", size=16, bold=True, color=NAVY)
    rows = [["오차 (RMSE)", f"{CV['vth']['rmse']:.2f} mV", f"{CV['gm']['rmse']:.2f} %", f"{CV['id4v']['rmse']:.2f} %", f"{CV['bv']['rmse']:.3f} V"],
            ["요구 성능", "25 mV", "2.5 %", "2.5 %", "0.15 V"],
            ["판정", "통과", "통과", "통과", "근소 미달"]]
    s.table(0.6, 4.3, 7.6, [1.5, 1.2, 1.2, 1.2, 1.4], ["", "Vth", "gm", "Id(4V)", "BV"], rows, size=14,
            fills={(0, 1): TEAL_L, (0, 2): TEAL_L, (0, 3): TEAL_L, (0, 4): AMBER_L, (2, 1): TEAL_L, (2, 2): TEAL_L, (2, 3): TEAL_L, (2, 4): AMBER_L}, aligns=["l", "c", "c", "c", "c"], max_h=2.2)
    callout(s, 8.5, 4.3, 4.2, 2.45, "GP 계열이 정확도와 불확실도에서 일관되게 앞섰고, 신경망·트리는 열세였다. 모든 수치는 합성 데이터 기준이며 실측 검증은 다음 단계다.", size=15)

    # ---------------------------------------------------------------- 발표 흐름
    s = frame(deck, "발표 흐름", S0, "문제 정의에서 모델 선정까지, 근거를 따라가는 7단계")
    steps = [("1 서론", "왜 서로게이트가 필요한가"), ("구조·데이터", "AOI4184 트렌치 구조와\nTCAD 합성 데이터"), ("3 EDA", "데이터가 모델에\n요구하는 것"), ("4 후보 선정", "16종 후보와\n선정 원칙"),
             ("5~6 비교", "6가지 시험으로\n공정하게 비교"), ("7 과적합", "외우는가, 보간하는가"), ("8~9 선정", "2단 GP의 성능과\n선정 근거"), ("10~12 결론", "한계·향후 과제")]
    cw = 2.85
    for i, (hd, bd) in enumerate(steps):
        r_, c_ = divmod(i, 4)
        x = 0.6 + c_ * (cw + 0.23)
        y = 1.95 + r_ * 2.45
        card(s, x, y, cw, 2.1, hd, bd, color=[TEAL, NAVY, CORAL, AMBER][c_], num=i + 1, size=16)

    # ================================================================ 1 서론
    deck.section("1 서론")
    divider(deck, 1, "서론", "왜 서로게이트가 필요한가: 배경, 목적, 연구 질문, 범위", notes=N("1. 서론"))
    s = frame(deck, "TCAD는 후보 하나에 수십 분: 진단에는 너무 느리다", S1, "진단 에이전트는 후보 공정 조건 수만 개를 평가해 원인 확률을 구한다", notes=N("1.1 배경과 목적"))
    kpi(s, 0.6, 1.9, 3.8, 2.3, "약 20~30분", "TCAD 한 점\n(전류 곡선 5~8분 + BV 16~21분)", color=CORAL, bsize=40)
    kpi(s, 4.75, 1.9, 3.8, 2.3, "약 0.4 ms", "서로게이트 한 점\n(Jetson CPU에서도 1 ms 안팎)", color=TEAL, bsize=40)
    kpi(s, 8.9, 1.9, 3.8, 2.3, "수만 개", "진단 한 번에 평가하는\n후보 공정 조건", color=NAVY, bsize=40)
    flow(s, 0.6, 4.55, 12.1, 1.9, [("측정값", "Vth, gm, Id(4V), BV"), ("후보 수만 개 평가", "\"어떤 공정이었다면\n이 측정값이 나올까\""), ("원인 확률", "도즈·에피·산화막 어느 쪽이 벗어났나"), ("보정안", "도즈·산화막 조정 제안")], size=14)
    s = frame(deck, "본 보고서의 목적 4가지", S1, notes=N("1.1 배경과 목적"))
    for i, (h, b) in enumerate([("데이터 분석", "학습 데이터를 분석해 모델에 요구되는 조건을 정리한다"), ("후보 선정과 비교", "그 조건에 맞는 후보를 정해 공정하게 비교한다"),
                                ("성능 분석과 선정", "과적합과 일반화를 포함한 성능을 분석해 최종 모델을 선정한다"), ("근거와 한계 기록", "선정 근거와 한계를 기록한다")]):
        r_, c_ = divmod(i, 2)
        card(s, 0.6 + c_ * 6.15, 1.55 + r_ * 2.75, 5.95, 2.5, h, b, color=[TEAL, NAVY, CORAL, AMBER][i], num=i + 1, size=20, hsize=22)
    s = frame(deck, "연구 질문 5개", S1, "이 질문에 순서대로 답하는 것이 보고서의 구조다", notes=N("1.2 연구 질문"))
    qs = ["학습 데이터는 어떤 구조이고 모델링에서 무엇을 조심해야 하는가?", "그 구조에 비추어 어떤 모델 계열을 후보로 삼아야 하는가?", "후보 중 어떤 모델이 정확하고 불확실도까지 믿을 만한가?",
          "과적합은 없는가, 학습하지 않은 영역에서는 얼마나 맞는가?", "최종 모델은 무엇이며 어떤 한계가 있는가?"]
    where = ["2~3장 데이터·EDA", "4장 후보 선정", "5~6장 비교", "7~8장 과적합·성능", "9~12장 선정·한계"]
    for i, (q, wh) in enumerate(zip(qs, where)):
        y = 1.55 + i * 1.05
        s.oval(0.6, y + 0.12, 0.7, 0.7, fill=[TEAL, NAVY, CORAL, AMBER, GRAY][i])
        s.text(0.6, y + 0.12, 0.7, 0.7, f"Q{i + 1}", size=16, bold=True, color=WHITE, align="c", valign="m", check=False)
        s.rect(1.5, y, 8.1, 0.95, fill=LIGHT, radius=0.1)
        s.text(1.7, y, 7.8, 0.95, q, size=16, color=INK, valign="m")
        chip(s, 9.85, y + 0.17, 2.85, 0.6, wh, fill=NAVY_L, color=NAVY, size=14)
    s = frame(deck, "범위와 전제", S1, "모든 입력은 기준값 대비 비율, 출력은 물리 단위로 다룬다", notes=N("1.3 범위와 전제"))
    items = [("대상 소자", "트렌치 파워 MOSFET (AOI4184급 40 V). 규격은 데이터시트의 VGS(th) 1.7~2.6 V, BVDSS 40 V 이상"),
             ("입력 (노브 3개)", "바디 도즈 cm⁻², 에피 도핑 cm⁻³, 산화막 두께 µm. 기준값 7.7e12 / 1.7e16 / 0.06. 확산 시간(30분, 1100 °C)은 고정"),
             ("출력 4개", "Vth(V), gm(µS/µm), Id(4V)(µA/µm; Vg 4 V, Vd 0.1 V), BV(V; 누설 1e-9 A/µm 기준)"),
             ("가정값", "측정 잡음과 로트 산포(노브당 3 %)는 가정. 데이터 파일에는 잡음이 없고 필요한 단계에서 입힘")]
    for i, (h, b) in enumerate(items):
        hcard(s, 0.6, 1.55 + i * 1.3, 7.3, 1.2, h, b, color=[NAVY, TEAL, CORAL, AMBER][i], size=13, hsize=15, hw=1.7)
    s.text(8.2, 1.55, 4.5, 0.4, "요구 성능 = 가정 측정 잡음의 절반", size=16, bold=True, color=NAVY)
    s.table(8.2, 2.05, 4.5, [1.4, 1.5, 1.5], ["출력", "가정 잡음 (1σ)", "요구 성능"], [["Vth", "50 mV", "25 mV"], ["gm", "5 %", "2.5 %"], ["Id(4V)", "5 %", "2.5 %"], ["BV", "0.3 V", "0.15 V"]],
            size=14, aligns=["l", "c", "c"], fills={(i, 2): TEAL_L for i in range(4)}, bolds={(i, 2): True for i in range(4)}, max_h=2.5)
    callout(s, 8.2, 4.4, 4.5, 1.6, "모델 오차가 측정 잡음보다 충분히 작아야 진단에 쓸 수 있다는 판단. 절대 기준이 아니라 프로젝트의 합의 기준이다.", size=14, bold=False)

    build_struct(deck)

    # ================================================================ 2 데이터
    deck.section("2 데이터")
    divider(deck, 2, "데이터의 생성과 구성", "TCAD 설정, 샘플링 설계, 안전 범위, 최종 학습 데이터", notes=N("2. 데이터의 생성과 구성"))
    s = frame(deck, "TCAD 시뮬레이션: 노브 3개에서 전기 특성 4개까지", S2, notes=N("2.1 TCAD 시뮬레이션 설정"))
    flow(s, 0.6, 1.6, 12.1, 2.6, [("노브 3개", "바디 도즈 (cm⁻²)\n에피 도핑 (cm⁻³)\n산화막 두께 (µm)"), ("Athena 공정", "붕소 임플란트 (도즈)\n기판 인 농도 (에피)\n산화막 증착 (두께)\n확산 30분·1100 °C 고정"),
                                  ("Atlas 소자", "Vd 0.1 V 고정\nVg 0 → 4 V 스윕\n온도 300 K"), ("출력 4개", "Vth·gm·Id(4V)\nBV (누설 1e-9 A/µm)\n전류는 폭 1 µm당")], size=15)
    bullets(s, 0.6, 4.55, 12.1, 2.2, ["단위는 deck의 명령과 Silvaco 교육 자료로 확인: 임플란트 도즈 atoms/cm², 기판 농도 atoms/cm³, 두께 µm",
                                      "Id(4V)는 Vd 0.1 V에서 게이트를 0~4 V로 스윕한 곡선의 4 V 점, Vth와 gm은 같은 곡선에서 추출",
                                      "BV는 곡선 추적에서 누설 전류가 1e-9 A/µm에 닿는 전압"], size=15)
    s = frame(deck, "계산 결과는 규칙으로 점검했다", S2, "실패는 지우지 않고 상태로 기록한다", notes=N("2.1 TCAD 시뮬레이션 설정"))
    card(s, 0.6, 1.65, 3.9, 3.4, "IV 규칙 (I1·I2·I5·I6)", ["곡선이 정상적으로 완료되었는가", "Vth 추출이 스윕 끝에 막히지 않았는가"], color=TEAL, size=14, body_bullet=True)
    card(s, 4.7, 1.65, 3.9, 3.4, "BV 규칙 (B1·B3)", ["곡선이 판정 전류에 닿았는가", "판정 전류를 1e-9와 1e-6 A/µm로 바꿔도 BV 차이가 작은가"], color=NAVY, size=14, body_bullet=True)
    card(s, 8.8, 1.65, 3.9, 3.4, "B4: 결과를 본 뒤 추가", ["Vg=0 누설 < 1e-10 A/µm, 즉 소자가 꺼져 있어야 BV가 정의된다", "바디 도즈 −70 %에서 누설이 기준의 약 2억 배, BV 0.11 V로 나온 것을 보고 추가"], color=CORAL, size=14, body_bullet=True)
    callout(s, 0.6, 5.35, 12.1, 1.2, "실패한 샘플은 격자를 0.97배로 바꿔 한 번만 다시 계산하고, 재시도 사실을 기록한다. 그래도 실패하면 상태 failed로 남기고 학습에서 뺀다.", size=16)
    s = frame(deck, "샘플링 설계: 코어 + 확장 두 층", S2, "두 노브 이상이 동시에 ±30 %를 벗어나는 모서리는 뽑지 않았다", notes=N("2.2 샘플링 설계와 안전 범위"))
    s.rect(2.6, 2.7, 3.6, 2.1, fill=TEAL_L, line=TEAL, radius=0.15, lw=2)
    s.text(2.6, 2.7, 3.6, 2.1, [("코어", {"bold": True, "size": 20, "color": NAVY}), "세 노브 모두 ±30 % 안", "라틴 하이퍼큐브 95 + 기준값 1 = 96"], size=14, align="c", valign="m")
    arms = [("도즈+  8", 3.55, 1.55, 3.55, 2.7, 4.4), ("에피−  16", 0.6, 3.25, 1.9, 3.75, 2.6), ("에피+  14", 6.9, 3.25, 6.2, 3.75, 6.9), ("산화막−  6", 2.0, 5.5, 3.5, 4.8, 3.5), ("산화막+  6", 4.9, 5.5, 5.0, 4.8, 5.0)]
    pos = {"도즈+": (3.6, 1.55), "에피−": (0.6, 3.25), "에피+": (6.9, 3.25), "산화막−": (2.4, 5.35), "산화막+": (4.7, 5.35)}
    for nm, (cx, cy) in pos.items():
        lab = [a for a in arms if a[0].startswith(nm)][0][0]
        chip(s, cx, cy, 1.6, 0.6, lab, fill=CORAL, size=14)
    arrow(s, 4.4, 2.15, 4.4, 2.68, color=CORAL)
    arrow(s, 2.2, 3.75, 2.58, 3.75, color=CORAL)
    arrow(s, 6.9, 3.55, 6.22, 3.55, color=CORAL)
    arrow(s, 3.2, 5.35, 3.6, 4.82, color=CORAL)
    arrow(s, 5.5, 5.35, 5.3, 4.82, color=CORAL)
    s.text(0.6, 6.15, 8.4, 0.7, "확장 50개: 한 번에 한 노브만 ±30 %를 넘기고 나머지 둘은 코어 안에 둔다 (칩의 숫자는 개수)", size=14, color=GRAY)
    card(s, 9.2, 1.55, 3.5, 2.55, "BV는 일부에만", ["샘플당 약 16~21분이라 확장 전부 + 기준값 + 도즈 −20 % 이하 코어에만 계산"], color=NAVY, size=14, hsize=16)
    card(s, 9.2, 4.3, 3.5, 2.45, "결측은 임의가 아니다", ["BV가 있고 없음은 입력에 의존한다. 그래서 BV 전용 학습 행을 따로 쓴다"], color=CORAL, size=14, hsize=16)
    s = frame(deck, "안전 범위 시험: 바디 도즈 −40 %부터 BV가 무너진다", S2, "메쉬 의존성과 BV 규칙으로 검증 범위를 정했다", notes=N("2.2 샘플링 설계와 안전 범위"))
    s.chart(0.6, 1.7, 5.8, 4.6, dict(type="bar", cats=["−10 %", "−30 %", "−40 %", "−50 %"], series=[("BV (V)", [41.01, 40.76, 38.37, 13.15])], colors=[TEAL],
                                       point_colors=[TEAL, TEAL, AMBER, CORAL], title="바디 도즈를 줄였을 때 BV (V)", numfmt="0.0", fs=13, legend=False, ymax=50, ymin=0), name="BV 급락")
    s.text(0.6, 6.35, 5.8, 0.6, "−70 %는 소자가 꺼지지 않아 BV가 정의되지 않았다 (B4 불통과)", size=13, color=GRAY)
    s.table(6.7, 1.7, 6.0, [1.2, 1.3, 3.5], ["노브", "검증 범위", "근거"], [["바디 도즈", "0.7 ~ 1.7", "−30 %까지 BV 정상, −40 %에서 B3 의심(38.4 V), −50 %에서 13.2 V로 급락"],
                                                                         ["에피 도핑", "0.3 ~ 1.7", "±70 %에서 BV가 단조 감소(규칙 B2 통과)"], ["산화막", "0.5 ~ 1.4", "−50 %~+40 %. +50 %는 촘촘한 격자에서 계산 실패"]], size=13, max_h=3.4)
    callout(s, 6.7, 5.2, 6.0, 1.45, "이 시험이 서로게이트의 학습 영역 규칙(in_domain)의 근거가 되었다.", size=15)
    s = frame(deck, "최종 학습 데이터: 188행", S2, "BV가 있는 행 98개, 학습 영역 안 176행", notes=N("2.3 최종 학습 데이터"))
    s.chart(0.6, 1.7, 5.2, 4.7, dict(type="doughnut", cats=["코어 96", "확장 50", "단일 노브 42"], series=[("행", [96, 50, 42])], colors=[TEAL, CORAL, NAVY], title="188행의 구성", labels=True, numfmt="0", fs=13), name="학습 데이터 구성")
    s.table(6.1, 1.7, 6.6, [1.6, 0.8, 4.2], ["구분", "행 수", "설명"], [["대량 실행: 코어", "96", "±30 % 라틴 하이퍼큐브 95 + 기준값 1"], ["대량 실행: 확장", "50", "한 노브만 ±30 % 바깥: 에피− 16, 에피+ 14, 도즈+ 8, 산화막− 6, 산화막+ 6"],
                                                                     ["단일 노브", "42", "노브 하나만 ±10~70 % (노브당 14점), 24점은 외삽 시험용"], ["합계", "188", "BV 98행, 학습 영역 안 176행"]], size=13, bolds={(3, None): True}, max_h=3.3)
    callout(s, 6.1, 5.2, 6.6, 1.5, "영역 밖 3개(도즈 0.72~0.75, 에피 1.50~1.69)는 BV가 20~27 V로 무너진 TCAD 실제 값. 파일에는 남기되 `영역안=False`로 표시하고 학습과 평가에서 제외한다.", size=14, fill=CORAL_L, bold=False)

    # ================================================================ 3 EDA
    deck.section("3 EDA")
    divider(deck, 3, "학습 데이터 탐색적 분석 (EDA)", "데이터가 모델에 무엇을 요구하는가", notes=N("3. 학습 데이터 탐색적 분석(EDA)"))
    s = frame(deck, "데이터 품질: 146개 모두 정상 완료", S3, "수치는 학습데이터_최종.csv에서 다시 계산한 것", notes=N("3.1 데이터 품질"))
    for i, (b, l, c) in enumerate([("146/146", "대량 실행\n정상 완료", TEAL), ("0", "중복 입력 점,\nVth·gm·Id 결측", TEAL), ("1", "재시도한 샘플\n(B004)", AMBER), (f"{int(R.okb.sum())} ({100 * R.okb.mean():.0f} %)", "BV가 있는 샘플", NAVY), ("1.7e-14", "Vg=0 누설 최대 (A/µm)\n기준값 5e-16", CORAL)]):
        kpi(s, 0.6 + i * 2.46, 1.8, 2.3, 2.2, b, l, color=c, bsize=26, lsize=14)
    bullets(s, 0.6, 4.4, 12.1, 2.4, ["IV 규칙(I1·I2·I5·I6)과 B4를 모두 통과", "누설이 가장 큰 샘플은 Vth가 낮은 샘플에서 나왔다", "BV가 있는 샘플은 입력에 의존한다 (임의 결측이 아님)"], size=18)
    s = frame(deck, "입력 커버리지: 코어는 고르게, 샘플 수는 적게", S3, notes=N("3.2 입력 커버리지"))
    s.image(FIG["cover"], 0.6, 1.45, 12.1, 3.9, name="입력 커버리지")
    st = [(f"도즈 {R.rng_in[0][0]:.2f}~{R.rng_in[0][1]:.2f}\n에피 {R.rng_in[1][0]:.2f}~{R.rng_in[1][1]:.2f}\n산화막 {R.rng_in[2][0]:.2f}~{R.rng_in[2][1]:.2f}", "노브별 범위 (비율)"), ("-0.13 ~ +0.01", "코어 입력끼리 상관\n(거의 독립)"), ("48 / 64칸", "샘플이 있는 칸\n(빈 칸 16개)"), (f"{R.A['design']['nn_mean']:.3f}", f"코어 최근접 거리 평균\n(가장 먼 빈 점 {R.A['design']['empty_max']:.3f})"), ("불확실도 ↑", "샘플이 없는 곳에서는\n모델이 모른다고 말한다")]
    for i, (b_, l_) in enumerate(st):
        s.rect(0.6 + i * 2.46, 5.5, 2.3, 1.4, fill=LIGHT, radius=0.1, shadow=True)
        s.text(0.65 + i * 2.46, 5.5, 2.2, 0.82, b_, size=12 if i == 0 else 18, bold=True, color=NAVY if i != 4 else CORAL, align="c", valign="m")
        s.text(0.65 + i * 2.46, 6.3, 2.2, 0.58, l_, size=12, color=GRAY, align="c")
    s = frame(deck, "출력 분포", S3, "Vth 0.96~3.96 V, BV 20~86 V: 넓게 퍼져 있다", notes=N("3.3 출력 분포와 규격"))
    s.image(FIG["out"], 0.6, 1.5, 12.1, 2.9, name="출력 분포")
    rows = []
    for j, (nm, un) in enumerate([("Vth", "V"), ("gm", "µS/µm"), ("Id(4V)", "µA/µm"), ("BV", "V")]):
        col = R.Y[:, j] if j in (0, 3) else np.exp(R.Y[:, j]) * 1e6
        v = R.Vq(col)
        rows.append([f"{nm} ({un})"] + [f"{x:.2f}" for x in v])
    s.table(0.6, 4.6, 7.2, [1.9, 1, 1, 1, 1, 1], ["출력", "최소", "5 %", "중앙", "95 %", "최대"], rows, size=13, aligns=["l"] + ["c"] * 5, max_h=2.2)
    bullets(s, 8.1, 4.6, 4.6, 2.2, ["BV 분포는 40 V 근처에 몰려 있고 60 V 이상은 에피를 줄인 확장 샘플이 만든 긴 꼬리", "대량 실행 146개 기준 (BV는 67개)"], size=14)
    s = frame(deck, "규격으로 보면 양품과 불량이 섞여 있다", S3, f"Vth 규격 밖 {R.vth_out}/{R.n_bulk} ({100 * R.vth_out / R.n_bulk:.0f} %), BV 규격 밖 {R.bv_out}/{int(R.okb.sum())} ({100 * R.bv_out / R.okb.sum():.0f} %)", notes=N("3.3 출력 분포와 규격"))
    sp = R.A["spec"]
    s.chart(0.6, 1.7, 6.0, 4.9, dict(type="doughnut", cats=["둘 다 통과", "Vth만 불량", "BV만 불량", "둘 다 불량"], series=[("샘플", [sp["both_pass_among_bv"], sp["vth_fail_but_bv_pass"], sp["vth_pass_but_bv_fail"], sp["both_fail"]])],
                                       colors=[TEAL, AMBER, NAVY, CORAL], title=f"영역 안 BV가 있는 {sp['bv_n']}개", numfmt="0", fs=13), name="규격 판정")
    kpi(s, 7.0, 1.8, 2.75, 1.7, f"{100 * R.vth_out_core / len(R.core):.0f} %", f"코어만: Vth 규격 밖\n{R.vth_out_core}/{len(R.core)}", color=CORAL, bsize=32)
    kpi(s, 9.95, 1.8, 2.75, 1.7, "혼재", "±30 % 영역에 양품과\n불량이 섞여 있다", color=TEAL, bsize=32)
    callout(s, 7.0, 3.8, 5.7, 2.8, "원인 진단 연습에 적합한 데이터다. 불량이 한쪽에 쏠려 있지 않아서, 모델이 정상과 불량을 모두 배울 수 있다.", size=17)
    s = frame(deck, "Vth 불량의 원인은 특정 노브에 쏠리지 않는다", S3, "영역 안 143개 중 Vth 규격 이탈 62개에서 가장 크게 벗어난 노브", notes=N("3.3 출력 분포와 규격"))
    s.image(FIG["spec"], 0.6, 1.6, 7.6, 3.0, name="Vth 규격 판정 지도")
    s.text(0.6, 4.65, 7.6, 0.5, "초록 = 규격 안, 빨강 = 너무 낮음, 주황 = 너무 높음", size=13, color=GRAY)
    fc = R.A["vth_fail_cause"]
    s.chart(8.5, 1.7, 4.2, 4.2, dict(type="bar", cats=["산화막", "바디 도즈", "에피 도핑"], series=[("개", [fc["산화막"], fc["바디 도즈"], fc["에피 도핑"]])], colors=[TEAL], numfmt="0", fs=13, title="가장 크게 벗어난 노브", legend=False, ymax=30, ymin=0), name="불량 원인 분해")
    bullets(s, 0.6, 5.2, 7.6, 1.6, ["산화막 24, 바디 도즈 19, 에피 도핑 19개", "에피는 Vth에 거의 영향이 없는데도 19개가 나온 것은 다른 노브도 동시에 크게 벗어난 샘플이기 때문"], size=14)
    s = frame(deck, "입력-출력 관계: 노브마다 맡은 출력이 다르다", S3, "스피어만 순위 상관 (대량 실행)", notes=N("3.4 입력과 출력의 관계"))
    rows = [[nm] + [f"{R.SP[i][j]:+.2f}" for j in range(4)] for i, nm in enumerate(["바디 도즈", "에피 도핑", "산화막 두께"])]
    fills = {(i, j + 1): heat(R.SP[i][j], 0, 1.0) for i in range(3) for j in range(4) if heat(R.SP[i][j], 0, 1.0)}
    s.table(0.6, 1.8, 6.2, [1.7, 1, 1, 1.2, 1], ["입력", "Vth", "ln gm", "ln Id(4V)", "BV"], rows, size=15, fills=fills, aligns=["l", "c", "c", "c", "c"], bolds={(1, 4): True, (2, 1): True, (2, 2): True}, max_h=2.2)
    s.image(FIG["corr"], 7.0, 1.6, 5.7, 3.6, name="입력-출력 상관")
    bullets(s, 0.6, 4.3, 6.2, 2.6, ["Vth: 산화막(+0.75)과 도즈(+0.52)가 지배, 에피는 거의 무관", "gm·Id: 산화막이 가장 크게 영향 (얇을수록 증가)", "BV: 에피가 거의 단독 결정 (−0.93)", "도즈와 산화막은 Vth·gm·Id에서 비슷하게 움직여 서로 헷갈린다"], size=14, space=6)
    callout(s, 7.0, 5.4, 5.7, 1.35, "에피는 BV를 재야만 보인다", size=18)
    s = frame(deck, "노브별 출력의 변화", S3, "노브 하나를 움직였을 때 출력이 어떻게 변하는가", notes=N("3.4 입력과 출력의 관계"))
    s.image(FIG["knob"], 0.6, 1.5, 7.9, 5.3, name="노브별 출력")
    bullets(s, 8.8, 1.7, 3.9, 5.0, ["Vth·gm은 산화막과 도즈에, BV는 에피 도핑에 민감하다", "행: 노브(도즈, 에피, 산화막), 열: 출력(Vth, gm, Id, BV)", "이 관찰이 모델 구조(출력별 모델, BV 별도 처리)와 진단 설계(BV를 재야 에피를 구분)에 반영되었다"], size=15, space=10)
    s = frame(deck, "민감도: 노브 +1 %가 출력을 얼마나 움직이나", S3, "기준값 근처의 선형 근사와, 웨이퍼 1장 측정의 신호 대 잡음비", notes=N("3.4 입력과 출력의 관계", "3.7 신호 대 잡음과 노브의 구분 가능성"))
    sens = R.A["sens_per_pct"]
    rows = [[k, f"{v[0] * 1000:+.1f}", f"{v[1] * 100:+.2f}", f"{v[2] * 100:+.2f}", f"{v[3]:+.3f}"] for k, v in sens.items()]
    s.table(0.6, 1.8, 6.4, [1.4, 1.2, 1.1, 1.3, 1.2], ["노브 +1 %", "Vth (mV)", "gm (%)", "Id (%)", "BV (V)"], rows, size=14, aligns=["l", "c", "c", "c", "c"], max_h=2.0)
    snr = R.A["snr_per_pct"]
    s.chart(7.2, 1.6, 5.5, 4.0, dict(type="bar", cats=["Vth", "gm", "Id(4V)", "BV"], series=[(k, [round(x, 2) for x in v]) for k, v in snr.items()], colors=[NAVY, CORAL, TEAL], title="1 % 변화의 신호 ÷ 가정 잡음 (웨이퍼 1장)", numfmt="0.00", fs=12, ymax=1.0, ymin=0), name="신호 대 잡음")
    bullets(s, 0.6, 4.1, 6.4, 2.7, ["Vth: 산화막 +24.7 mV/%, 도즈 +19.0 mV/%, 에피 −2.4 mV/%", "BV: 에피 −0.23 V/%가 압도적", "웨이퍼 1장에서는 대부분 신호가 잡음의 0.5배 이하, 가장 큰 값도 0.78 (에피→BV)"], size=14, space=6)
    s.text(7.2, 5.65, 5.5, 1.2, "그래서 한 번의 측정으로는 작은 이탈을 가릴 수 없고, 평균을 낼수록 √N으로 개선된다.", size=14, color=INK)
    s = frame(deck, "함수의 모양: 선형으로는 부족하다", S3, "선형·2차 모형의 설명력 (R² / RMSE)", notes=N("3.5 함수의 모양: 선형성과 비선형성"))
    lin = R.A["lin"]
    rows = []
    for nm, lab, scale, f_ in (("Vth", "Vth (mV)", 1000, "{:.1f}"), ("ln gm", "gm (%)", 100, "{:.2f}"), ("ln Id(4V)", "Id(4V) (%)", 100, "{:.1f}"), ("BV", "BV (V)", 1, "{:.2f}")):
        rows.append([lab] + [f"{lin[nm][k][0]:.3f} / " + f_.format(lin[nm][k][1] * scale) for k in ("raw_core", "phys_core", "phys_all", "quad_all")])
    s.table(0.6, 1.75, 12.1, [1.5, 2.6, 2.6, 2.6, 2.6], ["출력", "원 입력 선형 (코어)", "변환 입력 선형 (코어)", "변환 입력 선형 (전체)", "2차 모형 (전체)"], rows, size=14, aligns=["l", "c", "c", "c", "c"], fills={(2, 3): CORAL_L, (2, 4): CORAL_L, (3, 3): CORAL_L, (0, 1): AMBER_L}, max_h=2.4)
    card(s, 0.6, 4.2, 3.9, 2.6, "코어 안에서는 가산적", [f"선형이 Vth의 {100 * lin['Vth']['raw_core'][0]:.1f} %, gm의 {100 * lin['ln gm']['raw_core'][0]:.1f} %, BV의 {100 * lin['BV']['raw_core'][0]:.1f} % 설명"], size=14, hsize=16)
    card(s, 4.7, 4.2, 3.9, 2.6, "그래도 오차는 크다", [f"선형의 Vth 오차 약 {lin['Vth']['raw_core'][1] * 1000:.0f} mV는 요구(25 mV)의 두 배 이상. 전체로 넓히면 Id 설명력 {100 * lin['ln Id(4V)']['phys_all'][0]:.0f} %, BV 오차 {lin['BV']['phys_all'][1]:.1f} V"], color=CORAL, size=14, hsize=16)
    card(s, 8.8, 4.2, 3.9, 2.6, "결론: 변환 + 비선형", ["입력 변환(√도즈, ln 에피)으로 BV 코어 설명력 0.987 → 0.996. 2차로도 Id는 16 %로 나쁨. 노브 간 상호작용도 무시할 수 없다 (더한 예측과 실제의 차이 표준편차 86 mV)"], color=NAVY, size=13, hsize=16)
    s = frame(deck, "출력 간 중복: Id(4V)는 Vth를 거쳐 정해진다", S3, notes=N("3.6 출력 간 중복"))
    pc = R.A["pca3"][0]
    s.chart(0.6, 1.7, 5.0, 4.6, dict(type="bar", cats=["첫째", "둘째", "셋째"], series=[("설명 비율 (%)", [round(100 * v, 1) for v in pc])], colors=[TEAL], numfmt="0.0", fs=14, title="Vth·gm·Id 주성분의 설명 비율 (%)", legend=False, ymax=100, ymin=0), name="주성분 분석")
    kpi(s, 6.0, 1.7, 3.3, 1.9, f"{R.sp_vi:+.2f}", f"Vth–ln Id 순위 상관\n(피어슨 {R.pe_vi:+.2f})", color=CORAL, bsize=34)
    kpi(s, 9.4, 1.7, 3.3, 1.9, f"{R.sp_gi:+.2f}", f"gm–ln Id 순위 상관\n(피어슨 {R.pe_gi:+.2f})", color=TEAL, bsize=34)
    callout(s, 6.0, 3.9, 6.7, 1.3, "Id(4V)를 예측할 때 Vth 예측값을 입력에 더하는 2단 구조의 근거", size=17)
    callout(s, 6.0, 5.4, 6.7, 1.25, "반대로 BV는 다른 출력과 상관이 작아 별도 모델이 필요하다", size=17, fill=NAVY_L)
    s = frame(deck, "신호 대 잡음과 노브의 구분 가능성", S3, "정보량이 진단의 한계를 정한다", notes=N("3.7 신호 대 잡음과 노브의 구분 가능성"))
    s.image(FIG["snr"], 0.6, 1.6, 6.3, 3.3, name="신호 대 잡음비")
    s.table(0.6, 5.05, 6.3, [1.4, 1, 1, 1, 1], ["노브 1 %", "Vth", "gm", "Id(4V)", "BV"], [[k] + [f"{x:.2f}" for x in v] for k, v in R.A["snr_per_pct"].items()], size=11, aligns=["l", "c", "c", "c", "c"], max_h=1.8)
    kpi(s, 7.2, 1.7, 2.7, 1.9, "−0.97", "Vth·gm·Id만 쓰면\n도즈-산화막 오차 상관", color=CORAL, bsize=32)
    kpi(s, 10.0, 1.7, 2.7, 1.9, "약 4 %", "그때의 도즈·산화막\n추정 정밀도 (16개 평균)", color=AMBER, bsize=32)
    kpi(s, 7.2, 3.8, 2.7, 1.9, "약 1.2 %", "BV를 함께 재면\n에피 도핑 정밀도", color=TEAL, bsize=32)
    callout(s, 10.0, 3.8, 2.7, 1.9, "서로게이트 목표 오차를 잡음의 절반으로 정한 이유", size=14)
    s.text(7.2, 5.9, 5.5, 0.9, "서로게이트의 정확도보다 입력의 정보량이 진단의 한계를 정한다.", size=15, bold=True, color=NAVY)
    s = frame(deck, "학습에 영향을 주는 특이점 5가지", S3, notes=N("3.8 학습 가능성에 영향을 주는 특이점"))
    pts = [("거의 꺼진 영역", "Vth > 3 V 샘플 21개(14 %): Id(4V)가 0.22~3.12 µA/µm로 기준의 4~60 %라 전류 신호가 약하다"), ("BV 절벽", "바디 도즈 ≤ 0.8 샘플 29개는 BV가 급락하는 구간과 가깝다. 경계 부근 점이 중요"),
           ("BV 결측 구조", "BV는 확장 샘플과 일부 코어에만 있다. 채우지 않고 BV 전용 학습 행을 따로 쓴다"), ("단일 노브 점의 쓰임", "±30 % 바깥 24개는 외삽 시험용. BV 학습에는 영역 안 점만 쓴다"),
           ("동시 이탈 구석", "도즈가 낮고 에피가 높은 구석(도즈 0.72~0.75, 에피 1.50~1.69)에서 BV가 20~27 V로 5~13 V 어긋났다")]
    for i, (h, b) in enumerate(pts):
        r_, c_ = divmod(i, 3)
        card(s, 0.6 + c_ * 4.12, 1.6 + r_ * 2.65, 3.95, 2.45, h, b, color=[CORAL, AMBER, NAVY, TEAL, CORAL][i], num=i + 1, size=13, hsize=15)
    callout(s, 8.72, 4.25, 3.95, 2.45, "이 다섯 가지가 4장의 후보 선정과 평가 방법에 그대로 반영된다", size=16)
    s = frame(deck, "EDA의 결론: 데이터가 모델에 요구하는 것", S3, "발견 → 요구", notes=N("3.9 EDA의 시사점 요약"))
    pairs = [("샘플이 적다 (영역 안 143개, BV 64개)", "소량 데이터에 일반화가 좋은 모델, 과적합 위험이 큰 모델은 엄격히 검증"), ("매끄럽고 약한 비선형, 노브 간 상호작용", "비선형을 학습하되 매끄러움을 가정하는 GP 계열, 입력 변환"),
             ("Vth–Id 중복이 크다 (순위 상관 −0.93)", "Id를 Vth 예측에 조건부로 예측하는 2단 구조"), ("BV는 에피가 지배, 결측 구조", "BV를 별도 모델로, BV가 있는 점만으로 학습"),
             ("진단은 \"구분 불가\"를 판정해야 한다", "예측과 함께 믿을 만한 불확실도를 내는 모델"), ("영역 밖(특히 BV 절벽)에서는 틀린다", "학습 영역 규칙과 영역 밖 거절, 외삽·사후 검증으로 한계 확인"),
             ("측정 잡음이 신호와 비슷하다", "모델 오차 목표를 잡음의 절반으로, 잡음 학습의 안정성 확인"), ("Jetson에 배포해야 한다", "NumPy만으로 추론 가능, 1점 ms 단위")]
    for i, (a, b) in enumerate(pairs):
        y = 1.55 + i * 0.66
        s.rect(0.6, y, 5.6, 0.58, fill=CORAL_L, radius=0.08)
        s.text(0.7, y, 5.4, 0.58, a, size=13, color=INK, valign="m")
        arrow(s, 6.3, y + 0.29, 6.8, y + 0.29, color=GRAY)
        s.rect(6.9, y, 5.8, 0.58, fill=TEAL_L, radius=0.08)
        s.text(7.0, y, 5.6, 0.58, b, size=13, color=INK, valign="m")
