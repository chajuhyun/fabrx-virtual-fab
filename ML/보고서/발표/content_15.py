"""15분 발표용 덱: 상세본(95장)의 흐름을 유지하되 슬라이드마다 한 가지 메시지만. 노트 = 말할 대본(초 단위 시간 포함)"""
from ppt_kit import *   # noqa

GA = REP / "그림" / "아키텍처"
GD = REP / "그림" / "구조"
AW, AH = 8.3, 8.3 * 1220 / 2000   # 아키텍처 그림 크기


def T(sec, text):
    return f"[약 {sec}초]\n{text}"


def flow_slide(deck, sec, title, lead, img, steps, sec_t, script):
    """아키텍처 흐름 그림 + 오른쪽 번호 단계"""
    s = frame(deck, title, sec, lead, notes=T(sec_t, script))
    s.image(GA / img, 0.5, 1.6, AW, AH, name=title)
    for i, t in enumerate(steps):
        y = 1.65 + i * 1.02
        s.oval(9.05, y + 0.12, 0.55, 0.55, fill=AMBER)
        s.text(9.05, y + 0.12, 0.55, 0.55, str(i + 1), size=15, bold=True, color=WHITE, align="c", valign="m", check=False)
        s.text(9.75, y, 3.0, 0.8, t, size=13, color=INK, valign="m")
    return s


def eda_chain(deck, sec, title, fig_title, draw, caption, steps, sec_t, script):
    """왼쪽 EDA 그림, 오른쪽 데이터 → EDA → 판단 → 선택 사슬"""
    s = frame(deck, title, sec, notes=T(sec_t, script))
    s.text(0.6, 1.2, 6.9, 0.4, fig_title, size=15, bold=True, color=NAVY)
    draw(s)
    s.text(0.6, 6.15, 6.9, 0.4, caption, size=13, color=GRAY, align="c")
    cols = [GRAY, NAVY, AMBER, TEAL]
    for k, (h, b) in enumerate(steps):
        y = 1.3 + k * 1.42
        hcard(s, 7.8, y, 4.9, 1.15, h, b, color=cols[k], size=13 if k < 3 else 14, hsize=14, hw=1.05, fill=TEAL_L if k == 3 else LIGHT)
        if k < 3:
            arrow(s, 10.25, y + 1.17, 10.25, y + 1.4, color=GRAY, lw=2)
    return s


