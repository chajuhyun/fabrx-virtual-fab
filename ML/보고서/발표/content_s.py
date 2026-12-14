"""슬라이드 내용: 기준 소자 AOI4184와 트렌치 MOSFET 구조 설계 (자료: AOI4184 데이터시트, 트렌치_MOSFET_구조_ATHENA_설계)"""
from ppt_kit import *   # noqa

SS = "구조 설계"
GD = REP / "그림" / "구조"


def build_struct(deck):
    deck.section("구조 설계")
    divider(deck, "M", "소자 구조 설계", "기준 소자 AOI4184와 트렌치 MOSFET의 TCAD 구조", notes="학습 데이터는 우리 벅컨버터에 들어 있는 AOI4184를 기준 소자로 삼아 설계한 트렌치 MOSFET 구조에서 만들었다.")

    # ---- 1. 기준 소자
    s = frame(deck, "기준 소자: 벅컨버터 속 AOI4184", SS, "구매한 벅컨버터(완제품)의 MOSFET. 40 V N채널 트렌치 MOSFET", notes="AOI4184 데이터시트(Alpha & Omega, Rev.2.1, 2023-08) 기준. 프로젝트 규격은 VGS(th) 1.7~2.6 V, BVDSS 40 V 이상만 판정에 쓰고 gm, Id는 진단용으로만 쓴다.")
    s.image(GD / "aoi_package.png", 0.6, 1.65, 7.4, 1.8, name="AOI4184 패키지와 회로 기호")
    s.text(0.6, 3.5, 7.4, 0.3, "TO252(DPAK) / TO-251A(IPAK) 패키지, 오른쪽은 회로 기호 (데이터시트 1쪽)", size=11, color=GRAY)
    rows = [["VDS (드레인-소스 전압)", "40 V"], ["ID (VGS 10 V, TC 25 °C)", "50 A"], ["RDS(on) (VGS 10 V / 4.5 V)", "< 8 mΩ / < 11 mΩ"], ["VGS (게이트-소스 전압)", "±20 V"], ["gFS (순방향 트랜스컨덕턴스)", "37 S (typ)"]]
    s.table(0.6, 4.0, 7.4, [4.4, 3.0], ["데이터시트 항목", "값"], rows, size=13, aligns=["l", "c"], max_h=2.8)
    s.text(8.4, 1.65, 4.3, 0.4, "프로젝트 규격 (판정에 사용)", size=16, bold=True, color=NAVY)
    kpi(s, 8.4, 2.15, 4.3, 1.65, "1.7 ~ 2.6 V", "VGS(th) 문턱전압 (typ 2.2 V)", color=TEAL, bsize=30, lsize=13)
    kpi(s, 8.4, 3.95, 4.3, 1.65, "≥ 40 V", "BVDSS 항복전압", color=CORAL, bsize=30, lsize=13)
    callout(s, 8.4, 5.75, 4.3, 1.05, "gm, Id는 합격 한계 없이 진단용으로만 쓴다", size=13, bold=False)

    # ---- 2. 실제 공정 순서
    s = frame(deck, "실제 트렌치 MOSFET의 공정 순서", SS, "수직형(트렌치) 구조. 학부 수준에서 복잡해 SiC 트렌치 MOSFET 논문을 참고해 설계", notes="참고 논문: Advanced machine learning framework for parameter prediction in high-power SiC trench MOSFETs.")
    flow(s, 0.6, 1.75, 12.1, 2.2, [("① 트렌치 식각", "평평한 실리콘에\n홈(구덩이)을 판다"), ("② 게이트 산화막", "구덩이 벽과 바닥에\n얇은 절연막"), ("③ 폴리 게이트 매립", "구덩이를\n폴리실리콘으로 채움"), ("④ body/source 임플란트", "게이트는 가리고\n메사에만 P body, N+ source")], gap=0.4, size=14, hsize=14)
    why = [("왜 트렌치를 먼저?", "도핑 전 순수한 실리콘이라 식각이 균일하고 깔끔하게 파인다", TEAL),
           ("왜 산화막을 바로?", "가장 깨끗한 실리콘 표면 위에 입혀야 경계면 품질이 좋고, 이것이 Vth 안정성과 채널 이동도를 정한다", NAVY),
           ("왜 폴리를 도핑 전에?", "게이트 기둥이 도핑을 막는 천연 마스크(self-align). 채널 길이를 정밀하게 제어", CORAL),
           ("왜 도핑을 마지막에?", "게이트에 도핑이 섞이면 원치 않는 PN 접합이 생기고, 얕은 접합이 이후 열처리로 퍼지는 것을 막는다", AMBER)]
    for i, (h, b, c) in enumerate(why):
        card(s, 0.6 + i * 3.08, 4.2, 2.9, 2.6, h, b, color=c, size=12, hsize=14)

    # ---- 3. deck 문제와 시도
    s = frame(deck, "TCAD deck의 문제: 게이트에 도핑이 새어 들어갔다", SS, "실제 순서대로 하려면 마스크가 필요한데, deck의 마스크가 불완전했다", notes="")
    card(s, 0.6, 1.7, 5.95, 3.3, "시도 1: 좌표로 자르기 (x.left / x.right)", ["\"이 x 구간에만 넣어라\" 방식", "종횡비 문제로 트렌치 폭을 0.6 → 1.0 µm로 바꾸는 등 치수가 계속 바뀌었다", "폴리 돔의 위치가 같이 움직여 마스크 경계와 어긋남 → 폴리 일부가 도핑에 노출"], color=CORAL, size=13, hsize=15, body_bullet=True)
    card(s, 6.75, 1.7, 5.95, 3.3, "시도 2: 얇은 캡 산화막으로 막기", ["게이트 위에 0.05 µm(500 Å) 산화막을 씌움", "붕소 80 keV는 SiO₂ 속으로 0.2 µm(2000 Å) 이상 들어간다", "캡이 관통 깊이의 1/4도 안 돼 폴리 내부까지 도핑"], color=AMBER, size=13, hsize=15, body_bullet=True)
    s.text(0.6, 5.25, 2.2, 0.9, "500 Å", size=30, bold=True, color=AMBER, align="c", valign="m")
    s.text(2.8, 5.25, 0.6, 0.9, "≪", size=30, bold=True, color=GRAY, align="c", valign="m")
    s.text(3.4, 5.25, 2.6, 0.9, "2000 Å+", size=30, bold=True, color=CORAL, align="c", valign="m")
    callout(s, 6.4, 5.2, 6.3, 1.0, "두 시도 모두 실패 → 순서를 바꿔 마스크 자체를 없앴다", size=17)
    s.text(0.6, 6.2, 5.4, 0.4, "캡 두께 / 붕소 80 keV 관통 깊이", size=12, color=GRAY, align="c")

    # ---- 4. deck 공정 순서
    s = frame(deck, "해결: \"도핑 먼저 → 트렌치로 파내기\"", SS, "도핑할 때 트렌치도 게이트도 없으니 가릴 대상이 없다. 식각이 곧 마스크", notes="")
    flow(s, 0.6, 1.7, 12.1, 2.35, [("① body 임플란트", "붕소\n7.7e12 cm⁻², 80 keV"), ("② 확산", "30분, 1100 °C\n(채널 형성)"), ("③ source 임플란트", "비소\n5e15 cm⁻², 40 keV"), ("④ 트렌치 식각", "도핑된 층을\n도려냄"), ("⑤ 게이트 산화막", "0.06 µm 증착"), ("⑥ 폴리 매립·평탄화", "1 µm 증착 후\n1.2 µm 식각"), ("⑦ 폴리 n+ 도핑", "비소 5e15, 40 keV\n(게이트를 도체로)")], gap=0.22, size=11, hsize=11)
    card(s, 0.6, 4.3, 5.95, 2.5, "① body 블랑켓 주입은 업계에서도 쓴다", "P-well(body)은 활성영역 전체를 덮는 넓은 층이라 self-align이 필수가 아닌 경우가 많다 (Baliga, Fundamentals of Power Semiconductor Devices). 정밀 정렬이 중요한 쪽은 N+ source", color=TEAL, size=12, hsize=14)
    card(s, 6.75, 4.3, 5.95, 2.5, "② 순서 뒤집기는 TCAD 방법론의 원칙", "ATHENA는 장비를 흉내 내는 것이 아니라 최종 구조(형상+도핑)가 같으면 되는 도구다 (주입은 Pearson 근사, 증착·식각은 기하학적). 실제 팹 공정이라는 근거는 아니다", color=NAVY, size=12, hsize=14)

    # ---- 5. 최종 구조
    s = frame(deck, "최종 구조: 반 셀 2 µm × 4 µm", SS, "ATHENA로 만든 trench_final.str (왼쪽이 트렌치 게이트, 오른쪽이 메사)", notes="")
    s.image(GD / "athena_구조.png", 0.6, 1.6, 7.6, 4.04, name="ATHENA 최종 구조")
    s.text(0.6, 5.7, 7.6, 0.35, "노랑: 폴리실리콘 게이트 · 파랑: SiO₂ 게이트 산화막 · 주황: 실리콘", size=12, color=GRAY)
    rows = [["트렌치", "폭 1 µm (반 셀), 깊이 1.3 µm"], ["메사 (반)", "1 µm"], ["게이트 산화막", "0.06 µm (기준값)"], ["기판(에피) 인 농도", "1.7e16 cm⁻³ (기준값)"], ["body 붕소", "7.7e12 cm⁻², 80 keV (기준값)"], ["source·게이트 비소", "5e15 cm⁻², 40 keV"], ["확산", "30분, 1100 °C"]]
    s.table(8.45, 1.6, 4.25, [1.75, 2.5], ["항목", "값"], rows, size=12, aligns=["l", "l"], fills={(2, None): TEAL_L, (3, None): TEAL_L, (4, None): TEAL_L}, max_h=3.6)
    callout(s, 8.45, 5.4, 4.25, 1.4, "초록 세 줄이 학습 데이터의 노브 3개", size=14)

    # ---- 6. 구조 → 학습 데이터
    s = frame(deck, "이 구조를 템플릿으로 학습 데이터를 만들었다", SS, "최종_trench_template.in: 노브만 바꿔 끼우고 형상·메쉬는 고정", notes="템플릿의 노브는 실제 단위로 들어간다(비율 아님). DIFF_TIME도 템플릿 변수이지만 학습 데이터에서는 30분으로 고정했다.")
    hcard(s, 0.6, 1.7, 5.9, 1.05, "바디 도즈", "implant boron dose=$DOSE", color=TEAL, size=13, hsize=14, hw=1.6)
    hcard(s, 0.6, 2.85, 5.9, 1.05, "에피 도핑", "init silicon c.phos=$N_DRIFT", color=NAVY, size=13, hsize=14, hw=1.6)
    hcard(s, 0.6, 4.0, 5.9, 1.05, "산화막 두께", "deposit oxide thick=$TOX", color=CORAL, size=13, hsize=14, hw=1.6)
    hcard(s, 0.6, 5.15, 5.9, 1.05, "고정", "형상·메쉬·확산 30분·비소 주입은 노브로 만들지 않음", color=GRAY, size=13, hsize=14, hw=1.6)
    flow(s, 6.8, 1.7, 5.9, 2.6, [("ATHENA", "공정 →\n구조 파일"), ("ATLAS", "전극 정의\nVd 0.1 V\nVg 0 → 4 V"), ("출력", "Vth, gm,\nId(4V), BV")], gap=0.3, size=12, hsize=13)
    bullets(s, 6.8, 4.5, 5.9, 2.3, ["게이트 접촉 n.poly, 소스·드레인(바닥) 전극", "물리 모델: cvt, srh, auger, bgn, 충돌 이온화 selberherr", "계산 방식은 2장(TCAD 설정)에서 이어진다"], size=13, space=5)
