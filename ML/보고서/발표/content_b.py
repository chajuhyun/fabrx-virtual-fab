"""슬라이드 내용 2부: 4 후보 선정, 5 평가 방법, 6 후보 비교, 7 과적합"""
import numpy as np

from ppt_kit import *   # noqa

S4, S5, S6, S7 = "4 후보 선정", "5 평가 방법", "6 후보 비교", "7 과적합"
NAMES = R.NAMES
TARGET = R.TARGET
OUTS = R.OUTS
met = R.met


def model_fills(vals_by_row, cols, thr=True):
    """vals_by_row[i][j] 숫자 -> 요구 이내 연한 초록, 초과 연한 빨강"""
    f = {}
    for i, row in enumerate(vals_by_row):
        for j, v in enumerate(row):
            if v is None or not np.isfinite(v):
                continue
            f[(i, j + 1)] = TEAL_L if v <= TARGET[cols[j]] else CORAL_L
    return f


def cmp_rows(test, outs=(0, 1, 2, 3), check=True):
    rows, vals = [], []
    for m in NAMES:
        rows.append([m] + [R.cell(met(m, test, j), j, check=check) for j in outs])
        vals.append([met(m, test, j) for j in outs])
    return rows, vals


def build_b(deck):
    # ================================================================ 4 후보 선정
    deck.section("4 후보 선정")
    divider(deck, 4, "모델 후보의 선정", "EDA의 요구에 맞춘 16종 후보와 선정 원칙", notes=N("4. 모델 후보의 선정"))
    s = frame(deck, "후보를 고른 네 가지 원칙", S4, "EDA에서 나온 요구에 맞춰 후보군을 구성했다", notes=N("4.1 선정 원칙"))
    pr = [("기준선", "단순한 모델(선형, 2차 다항)로 문제의 난이도를 가늠한다", TEAL), ("소량 데이터에 강한 GP 계열", "입력 변환, 2단 구조, 잡음항 범위, BV 입력 방식, 추세 결합, 다중출력 등 여러 변형", NAVY),
          ("일반 대안과 최신 기법", "신경망 앙상블, 트리 부스팅, NVIDIA PhysicsNeMo, 딥 GP, 사전학습 표 데이터 모델(TabPFN): GP가 정말 최선인지 확인", CORAL), ("하이브리드", "두 모델을 결합해 단독 모델의 약점을 보완할 수 있는지 본다", AMBER)]
    for i, (h, b, c) in enumerate(pr):
        r_, c_ = divmod(i, 2)
        card(s, 0.6 + c_ * 6.15, 1.65 + r_ * 2.7, 5.95, 2.5, h, b, color=c, num=i + 1, size=17, hsize=19)
    cand = [r_ for r_ in _cand()]
    for part, (lo, hi) in enumerate([(0, 8), (8, 16)]):
        s = frame(deck, f"후보 모델 16종 ({part + 1}/2)", S4, "번호는 이후 모든 표와 그림에서 같다", notes=N("4.2 후보 목록") if part == 0 else "")
        rows = cand[lo:hi]
        fills = {}
        for i, r_ in enumerate(rows):
            if r_[0] in ("2", "13"):
                fills[(i, None)] = TEAL_L
        s.table(0.6, 1.7, 12.1, [0.55, 2.2, 1.1, 5.1, 3.1], ["번호", "이름", "계열", "구성", "넣은 이유"], rows, size=13, fills=fills, aligns=["c", "l", "l", "l", "l"], max_h=5.2)
        if part == 0:
            s.text(0.6, 6.75, 12.1, 0.3, "연한 초록: 최종 채택(2번 기본 모드, 13번 고정밀 모드)", size=10, color=GRAY)
        else:
            s.text(0.6, 6.75, 12.1, 0.3, "연한 초록: 13번 = 최종 고정밀 모드", size=10, color=GRAY)
    s = frame(deck, "후보의 계열 구성과 제외한 후보", S4, notes=N("4.2 후보 목록"))
    s.chart(0.6, 1.6, 5.6, 5.0, dict(type="doughnut", cats=["GP 계열 7", "사전학습 4", "신경망 2", "하이브리드 2", "트리 1"], series=[("후보", [7, 4, 2, 2, 1])], colors=[TEAL, NAVY, CORAL, AMBER, GRAY], title="16종의 계열", numfmt="0", fs=13), name="후보 계열")
    card(s, 6.5, 1.6, 6.2, 1.85, "제외: 신경 연산자(FNO 등)", "NVIDIA의 유체·기상용 모델은 공간 장을 예측하는 모델이라, 노브 3개에서 숫자 4개를 내는 이 문제와 맞지 않는다", color=CORAL, size=13, hsize=15)
    card(s, 6.5, 3.6, 6.2, 1.5, "제외: TabPFN 2.5 이상", "계정과 키가 필요해 시험하지 않았다. v2 가중치는 로그인 없이 쓸 수 있다", color=AMBER, size=13, hsize=15)
    card(s, 6.5, 5.25, 6.2, 1.45, "초기 비교 6종은 별도", "선형, 2차 다항, GP, GP+변환, 2단 GP, DNN 앙상블은 서로게이트평가.md에 따로 기록", color=NAVY, size=12, hsize=15)

    # ================================================================ 5 평가 방법
    deck.section("5 평가 방법")
    divider(deck, 5, "평가 방법", "같은 데이터, 같은 분할, 6가지 시험", notes=N("5. 평가 방법"))
    s = frame(deck, "공정한 비교: 같은 데이터, 같은 분할", S5, "학습 영역 안 대량 실행 143개(BV 64개)가 평가 대상, 단일 노브 점은 항상 학습에 포함", notes=N("5. 평가 방법"))
    s.text(0.6, 1.7, 8.3, 0.4, "5-겹 교차검증: 접힘마다 새로 학습하고, 빼 둔 접힘만 예측한다", size=16, bold=True, color=NAVY)
    for r_ in range(5):
        y = 2.25 + r_ * 0.62
        s.text(0.6, y, 1.3, 0.5, f"접힘 {r_ + 1}", size=14, color=GRAY, valign="m")
        for c_ in range(5):
            s.rect(1.95 + c_ * 1.35, y, 1.28, 0.5, fill=CORAL if c_ == r_ else TEAL, radius=0.06)
            s.text(1.95 + c_ * 1.35, y, 1.28, 0.5, "시험" if c_ == r_ else "학습", size=13, bold=True, color=WHITE, align="c", valign="m", check=False)
    s.rect(1.95, 5.45, 6.67, 0.55, fill=NAVY_L, radius=0.06)
    s.text(1.95, 5.45, 6.67, 0.55, "+ 단일 노브 점은 항상 학습에 포함 (영역 밖 점의 BV는 제외)", size=14, bold=True, color=NAVY, align="c", valign="m")
    card(s, 9.2, 1.7, 3.5, 2.3, "분할을 바꿔 반복", "분할을 바꿔 2회 (느린 모델은 1회)", color=TEAL, size=14, hsize=16)
    card(s, 9.2, 4.2, 3.5, 2.5, "모든 후보가 공유", "같은 평가 도구(공통.py)로 같은 점을 예측해 비교", color=NAVY, size=14, hsize=16)
    s = frame(deck, "평가 시험 6종", S5, "각 시험이 보는 것이 다르다", notes=N("5. 평가 방법"))
    rows = [["① 교차검증", "대량 실행 샘플을 5개 접힘으로 나눠 분할을 바꿔 2회 반복(느린 모델은 1회). 접힘마다 새로 학습하고 보지 않은 점만 예측", "영역 안 보간 정확도"],
            ["② 단일 노브 외삽", "±30 % 바깥 단일 노브 점 24개(BV 13개)를 학습에서 빼고 예측", "영역 바깥으로 얼마나 번지는가"],
            ["③ 방향별 외삽", "확장 팔 하나(에피−, 산화막− 등)를 그 방향의 단일 노브 점까지 통째로 빼고 예측", "한 번도 본 적 없는 방향에서의 정확도"],
            ["④ 사후 검증", "첫 배치(1~120번)로 학습하고 나중에 계산한 둘째 배치 23개를 예측", "새 구간으로 넓힐 때의 기대 오차 (진짜 시험)"],
            ["⑤ 잡음 학습", "학습 목표값에 가정 측정 잡음을 입혀 학습, 잡음 없는 값으로 평가", "잡음이 낀 데이터에서의 안정성"],
            ["⑥ 불확실도 신뢰성", "교차검증에서 실제 오차가 ±2σ 안에 든 비율과 오차÷σ의 RMS", "불확실도가 믿을 만한가 (이상적: 95 %, 1.00)"]]
    s.table(0.6, 1.7, 12.1, [1.9, 6.3, 3.9], ["시험", "방법", "무엇을 보는가"], rows, size=14, bolds={(i, 0): True for i in range(6)}, max_h=5.1)
    s = frame(deck, "지표와 요구 성능", S5, "표의 ✔는 요구 성능 이내", notes=N("5. 평가 방법"))
    mets = [("RMSE", "오차를 제곱해 평균한 뒤 루트\n큰 오차를 더 무겁게 본다"), ("MAE", "오차 절댓값의 평균\n평균적으로 얼마나 틀리나"), ("95 % 분위수", "오차가 작은 쪽부터 95 %가\n이 값 이하"), ("최대 오차", "가장 크게 틀린 경우\n최악의 경우")]
    for i, (h, b) in enumerate(mets):
        card(s, 0.6 + i * 3.08, 1.65, 2.9, 2.0, h, b, color=[TEAL, NAVY, CORAL, AMBER][i], size=14, hsize=17)
    s.text(0.6, 3.95, 7.0, 0.4, "단위와 요구 성능", size=16, bold=True, color=NAVY)
    s.table(0.6, 4.4, 7.0, [1.6, 1.6, 2.0, 1.8], ["출력", "오차 단위", "가정 측정 잡음", "요구 성능"], [["Vth", "mV", "50 mV", "25 mV"], ["gm", "% (로그 환산)", "5 %", "2.5 %"], ["Id(4V)", "% (로그 환산)", "5 %", "2.5 %"], ["BV", "V", "0.3 V", "0.15 V"]],
            size=13, aligns=["l", "c", "c", "c"], fills={(i, 3): TEAL_L for i in range(4)}, max_h=2.4)
    callout(s, 8.0, 3.95, 4.7, 2.7, "느린 모델(딥 GP, MLP 앙상블)은 시간 때문에 일부 시험을 생략했다. 모델 비교 코드는 ML/ML 비교/에 있다.", size=15, bold=False)

    # ================================================================ 6 후보 비교
    deck.section("6 후보 비교")
    divider(deck, 6, "결과 1: 후보 모델 비교", "교차검증, 일반화, 잡음 학습, 불확실도, 시간", notes=N("6. 결과 1: 후보 모델 비교"))
    rows, vals = cmp_rows("cv")
    s = frame(deck, "교차검증: GP 계열이 요구를 통과한다", S6, "RMSE (✔ = 요구 성능 이내; Vth mV, gm %, Id %, BV V)", notes=N("6.1 교차검증"))
    s.table(0.6, 1.7, 12.1, [3.6, 2, 2, 2, 2], ["모델"] + OUTS, rows, size=11, aligns=["l", "c", "c", "c", "c"], fills=model_fills(vals, [0, 1, 2, 3]), max_h=5.2)
    s = frame(deck, "교차검증 오차를 요구 성능으로 나눈 값", S6, "점선(1) 이하가 통과, 로그 축", notes="")
    s.image(FIG["cmp"], 0.6, 1.5, 12.1, 4.2, name="후보별 교차검증 오차")
    ok3 = [m for m in NAMES if all(met(m, "cv", j) is not None and met(m, "cv", j) <= TARGET[j] for j in range(3))]
    kpi(s, 0.6, 5.85, 3.9, 1.1, f"{len(ok3)}종", "Vth·gm·Id 모두 통과", color=TEAL, bsize=22, lsize=11)
    kpi(s, 4.7, 5.85, 3.9, 1.1, "13번만", "BV 요구(0.15 V) 통과", color=NAVY, bsize=22, lsize=11)
    kpi(s, 8.8, 5.85, 3.9, 1.1, "0.16 V", "2번·4번은 BV 근접", color=AMBER, bsize=22, lsize=11)
    s = frame(deck, "교차검증 해석: 무엇이 왜 나빴나", S6, notes="")
    cs = [("다중출력 GP", "출력 간 상관을 배우려다 Id의 강한 비선형을 놓쳐 Id가 9 %. 2단 구조가 단순 다중출력보다 낫다", CORAL), ("딥 GP", "깊게 만든 이득이 없고(Vth 12.6 mV, Id 13.9 %) 평가에 약 940초. 이 문제는 매끄러운 3차원 함수라 필요 없다", AMBER),
          ("TabPFN 단독·신경망", "Id에서 5~9 %로 요구(2.5 %)를 넘는다", NAVY), ("LightGBM", "가장 나빴다 (Vth 108 mV)", GRAY), ("BV", "13번(GP+TabPFN)만 요구를 만족. 2번과 4번이 0.16 V로 근접", TEAL)]
    for i, (h, b, c) in enumerate(cs):
        r_, c_ = divmod(i, 3)
        card(s, 0.6 + c_ * 4.12, 1.6 + r_ * 2.65, 3.95, 2.45, h, b, color=c, num=i + 1, size=14, hsize=16)
    callout(s, 8.72, 4.25, 3.95, 2.45, "GP를 포함하지 않은 계열은 모두 Id(4V)에서 요구를 넘는다", size=16)

    rows = []
    vals = []
    for m in NAMES:
        e = [met(m, "extrap", j) for j in range(3)]
        p_ = [met(m, "posthoc", j) for j in range(4)]
        rows.append([m] + [R.cell(v, j, check=False) for j, v in enumerate(e)] + [R.cell(v, j) for j, v in enumerate(p_)])
        vals.append(p_)
    s = frame(deck, "일반화: 외삽과 사후 검증", S6, "단일 노브 외삽 RMSE (Vth mV, gm %, Id %)와 사후 검증 RMSE (✔ = 요구 이내)", notes=N("6.2 일반화: 외삽, 방향별 외삽, 사후 검증"))
    fl = {}
    for i, v in enumerate(vals):
        for j, x in enumerate(v):
            if x is not None and np.isfinite(x):
                fl[(i, 4 + j)] = TEAL_L if x <= TARGET[j] else CORAL_L
    s.table(0.6, 1.75, 12.1, [3.2, 1.2, 1.2, 1.2, 1.3, 1.3, 1.3, 1.3], ["모델", "외삽 Vth", "외삽 gm", "외삽 Id", "사후 Vth", "사후 gm", "사후 Id", "사후 BV"], rows, size=11, aligns=["l"] + ["c"] * 7, fills=fl, max_h=5.2)
    s = frame(deck, "일반화 해석", S6, notes="")
    card(s, 0.6, 1.6, 4.0, 4.9, "단일 노브 외삽", ["GP 계열(1·2·14·15·16번): Vth 오차 26~27 mV로 가장 작다", "TabPFN 단독 131 mV, 딥 GP 193 mV, LightGBM 490 mV", "TabPFN은 목표값 범위를 구간으로 나눠 확률을 내는 구조라 본 값의 범위를 벗어난 외삽에 약하다"], color=TEAL, size=14, hsize=17, body_bullet=True)
    card(s, 4.75, 1.6, 4.0, 4.9, "사후 검증", ["GP 계열의 Vth 오차는 7.6~10.3 mV로 요구 만족", "신경망(MLP, PhysicsNeMo)은 gm과 Id가, LightGBM은 모든 출력이 요구를 넘었다", "딥 GP도 Vth 31 mV로 초과"], color=NAVY, size=14, hsize=17, body_bullet=True)
    card(s, 8.9, 1.6, 3.8, 4.9, "BV는 모두 초과", ["둘째 배치가 에피 0.3~0.5, 1.5~1.7 같은 극단에 치우쳐 있었다", "첫 배치에는 그 구간의 점이 적었다", "→ 8장의 영역 규칙 발견으로 이어진다"], color=CORAL, size=14, hsize=17, body_bullet=True)
    arms_rows, arms_fill = [], {}
    for i, m in enumerate(NAMES):
        a = R.CMP[m].get("arms") or {}
        if not a:
            arms_rows.append([m, "(미실시)", "", "", "", ""])
            continue
        vm = np.mean([a[k][0]["rmse"] for k in a if a[k]])
        arms_rows.append([m, R.num(a["에피−"][0]["rmse"], 1), R.num(a["에피−"][3]["rmse"], 2), R.num(a["산화막−"][1]["rmse"], 2), R.num(a["산화막−"][0]["rmse"], 1), R.num(vm, 1)])
    s = frame(deck, "방향별 외삽: 본 적 없는 방향에서의 정확도", S6, "확장 팔 하나를 통째로 빼고 예측 (Vth mV, BV V, gm %)", notes=N("6.2 일반화: 외삽, 방향별 외삽, 사후 검증"))
    s.table(0.6, 1.75, 8.0, [3.0, 1.0, 1.0, 1.1, 1.1, 1.2], ["모델", "에피− Vth", "에피− BV", "산화막− gm", "산화막− Vth", "5팔 Vth 평균"], arms_rows, size=11, aligns=["l"] + ["c"] * 5, fills={(12, None): TEAL_L, (1, 2): CORAL_L}, max_h=5.2)
    card(s, 8.9, 1.75, 3.8, 2.5, "가장 어려운 방향: 에피 감소", "2번: Vth 15.6 mV. 모든 모델이 팔을 빼면 나빠진다", color=CORAL, size=14, hsize=16)
    card(s, 8.9, 4.4, 3.8, 2.3, "2번의 약점", "BV 입력을 변환하지 않아 에피− 방향 BV 오차가 6.8 V (15번은 2.1 V). 영역 규칙으로 막는다", color=AMBER, size=13, hsize=16)
    rows, vals = cmp_rows("noise1")
    s = frame(deck, "잡음을 입힌 학습", S6, "학습 목표값에 가정 측정 잡음(1배)을 입혀 학습한 뒤 잡음 없는 값으로 평가한 RMSE", notes=N("6.3 잡음을 입힌 학습"))
    s.table(0.6, 1.75, 7.6, [3.4, 1.5, 1.2, 1.4, 1.3], ["모델"] + OUTS, rows, size=11, aligns=["l"] + ["c"] * 4, fills=model_fills(vals, [0, 1, 2, 3]), max_h=5.2)
    card(s, 8.5, 1.75, 4.2, 2.3, "신경망·트리는 무너진다", "MLP Vth 83 mV, PhysicsNeMo Vth 88 mV", color=CORAL, size=14, hsize=16)
    card(s, 8.5, 4.2, 4.2, 2.5, "GP 계열도 나빠진다", "Vth 21.6 mV (깨끗한 학습은 2.2 mV). 1번은 잡음항 상한이 낮아 gm 4.2 %, 2번은 상한을 1.0으로 넓혀 1.36 %", color=AMBER, size=13, hsize=16)
    s = frame(deck, "잡음 학습 해석", S6, notes="")
    callout(s, 0.6, 1.7, 12.1, 1.5, "최종 모델은 잡음 없는 TCAD 값으로 학습하고, 측정 잡음은 진단의 가능도에서 반영한다. 그래서 이 시험은 \"실측 데이터로 다시 학습할 때의 위험\"을 보여 주는 참고 자료다.", size=18)
    for i, (h, b, c) in enumerate([("신경망·트리", "소규모 잡음 데이터에 취약", CORAL), ("GP, 잡음항 상한 1e-2 (1번)", "잡음을 따라 곡선을 그려 gm이 4.2 %로 악화", AMBER), ("GP, 잡음항 상한 1.0 (2번)", "상한을 넓혀 gm 1.36 %로 완화", TEAL)]):
        card(s, 0.6 + i * 4.12, 3.5, 3.95, 3.0, h, b, color=c, size=16, hsize=16)
    rows = []
    for m in NAMES:
        r_ = [m]
        for j in range(4):
            c_, z_ = met(m, "cv", j, "cov2"), met(m, "cv", j, "zrms")
            r_.append("-" if c_ is None or z_ is None or not np.isfinite(c_) or not np.isfinite(z_) else f"{100 * c_:.0f} % / {z_:.2f}")
        rows.append(r_)
    s = frame(deck, "불확실도의 신뢰성: ±2σ 포함률 / 오차÷σ의 RMS", S6, "이상적 95 % / 1.00, 오차÷σ가 클수록 과신", notes=N("6.4 불확실도의 신뢰성"))
    fl = {}
    for i, m in enumerate(NAMES):
        for j in range(4):
            c_, z_ = met(m, "cv", j, "cov2"), met(m, "cv", j, "zrms")
            if c_ is None or z_ is None or not np.isfinite(c_):
                continue
            fl[(i, j + 1)] = CORAL_L if z_ > 2 else (TEAL_L if 0.8 <= z_ <= 1.3 and c_ >= 0.93 else (AMBER_L if (z_ > 1.3 or z_ < 0.8) else None))
    fl = {k: v for k, v in fl.items() if v}
    s.table(0.6, 1.7, 12.1, [3.6, 2, 2, 2, 2], ["모델"] + OUT_NAMES(), rows, size=11, aligns=["l"] + ["c"] * 4, fills=fl, max_h=5.2)
    s.text(0.6, 6.8, 12.1, 0.3, "초록: 정직 (포함률 93 % 이상, 오차÷σ 0.8~1.3), 주황: 과신 또는 과보수, 빨강: 심한 과신 (오차÷σ 2 초과)", size=10, color=GRAY)
    s = frame(deck, "불확실도 그림과 세 가지 유형", S6, "별표가 이상적인 점, 오른쪽 아래일수록 과신", notes="")
    s.image(FIG["unc"], 0.6, 1.45, 12.1, 3.4, name="불확실도 신뢰성")
    card(s, 0.6, 5.0, 3.95, 1.9, "과신: 신경망 앙상블", "포함률 15~76 %, 오차÷σ 최대 21배. 판정 근거로 쓸 수 없다", color=CORAL, size=13, hsize=15)
    card(s, 4.7, 5.0, 3.95, 1.9, "과보수: 딥 GP", "포함률 99~100 %, 오차÷σ 0.4~0.7. 지나치게 보수적", color=AMBER, size=13, hsize=15)
    card(s, 8.8, 5.0, 3.9, 1.9, "정직: TabPFN, 보정한 GP", "TabPFN 97~99 %. GP는 배율을 곱하면 94~98 %. 13번은 BV 94 %", color=TEAL, size=13, hsize=15)
    s = frame(deck, "계산 시간과 배포 형태", S6, "GP는 NumPy 행렬 연산만으로 빠르게, float64로만", notes=N("6.5 계산 시간과 배포 형태"))
    secs = [round(R.CMP[m]["seconds"]) for m in NAMES]
    s.chart(0.6, 1.55, 6.2, 5.3, dict(type="barh", cats=[m.split(" ", 1)[0] + " " + m.split(" ", 1)[1][:12] for m in NAMES], series=[("초", secs)], colors=[TEAL], numfmt="0", fs=11, title="후보별 평가 전체 소요 시간 (초)", legend=False), name="평가 시간")
    sp = R.SPD
    s.table(7.1, 1.7, 5.6, [2.6, 1.4, 1.6], ["방식", "1점 지연", "10만 점"], [["GP sklearn", f"{sp['GP sklearn']['ms_per_call_1pt']:.2f} ms", f"{sp['GP sklearn']['sec_100k']:.2f} 초"],
                                                                         ["GP NumPy (float64)", f"{sp['GP NumPy(float64)']['ms_per_call_1pt']:.2f} ms", f"{sp['GP NumPy(float64)']['sec_100k']:.2f} 초"],
                                                                         ["GP NumPy (float32)", f"{sp['GP NumPy(float32)']['ms_per_call_1pt']:.2f} ms", f"{sp['GP NumPy(float32)']['sec_100k']:.2f} 초"],
                                                                         ["MLP 앙상블 NumPy", f"{sp['MLP 앙상블 NumPy']['ms_per_call_1pt']:.2f} ms", f"{sp['MLP 앙상블 NumPy']['sec_100k']:.2f} 초"],
                                                                         ["GP torch CPU (평균만)", f"{sp['GP torch(cpu, 평균만)']['ms_per_call_1pt']:.2f} ms", f"{sp['GP torch(cpu, 평균만)']['sec_100k']:.2f} 초"]],
            size=12, aligns=["l", "c", "c"], fills={(1, None): TEAL_L, (2, None): CORAL_L}, max_h=2.6)
    bullets(s, 7.1, 4.45, 5.6, 2.45, [f"NumPy 구현은 sklearn과 평균 {sp['np_vs_sklearn_max_mean_diff']:.0e}, 불확실도 {sp['np_vs_sklearn_max_std_diff']:.0e}까지 일치", f"float32는 최대 {sp['GP NumPy(float32)']['max_diff']:.2f}까지 어긋나 GP는 float64로만 계산", "TabPFN 계열은 GPU·torch가 필요하고 1만 점에 약 9분이라 탐색 단계에는 쓸 수 없다"], size=13, space=5)

    # ================================================================ 7 과적합
    deck.section("7 과적합")
    divider(deck, 7, "결과 2: 과적합 분석", "외우는가, 보간하는가", notes=N("7. 결과 2: 과적합 분석"))
    s = frame(deck, "과적합은 학습 오차와 검증 오차를 함께 본다", S7, "13종 대상, 5-겹 교차검증(분할 시드 0), 접힘마다 모델을 한 번만 학습", notes=N("7. 결과 2: 과적합 분석"))
    s.rect(0.6, 1.8, 5.8, 2.6, fill=TEAL_L, radius=0.12)
    s.text(0.8, 1.9, 5.4, 0.5, "학습 오차", size=20, bold=True, color=NAVY)
    s.text(0.8, 2.5, 5.4, 1.8, "모델이 자기가 본 학습 점을 다시 예측한 오차", size=16)
    s.rect(6.9, 1.8, 5.8, 2.6, fill=CORAL_L, radius=0.12)
    s.text(7.1, 1.9, 5.4, 0.5, "검증 오차", size=20, bold=True, color=NAVY)
    s.text(7.1, 2.5, 5.4, 1.8, "학습에 쓰지 않은(보지 않은) 점에 대한 오차", size=16)
    s.text(0.6, 4.6, 12.1, 0.5, "같은 모델 한 번으로 두 오차를 모두 구한다 → 간극이 외운 정도를 보여 준다", size=17, bold=True, color=NAVY)
    callout(s, 0.6, 5.3, 12.1, 1.4, "14~16번은 13번의 변형이거나 BV 입력 방식 비교라 과적합 분석에서 제외했다 (대상 1~13번)", size=16, fill=NAVY_L)
    rows, fl = [], {}
    for i, m in enumerate(sorted(R.OVF, key=lambda n: int(n.split()[0]))):
        r_ = [m]
        for j in range(4):
            t, v = R.OVF[m]["train"][j], R.OVF[m]["val"][j]
            r_.append(f"{t:.3g} / {v:.3g} ({v / t:.1f}배)" if t > 0 else "-")
            fl[(i, j + 1)] = TEAL_L if v <= TARGET[j] else CORAL_L
        rows.append(r_)
    s = frame(deck, "학습 오차 / 검증 오차", S7, "RMSE, 괄호는 검증÷학습. 색은 검증 오차가 요구 이내(초록)인지 초과(빨강)인지", notes="")
    s.table(0.6, 1.7, 12.1, [2.7, 2.35, 2.35, 2.35, 2.35], ["모델"] + OUTS, rows, size=11, aligns=["l"] + ["c"] * 4, fills=fl, max_h=5.2)
    s = frame(deck, "모델별 학습 오차와 검증 오차", S7, "로그 축, 점선은 요구 성능", notes="")
    s.image(FIG["ovf"], 0.6, 1.5, 8.6, 5.4, name="학습 오차와 검증 오차")
    bullets(s, 9.5, 1.7, 3.2, 5.0, ["파랑: 학습 오차, 빨강: 검증 오차", "GP(1·2·3·13번): Id·BV의 학습 오차가 0에 가깝다", "그러나 검증 오차 자체는 가장 낮다", "LightGBM, MLP, PhysicsNeMo는 간극과 검증 오차가 모두 크다"], size=14, space=8)
    s = frame(deck, "읽는 법: 비율만 보면 오해한다", S7, notes=N("7.1 읽는 법: 비율만 보면 오해한다"))
    callout(s, 0.6, 1.65, 12.1, 1.3, "이 데이터는 잡음 없는 TCAD 값이라 GP는 학습 점을 거의 정확히 지나가는 것이 정상이다 (보간)", size=18)
    card(s, 0.6, 3.25, 5.95, 3.4, "과적합을 가르는 기준 ①", "검증 오차가 다른 모델보다 낮은가", color=TEAL, num=1, size=20, hsize=19)
    card(s, 6.75, 3.25, 5.95, 3.4, "과적합을 가르는 기준 ②", "보지 않은 점에서 오차가 요구 성능 안인가", color=NAVY, num=2, size=20, hsize=19)
    s = frame(deck, "세 가지 유형", S7, notes=N("7.2 세 가지 유형"))
    card(s, 0.6, 1.6, 3.95, 4.95, "정상적인 보간", ["GP 계열 (1·2·13번)", "Id·BV 학습 오차는 0에 가깝고 검증 오차는 Id 1.0 %, BV 0.13~0.19 V로 가장 낮다", "gm은 학습 0.48 % / 검증 0.55 %로 거의 같다: 남은 오차는 데이터의 요동(오차 바닥)"], color=TEAL, size=13, hsize=17, body_bullet=True)
    card(s, 4.7, 1.6, 3.95, 4.95, "진짜 과적합", ["LightGBM: Vth 학습 14 mV / 검증 114 mV (8배)", "MLP·PhysicsNeMo: Id 학습 0.15~0.25 % / 검증 5~6 % (25~34배)", "다중출력 GP: Id 학습 0.008 % / 검증 9 %", "추세+GP: BV 학습 0.0004 V / 검증 0.25 V (632배)"], color=CORAL, size=13, hsize=17, body_bullet=True)
    card(s, 8.8, 1.6, 3.9, 4.95, "과소적합", ["딥 GP: Vth 학습 오차가 이미 6.7 mV", "TabPFN: Id 학습 오차가 5 %대", "학습 점조차 충분히 맞히지 못한다", "비율은 1.2~3배로 작지만 둘 다 크다"], color=AMBER, size=13, hsize=17, body_bullet=True)
    s = frame(deck, "13번(GP+TabPFN)은 외우지도, 못 맞히지도 않는다", S7, notes=N("7.2 세 가지 유형"))
    for i, (b, l) in enumerate([("0.88 / 2.14", "Vth (mV)\n학습 / 검증"), ("0.45 / 0.55", "gm (%)\n학습 / 검증"), ("0.035 / 1.0", "Id(4V) (%)\n학습 / 검증"), ("0.00095 / 0.13", "BV (V)\n학습 / 검증")]):
        kpi(s, 0.6 + i * 3.08, 1.7, 2.88, 1.9, b, l, color=[TEAL, NAVY, CORAL, AMBER][i], bsize=24, lsize=14)
    bullets(s, 0.6, 3.95, 12.1, 2.8, ["학습 점에서는 GP의 불확실도가 매우 작아 가중 평균에서 GP가 지배하므로, 학습 오차가 GP 단독과 거의 같다", "보지 않은 점에서는 두 모델이 함께 기여해 BV 검증 오차만 더 낮아진다 (0.157 → 0.127 V)", "외우는 쪽으로도, 맞히지 못하는 쪽으로도 치우치지 않은 구조"], size=17, space=10)
    s = frame(deck, "학습 샘플 수에 따른 오차: 수확 체감", S7, "2단 GP, 5-겹 분할 1회 (이전 버전 BV 모델 기준)", notes=N("7.3 학습 샘플 수에 따른 오차 (학습 곡선)"))
    lc = [["25 %", "4.32", "0.79", "9.97", "0.31"], ["50 %", "3.44", "0.58", "3.19", "0.17"], ["75 %", "2.29", "0.57", "1.26", "0.18"], ["100 %", "2.24", "0.55", "0.98", "0.19"]]
    s.table(0.6, 1.65, 5.6, [1.4, 1, 1, 1.1, 1], ["학습 샘플", "Vth (mV)", "gm (%)", "Id (%)", "BV (V)"], lc, size=13, aligns=["c"] * 5, fills={(3, None): TEAL_L}, max_h=2.2)
    bullets(s, 6.5, 1.65, 6.2, 2.2, ["25 → 100 %: Vth 4.3 → 2.2 mV, BV 0.31 → 0.19 V", "Vth·gm은 75 % 부근, BV는 50 % 부근에서 평평해진다", "남은 BV 오차는 샘플 수보다 극단 에피 가장자리의 구조적 어려움으로 판단"], size=14, space=6)
    s.image(FIG["lc"], 0.6, 4.0, 12.1, 2.5, name="학습 곡선")
    s.text(0.6, 6.6, 12.1, 0.4, "분할 1회 결과라 3회 반복 평가와 값이 조금 다르며, 표본이 적어 해석에 여유를 두어야 한다", size=12, color=GRAY)