def build_15(deck):
    S0, S1, S2, S3, S4, S5, S6 = "시작", "배경", "시스템", "소자·데이터", "모델 선정", "결과", "마무리"

    # ================================================================ 시작 (약 40초)
    deck.section(S0)
    title_slide(deck, "TCAD 합성 데이터 기반\n서로게이트 모델 개발 및 선정", "AOI4184 트렌치 MOSFET → 학습 데이터 → 16종 비교 → 2단 GP",
                ["FabRx · 자율 진단·보정안 제시 가상 팹", "2026년 10월 · 모든 수치는 TCAD 합성 데이터 기준"])
    deck.slides[-1].notes = T(10, "FabRx에서 TCAD를 대신해 즉시 계산하는 서로게이트 모델을 어떻게 만들고 골랐는지 발표하겠습니다.")
    s = frame(deck, "한 줄 요약: TCAD 30분을 0.4 ms로", S0, "16종을 같은 시험으로 비교해 2단 GP를 선정했다",
              notes=T(25, "결론부터 말씀드리면, TCAD 한 번에 20~30분 걸리는 계산을 0.4 ms에 내는 2단 GP 모델을 골랐습니다. 16종 후보를 같은 데이터와 같은 시험으로 비교했고, 오차뿐 아니라 '얼마나 확신하는지'까지 믿을 수 있는 모델입니다."))
    for i, (b, l, c) in enumerate([("185점", "TCAD 학습 데이터", NAVY), ("16종", "같은 시험으로 비교한 후보", TEAL), ("0.4 ms", "서로게이트 1점\n(TCAD 20~30분)", CORAL), ("94~98 %", "불확실도 ±2σ 포함률\n(이상적 95 %)", AMBER)]):
        kpi(s, 0.6 + i * 3.08, 2.0, 2.88, 2.6, b, l, color=c, bsize=40, lsize=15)
    callout(s, 0.6, 5.0, 12.1, 1.3, "핵심: 빠르고, 정확하고, 모를 때는 모른다고 말하는 모델", size=22)
    s = frame(deck, "발표 순서", S0, notes=T(5, "순서는 이렇습니다."))
    for i, (h, b) in enumerate([("배경", "왜 서로게이트인가"), ("시스템", "FabRx 안에서의 위치"), ("소자·데이터", "AOI4184 구조와\n학습 데이터"), ("모델 선정", "16종 비교와\n선정 근거"), ("결과·진단", "정확도와\n진단 에이전트"), ("마무리", "한계와 다음 단계")]):
        card(s, 0.6 + (i % 3) * 4.12, 1.7 + (i // 3) * 2.6, 3.95, 2.35, h, b, color=[TEAL, NAVY, CORAL, AMBER, GRAY, TEAL][i], num=i + 1, size=17, hsize=20)

    # ================================================================ 배경 (약 1분)
    deck.section(S1)
    s = frame(deck, "TCAD는 정확하지만 진단에 쓰기엔 너무 느리다", S1, notes=T(35, "진단 에이전트는 측정값을 보고 '어떤 공정 조건이었으면 이 값이 나올까'를 후보 수만 개에 대해 계산합니다. 그런데 TCAD는 한 점에 20~30분이 걸립니다. 그래서 TCAD를 흉내 내는 빠른 대역 모델, 서로게이트가 필요합니다."))
    kpi(s, 0.6, 1.8, 3.8, 2.6, "20~30분", "TCAD 한 점\n(IV 5~8분 + BV 16~21분)", color=CORAL, bsize=44, lsize=15)
    kpi(s, 4.75, 1.8, 3.8, 2.6, "수만 개", "진단 한 번에\n평가할 후보 조건", color=NAVY, bsize=44, lsize=15)
    kpi(s, 8.9, 1.8, 3.8, 2.6, "0.4 ms", "서로게이트 한 점", color=TEAL, bsize=44, lsize=15)
    callout(s, 0.6, 4.8, 12.1, 1.4, "서로게이트 = TCAD를 흉내 내는 빠른 대역 모델", size=22)
    s = frame(deck, "서로게이트가 하는 일", S1, "공정 노브 3개를 넣으면 전기 특성 4개와 불확실도를 낸다",
              notes=T(30, "입력은 바디 도즈, 에피 도핑, 산화막 두께 세 가지 공정 노브입니다. 출력은 Vth, gm, Id, BV 네 가지 전기 특성과 각각의 불확실도입니다. 그리고 학습 영역 밖이면 값을 내지 않고 거절합니다."))
    flow(s, 0.6, 1.9, 12.1, 2.9, [("입력: 노브 3개", "바디 도즈\n에피 도핑\n산화막 두께"), ("서로게이트", "TCAD 결과 185점을 학습해\nTCAD 계산을 흉내 낸다\n→ 30분 걸릴 답을 즉시"), ("출력 4개 + σ", "Vth · gm\nId(4V) · BV\n+ 불확실도")], gap=0.6, size=17, hsize=18)
    callout(s, 0.6, 5.2, 12.1, 1.2, "학습 영역 밖이면 값을 내지 않고 거절한다", size=20, fill=AMBER_L)

    # ================================================================ 시스템 (약 2분 40초)
    deck.section(S2)
    s = frame(deck, "FabRx 시스템 아키텍처", S2, "4대의 장비, 서로게이트는 Jetson의 ML HTTP Service 안에 있다",
              notes=T(35, "전체 시스템입니다. 왼쪽 Unity가 가상 팹 화면이고, Gateway 서버가 요청을 받아 DB와 ROS로 작업을 나눕니다. 오른쪽 Jetson에서 서로게이트와 진단 에이전트, AOI가 돌고, 가운데 TCAD 워크스테이션이 정밀 검증을 맡습니다. 이제 흐름을 하나씩 보겠습니다."))
    s.image(GA / "전체.png", 0.5, 1.6, AW, AH, name="전체 아키텍처")
    for i, (h, b, c) in enumerate([("Unity PC", "가상 팹 화면, 승인", TEAL), ("Gateway 서버", "요청 접수, DB, ROS 중계", NAVY), ("TCAD 워크스테이션", "정밀 검증", CORAL), ("Jetson Orin Nano", "서로게이트, 진단, AOI", AMBER)]):
        hcard(s, 9.05, 1.65 + i * 1.3, 3.65, 1.15, h, b, color=c, size=12, hsize=12, hw=1.55)
    flow_slide(deck, S2, "흐름 ① 서로게이트 예측", "공정 조건을 넣으면 전기 특성을 바로 돌려준다", "서로게이트.png",
               ["Unity가 예측을 요청", "Event Gateway가 작업을 ROS로", "Surrogate Worker가 /predict 호출", "2단 GP가 결과 계산", "결과를 DB에 저장하고 화면에 표시"], 25,
               "첫째, 서로게이트 예측입니다. Unity에서 요청하면 Gateway가 ROS로 넘기고, Jetson의 워커가 ML 서비스의 predict를 부릅니다. 결과는 DB에 저장되고 화면에 바로 뜹니다.")
    flow_slide(deck, S2, "흐름 ② 진단과 보정안", "측정값으로 원인을 찾고 보정안을 낸다", "진단.png",
               ["Unity가 진단을 요청", "Gateway가 작업을 ROS로", "Diagnosis Worker가 /diagnose 호출", "에이전트가 원인 확률과 보정안 계산", "결과 저장, 화면 표시"], 15,
               "둘째, 진단도 같은 경로로 diagnose를 부릅니다. 에이전트가 무엇을 하는지는 뒤에서 자세히 보겠습니다.")
    flow_slide(deck, S2, "흐름 ③ TCAD 정밀 검증", "확신이 낮은 보정안만 TCAD로 다시 확인한다", "TCAD검증.png",
               ["DB의 TCAD 대기열에서 후보를 꺼냄", "Verification Worker가 HTTP로 검증 요청", "TCAD 계산 엔진 실행 (운영 설정 미확인)", "결과를 DB에 저장", "Unity에 결과 전달"], 20,
               "셋째, 확신이 부족한 보정안은 TCAD 대기열로 갑니다. 워커가 TCAD 서버에 검증을 요청하고 결과를 돌려받습니다. 계산 엔진의 운영 설정은 아직 확인 중입니다.")
    flow_slide(deck, S2, "흐름 ④ 승인과 다음 LOT 반영", "사람이 승인해야 공정이 바뀐다", "승인LOT.png",
               ["엔지니어가 후보를 검토", "승인을 Gateway로 전송", "승인 명령을 DB에 기록", "승인 후 반영", "다음 LOT 레시피에 적용 (유휴 시)"], 12,
               "넷째, 보정안은 엔지니어가 승인해야 다음 LOT에 반영됩니다.")
    flow_slide(deck, S2, "흐름 ⑤ AOI 외관 검사", "카메라 영상으로 부품과 결함을 판정한다", "AOI.png",
               ["IP 카메라 영상을 캡처", "미리보기 JPEG를 Unity로", "Unity가 AOI를 직접 요청 (WebSocket)", "AOI 모델이 부품·결함 추론", "결과를 ROS로 중앙 저장"], 12,
               "마지막으로 AOI는 카메라로 부품과 결함을 판정합니다. 이제 서로게이트로 들어가겠습니다.")

    # ================================================================ 소자·데이터 (약 2분 40초)
    deck.section(S3)
    s = frame(deck, "기준 소자: 벅컨버터 속 AOI4184", S3, "40 V N채널 트렌치 MOSFET",
              notes=T(25, "기준 소자는 저희가 산 벅컨버터에 들어 있는 AOI4184입니다. 40 V급 트렌치 MOSFET이고, 데이터시트 기준으로 Vth 1.7~2.6 V, BV 40 V 이상을 합격 규격으로 씁니다."))
    s.image(GD / "aoi_package.png", 0.6, 1.8, 7.4, 1.8, name="AOI4184 패키지")
    s.text(0.6, 3.7, 7.4, 0.3, "AOI4184 데이터시트 1쪽: 패키지와 회로 기호", size=11, color=GRAY)
    bullets(s, 0.6, 4.3, 7.4, 2.4, ["VDS 40 V, ID 50 A", "RDS(on) < 8 mΩ (VGS 10 V)", "gm, Id는 합격 한계 없이 진단용"], size=17, space=8)
    kpi(s, 8.4, 1.8, 4.3, 2.3, "1.7 ~ 2.6 V", "Vth 규격", color=TEAL, bsize=36, lsize=15)
    kpi(s, 8.4, 4.35, 4.3, 2.3, "≥ 40 V", "BV 규격", color=CORAL, bsize=36, lsize=15)
    s = frame(deck, "TCAD 구조: 트렌치 MOSFET 반 셀", S3, "공정 노브 3개가 학습 데이터의 입력이 된다",
              notes=T(30, "이 소자를 Silvaco ATHENA로 반 셀 구조로 만들었습니다. 노란 부분이 트렌치 게이트, 파란 선이 게이트 산화막입니다. 여기서 바디 도즈, 에피 도핑, 산화막 두께 세 가지를 바꿔 가며 데이터를 만들었습니다."))
    s.image(GD / "athena_구조.png", 0.6, 1.7, 7.6, 4.04, name="ATHENA 구조")
    s.text(0.6, 5.8, 7.6, 0.35, "노랑: 폴리 게이트 · 파랑: 게이트 산화막 · 주황: 실리콘", size=12, color=GRAY)
    for i, (h, b, c) in enumerate([("바디 도즈", "기준 7.7e12 cm⁻²", TEAL), ("에피 도핑", "기준 1.7e16 cm⁻³", NAVY), ("산화막 두께", "기준 0.06 µm", CORAL)]):
        hcard(s, 8.5, 1.7 + i * 1.45, 4.2, 1.25, h, b, color=c, size=14, hsize=15, hw=1.7)
    s = frame(deck, "구조 설계의 고비: 게이트에 도핑이 샜다", S3, "실제 공정 순서대로 하면 마스크가 필요한데, TCAD에서는 마스크가 새었다",
              notes=T(30, "구조를 만들 때 고비가 있었습니다. 실제 공정 순서대로 하면 게이트를 가리는 마스크가 필요한데, TCAD에서는 도핑이 게이트로 새어 들어갔습니다. 그래서 도핑을 먼저 하고 트렌치를 나중에 파서 마스크 자체가 필요 없게 했습니다. 최종 구조만 같으면 되는 TCAD의 표준 방법입니다."))
    flow(s, 0.6, 1.95, 12.1, 2.3, [("① 도핑 먼저", "body, source를\n평평한 실리콘에"), ("② 트렌치 식각", "도핑된 층을\n도려냄"), ("③ 산화막·폴리", "깨끗한 게이트를\n새로 채움")], gap=0.6, size=16, hsize=17)
    callout(s, 0.6, 4.6, 12.1, 1.15, "식각이 곧 마스크: 가릴 대상이 없으니 샐 일도 없다", size=20)
    s.text(0.6, 5.95, 12.1, 0.6, "근거: 최종 구조만 같으면 되는 TCAD 방법론 (실제 팹 순서는 아님)", size=14, color=GRAY)
    s = frame(deck, "학습 데이터: 188행", S3, "코어(±30 %)는 고르게, 확장은 한 노브씩 바깥으로",
              notes=T(30, "데이터는 188행입니다. 세 노브 모두 ±30 % 안인 코어 96개, 한 노브만 바깥으로 보낸 확장 50개, 노브 하나씩만 바꾼 42개입니다. BV는 계산이 오래 걸려 일부에만 있고, BV 학습 점은 88개입니다."))
    s.chart(0.6, 1.7, 5.8, 4.9, dict(type="doughnut", cats=["코어 96", "확장 50", "단일 노브 42"], series=[("행", [96, 50, 42])], colors=[TEAL, CORAL, NAVY], title="188행의 구성", labels=True, numfmt="0", fs=14), name="데이터 구성")
    kpi(s, 6.8, 1.8, 5.9, 2.2, "185점", "학습에 쓴 점 (영역 밖 3개 제외)", color=NAVY, bsize=40, lsize=15)
    kpi(s, 6.8, 4.3, 5.9, 2.2, "88점", "BV 학습 점 (BV 계산은 샘플당 16~21분)", color=CORAL, bsize=40, lsize=15)
    eda_chain(deck, S3, "EDA ①: 점은 적고, 함수는 매끄럽다", "노브 하나만 바꿨을 때의 출력", lambda s: s.image(REP / "그림" / "eda_단일노브곡선.png", 0.5, 1.75, 7.0, 3.22, name="단일 노브 곡선"),
              "점마다 TCAD 한 번 (단일 노브 + 기준값)",
              [("데이터", "영역 안 143점 (BV 64점)"), ("EDA", "노브 하나씩 바꾼 출력 곡선이 꺾임 없이 매끄럽다. 직선 근사로는 Vth 오차 57 mV"), ("판단", "적은 점으로 매끄러운 비선형 함수를 배워야 한다"), ("선택", "GP: 점 사이를 매끄럽게 이어 주고 소량 데이터에 강하다")], 30,
              "첫째, 데이터는 143점으로 적지만, 노브를 하나씩 바꾼 출력 곡선을 보면 꺾임 없이 매끄럽습니다. 다만 직선으로는 Vth 오차가 57 mV로 요구의 두 배라 비선형을 배워야 합니다. 그래서 적은 점으로 매끄러운 함수를 잘 잇는 GP를 골랐습니다.")
    eda_chain(deck, S3, "EDA ②: Id는 Vth를 따라 움직인다", "Vth와 Id(4V)의 관계", lambda s: s.image(REP / "그림" / "eda_vth_id.png", 0.9, 1.6, 6.2, 4.43, name="Vth 대 Id"),
              "대량 실행 146점, Id는 로그 축",
              [("데이터", "같은 전류 곡선에서 뽑은 Vth와 Id(4V)"), ("EDA", f"Vth가 오르면 Id가 떨어진다. 순위 상관 {R.sp_vi:+.2f}, Vth·gm·Id 변동의 {100 * R.A['pca3'][0][0]:.0f} %가 한 방향"), ("판단", "Id는 대부분 Vth를 거쳐 정해진다"), ("선택", "2단 GP: Vth 예측값을 Id 모델의 입력으로 넣는다")], 30,
              "둘째, Vth와 Id의 관계입니다. Vth가 오르면 Id가 뚜렷하게 떨어지고, 순위 상관이 −0.93입니다. 즉 Id는 대부분 Vth를 거쳐 정해집니다. 그래서 Vth를 먼저 예측하고 그 값을 Id 모델에 넣는 2단 구조를 썼습니다.")
    eda_chain(deck, S3, "EDA ③: BV는 에피 도핑이 거의 혼자 정한다", "노브와 BV의 순위 상관", lambda s: s.chart(0.6, 1.6, 6.9, 4.4, dict(type="bar", cats=["바디 도즈", "에피 도핑", "산화막 두께"], series=[("BV와의 상관", [round(R.SP[0][3], 2), round(R.SP[1][3], 2), round(R.SP[2][3], 2)])], colors=[TEAL], point_colors=[GRAY, CORAL, GRAY], numfmt="0.00", fs=14, title="BV와의 순위 상관 (−1 ~ +1)", legend=False, ymin=-1, ymax=1), name="BV 상관"),
              "에피가 진할수록 BV가 낮아진다 (−0.93)",
              [("데이터", "BV가 있는 점만 (계산이 오래 걸려 일부에만 있음)"), ("EDA", "BV와 에피의 상관 −0.93, 다른 노브와 다른 출력과는 상관이 작다"), ("판단", "BV는 IV 출력과 따로 움직이고, 데이터도 따로 있다"), ("선택", "BV 전용 GP: BV가 있는 점만으로 따로 학습")], 25,
              "셋째, BV는 에피 도핑이 거의 혼자 정합니다. 상관이 −0.93이고 다른 노브와는 거의 관계가 없습니다. BV는 계산이 오래 걸려 일부 점에만 있어서, BV만 따로 학습하는 별도 GP를 두었습니다.")
    snr = R.A["snr_per_pct"]
    eda_chain(deck, S3, "EDA ④: 측정 한 번으로는 원인을 못 가릴 수 있다", "노브 1 % 변화의 신호 ÷ 측정 잡음", lambda s: s.chart(0.6, 1.6, 6.9, 4.4, dict(type="bar", cats=["Vth", "gm", "Id(4V)", "BV"], series=[(k, [round(x, 2) for x in v]) for k, v in snr.items()], colors=[NAVY, CORAL, TEAL], numfmt="0.00", fs=13, title="1이면 신호가 잡음과 같다 (웨이퍼 1장)", ymin=0, ymax=1.0), name="신호 대 잡음"),
              "대부분 0.5 이하, 가장 큰 값도 0.78",
              [("데이터", "가정 측정 잡음: Vth 50 mV, gm·Id 5 %, BV 0.3 V"), ("EDA", "작은 공정 변화의 신호가 잡음보다 작다. 도즈와 산화막은 출력을 같은 방향으로 움직여 헷갈린다"), ("판단", "모델은 값뿐 아니라 얼마나 확실한지도 말해야 한다"), ("선택", "GP: 예측과 함께 불확실도(σ)를 낸다")], 30,
              "넷째, 측정 잡음과 비교하면 작은 공정 변화의 신호는 잡음의 절반도 안 됩니다. 도즈와 산화막은 출력을 같은 방향으로 움직여 서로 헷갈리기도 합니다. 그래서 모델이 '얼마나 확실한지'까지 말해야 했고, 불확실도를 함께 내는 GP가 맞았습니다.")

    # ================================================================ 모델 선정 (약 3분 30초)
    deck.section(S4)
    s = frame(deck, "후보 16종: GP가 정말 최선인지 확인", S4, "기준선, GP 변형, 신경망, 트리, 사전학습 모델, 하이브리드",
              notes=T(20, "후보는 16종입니다. GP 변형 7개에, 신경망, LightGBM, NVIDIA PhysicsNeMo, 사전학습 모델 TabPFN, 그리고 GP와 TabPFN을 합친 하이브리드까지 넣어 GP가 정말 최선인지 확인했습니다."))
    s.chart(0.6, 1.6, 6.0, 5.2, dict(type="doughnut", cats=["GP 계열 7", "사전학습 4", "신경망 2", "하이브리드 2", "트리 1"], series=[("후보", [7, 4, 2, 2, 1])], colors=[TEAL, NAVY, CORAL, AMBER, GRAY], title="16종의 계열", numfmt="0", fs=14), name="후보 계열")
    bullets(s, 7.0, 1.9, 5.7, 4.5, ["GP: 입력 변환, 2단 구조, 잡음항 등 7가지 변형", "신경망: MLP 앙상블, NVIDIA PhysicsNeMo", "트리: LightGBM", "사전학습: TabPFN 4종", "하이브리드: GP + TabPFN 2종"], size=17, space=10)
    s = frame(deck, "공정한 비교: 같은 데이터, 같은 6가지 시험", S4, "요구 성능 = 가정 측정 잡음의 절반 (Vth 25 mV, gm·Id 2.5 %, BV 0.15 V)",
              notes=T(20, "모든 후보를 같은 데이터, 같은 분할로 여섯 가지 시험에 넣었습니다. 요구 성능은 측정 잡음의 절반으로 잡았습니다."))
    for i, (h, b) in enumerate([("① 교차검증", "영역 안 정확도"), ("② 단일 노브 외삽", "영역 밖으로 번지는 정도"), ("③ 방향별 외삽", "본 적 없는 방향"), ("④ 사후 검증", "나중에 계산한 새 배치"), ("⑤ 잡음 학습", "잡음 낀 데이터에서의 안정성"), ("⑥ 불확실도", "σ를 믿을 수 있나")]):
        card(s, 0.6 + (i % 3) * 4.12, 1.75 + (i // 3) * 2.55, 3.95, 2.3, h, b, color=[TEAL, NAVY, CORAL, AMBER, GRAY, TEAL][i], size=17, hsize=19)
    s = frame(deck, "교차검증: GP 계열만 요구를 통과했다", S4, "오차 ÷ 요구 성능, 점선(1) 왼쪽이 통과 (로그 축)",
              notes=T(35, "교차검증 결과입니다. 막대가 점선 왼쪽이면 통과입니다. Vth, gm, Id 세 출력을 모두 통과한 건 GP 계열뿐이었고, 신경망과 TabPFN 단독은 Id에서, LightGBM은 전부 크게 넘었습니다. BV는 GP와 TabPFN을 합친 13번만 통과했습니다."))
    s.image(FIG["cmp"], 0.6, 1.55, 12.1, 4.2, name="후보별 교차검증 오차")
    callout(s, 0.6, 5.95, 12.1, 0.85, "GP를 포함하지 않은 계열은 모두 Id(4V)에서 요구를 넘었다", size=18)
    s = frame(deck, "일반화: 영역 밖에서 덜 틀리는 것도 GP", S4, "단일 노브를 ±30 % 밖으로 보냈을 때 Vth 오차 (mV)",
              notes=T(25, "학습 영역 밖으로 나갔을 때도 봤습니다. GP는 27 mV 정도로 가장 덜 틀렸고, TabPFN은 131, 딥 GP는 193, LightGBM은 490 mV까지 틀렸습니다."))
    s.chart(0.6, 1.6, 7.6, 5.2, dict(type="bar", cats=["2단 GP", "PhysicsNeMo", "MLP 앙상블", "TabPFN", "딥 GP", "LightGBM"], series=[("Vth 오차 (mV)", [26.5, 28.4, 33.8, 131, 193, 490])], colors=[TEAL],
                                       point_colors=[TEAL, AMBER, AMBER, CORAL, CORAL, CORAL], title="단일 노브 외삽 Vth RMSE (mV)", numfmt="0", fs=14, legend=False), name="외삽 오차")
    kpi(s, 8.6, 1.8, 4.1, 2.2, "26.5 mV", "2단 GP의 외삽 오차", color=TEAL, bsize=36, lsize=14)
    kpi(s, 8.6, 4.3, 4.1, 2.2, "490 mV", "LightGBM: 외삽 불가", color=CORAL, bsize=36, lsize=14)
    s = frame(deck, "불확실도: 믿을 수 있는 건 GP와 TabPFN", S4, "실제 오차가 ±2σ 안에 든 비율 (이상적 95 %)",
              notes=T(30, "진단에는 불확실도가 정직해야 합니다. 신경망은 맞는다고 해 놓고 틀리는 과신이 심했고, 딥 GP는 지나치게 겁이 많았습니다. 정직한 건 TabPFN과, 배율로 보정한 GP였습니다."))
    for i, (h, b, big, c) in enumerate([("과신: 신경망", "맞는다고 하고 틀린다\n판정 근거로 못 쓴다", "15~76 %", CORAL), ("과보수: 딥 GP", "지나치게 겁이 많다", "99~100 %", AMBER), ("정직: TabPFN, 보정한 GP", "말한 만큼 맞는다", "94~98 %", TEAL)]):
        x = 0.6 + i * 4.12
        kpi(s, x, 1.8, 3.95, 2.3, big, "±2σ 포함률", color=c, bsize=36, lsize=14)
        card(s, x, 4.3, 3.95, 2.4, h, b, color=c, size=16, hsize=17)
    s = frame(deck, "과적합: GP는 외우지 않고 보간한다", S4, "학습 오차와 검증 오차를 함께 본다",
              notes=T(25, "과적합도 확인했습니다. 잡음 없는 TCAD 데이터라 GP의 학습 오차가 거의 0인 건 정상이고, 중요한 건 처음 보는 점의 오차가 가장 낮다는 점입니다. 반대로 LightGBM은 8배, 신경망은 Id에서 25~34배 차이가 나서 실제로 외우고 있었습니다."))
    for i, (h, b, big, c) in enumerate([("정상 보간: GP", "학습 오차는 거의 0, 검증 오차는 16종 중 최저", "최저", TEAL), ("진짜 과적합", "LightGBM Vth 8배\n신경망 Id 25~34배", "8~34배", CORAL), ("과소적합", "딥 GP, TabPFN\n학습 점도 못 맞힌다", "△", AMBER)]):
        x = 0.6 + i * 4.12
        kpi(s, x, 1.8, 3.95, 2.3, big, h, color=c, bsize=40, lsize=15)
        s.text(x + 0.2, 4.35, 3.55, 2.3, b, size=16, color=INK, align="c")
    s = frame(deck, "선정: 두 가지 모드", S4, "탐색은 빠른 기본 모드, 마지막 확인은 고정밀 모드",
              notes=T(30, "그래서 기본 모드는 2단 GP로 정했습니다. 수만 개를 훑는 탐색과 규격 판정에 씁니다. BV를 더 정확히 맞히는 GP와 TabPFN 결합은 느려서 마지막 확인용 고정밀 모드로만 둡니다. Jetson에는 TabPFN이 없어서 지금은 기본 모드로 자동 대체됩니다."))
    hcard(s, 0.6, 1.8, 12.1, 2.25, "기본 모드\n2단 GP", "후보 수만 개 탐색, 서로게이트 요청, 규격 판정\n빠르고(0.4 ms) NumPy만으로 Jetson 배포", color=TEAL, size=18, hsize=20, hw=3.0)
    hcard(s, 0.6, 4.3, 12.1, 2.25, "고정밀 모드\nGP + TabPFN", "후보 수십 개의 마지막 확인, BV 0.157 → 0.126 V\n느리고(1만 점 약 9분) GPU 필요, Jetson은 기본 모드로 대체", color=NAVY, size=18, hsize=20, hw=3.0)

    # ================================================================ 결과 (약 2분 15초)
    deck.section(S5)
    s = frame(deck, "정확도: 세 출력은 통과, BV는 근소 미달", S5, "학습에 쓰지 않은 143개(BV 64개)의 교차검증 RMSE",
              notes=T(30, "선정 모델의 정확도입니다. Vth 2.2 mV, gm 0.56 %, Id 1 %로 요구를 넉넉히 통과했고, BV는 0.156 V로 요구 0.15 V에 아주 조금 못 미칩니다."))
    for i, (b, l, c) in enumerate([("2.19 mV", "Vth (요구 25)", TEAL), ("0.56 %", "gm (요구 2.5)", TEAL), ("1.02 %", "Id(4V) (요구 2.5)", TEAL), ("0.156 V", "BV (요구 0.15)", AMBER)]):
        kpi(s, 0.6 + i * 3.08, 1.9, 2.88, 2.4, b, l, color=c, bsize=34, lsize=15)
    for i, (t, f) in enumerate([("통과", TEAL_L), ("통과", TEAL_L), ("통과", TEAL_L), ("근소 미달", AMBER_L)]):
        chip(s, 0.6 + i * 3.08, 4.55, 2.88, 0.7, t, fill=f, color=NAVY, size=17)
    s.text(0.6, 5.6, 12.1, 0.8, "IV 출력은 모델 오차가 측정 잡음의 4~20 %로 아주 작다", size=17, color=GRAY, align="c")
    s = frame(deck, "가장 중요한 발견: BV 절벽과 영역 규칙", S5, "나중에 계산한 새 배치를 예측했더니 BV가 크게 틀린 구석이 있었다",
              notes=T(35, "가장 중요한 발견입니다. 먼저 만든 데이터로 학습하고 나중 데이터를 예측했더니, 도즈가 낮고 에피가 높은 구석에서 BV가 갑자기 무너졌고 모델이 5~13 V나 틀렸습니다. 그래서 이 구석을 학습 영역에서 빼고, 그 밖에서는 값을 내지 않게 했습니다."))
    s.image(FIG["dom"], 0.6, 1.6, 5.9, 5.3, name="사후 검증 샘플의 위치")
    kpi(s, 6.9, 1.7, 5.8, 1.9, "+5 ~ +13 V", "BV 절벽 구석에서의 예측 오차 (3점)", color=CORAL, bsize=34, lsize=14)
    callout(s, 6.9, 3.85, 5.8, 1.4, "규칙: 도즈 < 0.80 이고 에피 > 1.40이면 거절", size=18)
    s.text(6.9, 5.45, 5.8, 1.3, "3점으로 정한 잠정 규칙. 빨간 점이 크게 틀린 샘플", size=14, color=GRAY)
    s = frame(deck, "모르면 모른다고 말하게: 불확실도 보정", S5, "과신하던 Id와 BV만 σ를 키웠다",
              notes=T(25, "불확실도도 보정했습니다. Id와 BV는 약간 과신하고 있어서 σ에 1.7배를 곱했고, 그 결과 네 출력 모두 ±2σ 포함률이 94~98 %로 이상적인 95 %에 가까워졌습니다."))
    s.chart(0.6, 1.6, 7.4, 5.2, dict(type="bar", cats=["Vth", "gm", "Id", "BV"], series=[("보정 전", [98, 97, 89, 87]), ("보정 후", [98, 97, 94, 94])], colors=[CORAL, TEAL], numfmt="0", fs=14, title="±2σ 포함률 (%)"), name="포함률")
    kpi(s, 8.4, 1.8, 4.3, 2.2, "× 1.70", "Id의 σ 보정 배율", color=CORAL, bsize=38, lsize=14)
    kpi(s, 8.4, 4.3, 4.3, 2.2, "× 1.68", "BV의 σ 보정 배율", color=AMBER, bsize=38, lsize=14)
    s = frame(deck, "규격 판정과 배포", S5, "실제로 쓸 판정이 맞고, Jetson에서 충분히 빠르다",
              notes=T(20, "가장 실용적인 쓰임인 규격 판정은 Vth 143개, BV 64개를 모두 맞혔습니다. Jetson에서도 한 점에 0.9 ms, 10만 점에 4초 남짓이라 진단에 충분합니다."))
    kpi(s, 0.6, 1.8, 5.95, 2.3, "143 / 143", "Vth 규격 판정 일치", color=TEAL, bsize=44, lsize=15)
    kpi(s, 6.75, 1.8, 5.95, 2.3, "64 / 64", "BV 규격 판정 일치", color=NAVY, bsize=44, lsize=15)
    kpi(s, 0.6, 4.35, 3.9, 2.3, "0.9 ms", "Jetson 1점", color=CORAL, bsize=36, lsize=14)
    kpi(s, 4.7, 4.35, 3.9, 2.3, "4.3 초", "Jetson 10만 점", color=CORAL, bsize=36, lsize=14)
    kpi(s, 8.8, 4.35, 3.9, 2.3, "0.9 MB", "모델 크기 (NumPy만)", color=AMBER, bsize=36, lsize=14)

    # ================================================================ 진단 에이전트 (약 1분 30초)
    deck.section("진단 에이전트")
    SA = "진단 에이전트"
    s = frame(deck, "진단 에이전트: 측정값에서 원인을 찾는다", SA, "서로게이트를 계산 엔진으로 쓰는 원인 추정과 보정안 제시 (1회 약 20초)",
              notes=T(30, "이 서로게이트를 쓰는 진단 에이전트입니다. 측정값이 들어오면 공정 조건 후보 약 5만 개를 서로게이트로 한 번에 예측하고, 측정값과 가까운 후보일수록 확률을 높게 줍니다. 가장 유력한 원인이 70 % 이상이면 판정하고, 아니면 구분 불가라고 답하면서 다음에 무엇을 재면 좋을지 권합니다. 마지막으로 도즈와 산화막을 얼마나 바꾸면 되는지 보정안을 냅니다."))
    flow(s, 0.6, 1.75, 12.1, 2.75, [("① 측정값", "Vth · gm · Id\n(+ BV)\n웨이퍼 N장 평균"), ("② 후보 5만 개", "서로게이트로\n한 번에 예측"), ("③ 원인 확률", "측정값과 비교해\n노브 조합 8가지의\n확률 계산"), ("④ 판정", "70 % 이상이면 판정\n아니면 \"구분 불가\"\n+ 다음 측정 권고"), ("⑤ 보정안", "도즈 · 산화막을\n±15 % 이내로 조정")], gap=0.3, size=13, hsize=14)
    card(s, 0.6, 4.8, 5.95, 1.95, "모르면 모른다고 답한다", "확률이 70 %를 넘지 않으면 원인을 단정하지 않고, BV 측정이나 웨이퍼 추가처럼 판정에 가장 도움이 될 측정을 권한다", color=AMBER, size=13, hsize=15)
    card(s, 6.75, 4.8, 5.95, 1.95, "에피는 보정하지 않는다", "에피 도핑은 공정에서 바로 바꿀 수 없어 도즈와 산화막만 조정한다. 에피가 원인일 가능성이 높으면 BV는 보정되지 않는다고 경고한다", color=CORAL, size=13, hsize=15)
    s = frame(deck, "보정안을 바로 쓸까, TCAD로 확인할까", SA, "다섯 조건을 모두 통과하면 apply, 하나라도 못 채우면 tcad_verify",
              notes=T(30, "에이전트가 보정안을 내면 바로 적용할지 TCAD로 확인할지 정합니다. 원인을 90 % 이상 확신하고, 에피가 원인일 가능성이 거의 없고, 보정 후 규격 확률이 99 % 이상이고, 바꾸는 폭이 15 % 이내이며, 보정 후에도 학습 영역 안이어야 합니다. 다섯 개를 모두 통과해야 TCAD를 건너뜁니다. 이 기준값은 아직 잠정치입니다."))
    conds = [("원인 확신", "가장 유력한 원인 ≥ 90 %"), ("에피 아님", "에피가 원인일 확률 ≤ 5 %"), ("보정 후 규격", "규격 안일 확률 ≥ 99 %"), ("변경 폭", "노브 변경 ≤ 15 %"), ("학습 영역", "보정 후 노브가 ±30 % 안")]
    for i, (h, b) in enumerate(conds):
        hcard(s, 0.6, 1.7 + i * 0.98, 7.0, 0.85, f"{i + 1}. {h}", b, color=NAVY, size=14, hsize=14, hw=2.4)
    s.rect(8.0, 1.7, 4.7, 2.15, fill=TEAL_L, radius=0.12)
    s.text(8.2, 1.8, 4.3, 0.55, "5개 모두 통과", size=17, bold=True, color=NAVY)
    s.text(8.2, 2.35, 4.3, 1.4, "apply\nTCAD를 건너뛰고 적용 후보로", size=16, color=INK)
    s.rect(8.0, 4.05, 4.7, 2.15, fill=AMBER_L, radius=0.12)
    s.text(8.2, 4.15, 4.3, 0.55, "하나라도 미달", size=17, bold=True, color=NAVY)
    s.text(8.2, 4.7, 4.3, 1.4, "tcad_verify\nTCAD로 정밀 검증 (흐름 ③)", size=16, color=INK)
    s.text(0.6, 6.65, 12.1, 0.35, "어느 경로든 실제 반영은 엔지니어 승인 후 (흐름 ④). 임계값은 잠정 기준", size=12, color=GRAY)
    s = frame(deck, "에이전트 평가: 많이 잴수록 정확하고, 확률은 믿을 만하다", SA, "TCAD 샘플 176개에 가정 잡음을 넣어 진단, 5-겹 교차검증 (BV를 함께 잰 경우)",
              notes=T(25, "실제 TCAD 샘플로 평가했습니다. 웨이퍼 25장을 평균하고 BV까지 재면 86 %를 판정하고 그중 95 %를 맞혔습니다. 또 에이전트가 85 % 이상 확신한 진단은 실제로 94 %가 맞아서, 확률을 믿을 수 있습니다."))
    s.chart(0.6, 1.7, 7.4, 4.9, dict(type="bar", cats=["웨이퍼 1장", "웨이퍼 5장", "웨이퍼 25장"], series=[("판정한 비율", [48, 67, 86]), ("판정이 맞은 비율", [83, 90, 95])], colors=[NAVY, TEAL], numfmt="0", fs=13, title="진단 성능 (%)", ymin=0, ymax=100), name="에이전트 성능")
    kpi(s, 8.4, 1.8, 4.3, 2.2, "95 %", "웨이퍼 25장 + BV: 판정이 맞은 비율", color=TEAL, bsize=38, lsize=13)
    kpi(s, 8.4, 4.3, 4.3, 2.2, "96 % → 94 %", "확신 85 % 이상일 때\n말한 확률 → 실제 맞은 비율", color=NAVY, bsize=30, lsize=13)
    s.text(0.6, 6.65, 12.1, 0.35, "측정값은 TCAD 출력 + 가정 잡음. 판정하지 않은 경우는 오류가 아니라 \"구분 불가\" 답변", size=12, color=GRAY)

    # ================================================================ 마무리 (약 1분 30초)
    deck.section(S6)
    s = frame(deck, "한계", S6, "솔직하게 말할 것 세 가지",
              notes=T(25, "한계도 분명합니다. 모든 결과가 TCAD 합성 데이터라 실측과는 비교하지 않았습니다. BV는 학습 점이 88개로 적어 요구에 근소하게 못 미치고, 영역 규칙은 세 점으로 정한 잠정안입니다."))
    for i, (h, b, c) in enumerate([("합성 데이터", "학습·검증 모두 TCAD 값\n실측 일치는 미평가", CORAL), ("BV 점 부족", "88점, 요구에 근소 미달\n극단 에피에서 어려움", AMBER), ("잠정 영역 규칙", "BV 절벽 규칙은 3점으로 결정\n경계가 아직 넓다", NAVY)]):
        card(s, 0.6 + i * 4.12, 1.8, 3.95, 3.0, h, b, color=c, num=i + 1, size=18, hsize=20)
    callout(s, 0.6, 5.1, 12.1, 1.2, "그래서 영역 규칙과 불확실도로 \"모르면 거절\"하게 만들었다", size=20, fill=AMBER_L)
    s = frame(deck, "다음 단계", S6, notes=T(15, "다음으로 실측 데이터로 보정 배율과 영역 규칙을 다시 잡고, BV 절벽 경계에 점을 더 넣고, Jetson에서 고정밀 모드를 시험할 계획입니다."))
    for i, (h, b, c) in enumerate([("실측 연결", "보정 배율·영역 규칙을\n실측으로 다시", TEAL), ("BV 보강", "절벽 경계(도즈 0.75~0.85,\n에피 1.36~1.50)에 점 추가", NAVY), ("고정밀 모드", "Jetson에 torch·TabPFN\n설치 후 시험", CORAL)]):
        card(s, 0.6 + i * 4.12, 1.8, 3.95, 3.0, h, b, color=c, num=i + 1, size=18, hsize=20)
    callout(s, 0.6, 5.1, 12.1, 1.2, "목표: 합성 데이터에서 검증한 모델을 실제 공정에서 검증", size=20)
    s = frame(deck, "결론", S6, notes=T(25, "정리하면, AOI4184 구조로 만든 TCAD 데이터에서 16종을 비교해 2단 GP를 골랐습니다. 빠르고 정확하며, 영역 규칙과 불확실도 보정으로 모를 때는 모른다고 말합니다. 이 모델이 진단 에이전트의 계산 엔진이 됩니다. 감사합니다."))
    flow(s, 0.6, 1.8, 12.1, 2.4, [("AOI4184 구조", "TCAD 데이터\n185점"), ("16종 비교", "6가지 시험"), ("2단 GP 선정", "Vth 2.2 mV\nId 1.0 %"), ("안전장치", "영역 규칙\n불확실도 보정")], gap=0.45, size=16, hsize=17)
    callout(s, 0.6, 4.6, 12.1, 1.5, "빠르고, 정확하고, 모를 때는 모른다고 말하는 서로게이트\n→ 진단 에이전트의 계산 엔진", size=22)
    s = deck.new(bg=NAVY, section="Q&A", notes="상세 수치는 상세본(95장)과 통합 보고서를 참고")
    s.oval(9.3, 1.0, 3.6, 3.6, fill="0E3A5F")
    s.text(9.3, 1.0, 3.6, 3.6, "Q&A", size=54, bold=True, color=TEAL, align="c", valign="m", check=False)
    s.text(0.9, 2.6, 8.0, 1.2, "감사합니다", size=44, bold=True, color=WHITE, valign="m")