def OUT_NAMES():
    return OUTS


def _cand():
    return [["1", "2단 GP (변환 입력 BV)", "GP", "Vth·gm·BV 각각 GP, Id는 Vth 예측을 입력에 더한 2단 GP. 입력 [√도즈, ln 에피, 산화막], 잡음항 상한 1e-2", "처음 만든 기준 모델"],
            ["2", "2단 GP 개선", "GP", "1번 + 잡음항 상한 1.0 + BV는 원래 입력 GP", "최종 기본 모드. BV 영역 안 오차 개선"],
            ["3", "추세+GP", "GP", "2차 다항 추세를 빼고 잔차를 GP로", "추세가 외삽을 받쳐 줄지 확인"],
            ["4", "다중출력 GP", "GP", "Vth·gm·Id를 하나의 GP(출력 간 상관 학습), BV는 2번과 같음", "출력 간 상관을 직접 학습"],
            ["5", "딥 GP (2층)", "GP", "gpytorch 2층 딥 GP, 출력마다 하나", "비정상성 대응"],
            ["6", "MLP 앙상블", "신경망", "MLP(64×2, SiLU) 5개 앙상블, 한 네트워크가 4출력", "Jetson·TensorRT에 올리기 쉬움"],
            ["7", "LightGBM", "트리", "그래디언트 부스팅 트리", "참고용 비교"],
            ["8", "PhysicsNeMo FC 앙상블", "신경망", "NVIDIA PhysicsNeMo 완전연결 신경망(skip 연결, 적응형 활성) 앙상블", "NVIDIA 기술 후보"],
            ["9", "TabPFN v2", "사전학습", "소규모 표 데이터용 사전학습 Transformer, 학습 점을 문맥으로 넣어 예측", "최신 소량 데이터 모델"],
            ["10", "TabPFN+추세", "사전학습", "9번 + 다항 추세", "외삽 보완"],
            ["11", "TabPFN 2단", "사전학습", "9번에 2단 구조(Id에 Vth 입력)", "Id 개선"],
            ["12", "TabPFN 입력 앙상블", "사전학습", "서로 다른 입력 표현을 앙상블", "변환 민감도 완화"],
            ["13", "GP+TabPFN 가중 평균", "하이브리드", "2번과 11번을 불확실도 역제곱으로 가중 평균", "두 모델의 장점 결합. 최종 고정밀 모드"],
            ["14", "GP+TabPFN 잔차", "하이브리드", "GP의 교차예측 잔차를 TabPFN이 보정(스태킹)", "GP의 오차를 학습"],
            ["15", "BV 전용 변환 GP", "GP", "2번에서 BV에만 입력 변환 적용", "BV 입력 방식 비교"],
            ["16", "BV 전용 변환+ln BV", "GP", "15번에서 BV를 로그로 학습", "BV 목표 변환 비교"]]





