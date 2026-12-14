"""real(8400)과 fake(8401)가 같은 상태파일(상태/작업목록.json)을 공유하므로,
완료 결과는 metadata.seconds_iv 로 real/fake 를 구분해서 real만 stdout에 찍는다.
실행 중인 작업은 10초 넘게 running 상태가 유지되면 (fake는 1초 안에 끝나므로) real로 간주해 한 번 알린다."""
import json
import time
from pathlib import Path

STATE = Path(__file__).resolve().parent / "상태" / "작업목록.json"
REAL_SECONDS_THRESHOLD = 10


def load():
    try:
        return json.loads(STATE.read_text(encoding="utf-8")).get("jobs", {})
    except Exception:
        return {}


def is_real_result(j):
    m = j.get("metadata") or {}
    return (m.get("seconds_iv") or 0) > REAL_SECONDS_THRESHOLD or (m.get("seconds_bv") or 0) > REAL_SECONDS_THRESHOLD


def fmt_payload(payload):
    if not payload:
        return ""
    return ", ".join(f"{k}={v:.4g}" if isinstance(v, (int, float)) else f"{k}={v}" for k, v in payload.items())


seen_status = {}
running_since = {}
announced_running = set()
jobs0 = load()
for rid, j in jobs0.items():
    seen_status[rid] = j.get("status")
    if j.get("status") == "running":
        running_since[rid] = time.time() - 15  # 이미 돌고 있던 건 바로 real 판정 가능하게

while True:
    time.sleep(3)
    for rid, j in load().items():
        st = j.get("status")
        prev = seen_status.get(rid)

        if st == "running" and rid not in running_since:
            running_since[rid] = time.time()
        if st == "running" and rid not in announced_running and time.time() - running_since.get(rid, time.time()) > REAL_SECONDS_THRESHOLD:
            print(f"[REAL 실행 중] {rid} (real 서버로 추정, {REAL_SECONDS_THRESHOLD}초 넘게 running)", flush=True)
            announced_running.add(rid)

        if prev == st:
            continue
        if st in ("succeeded", "failed", "cancelled"):
            if st == "succeeded" and is_real_result(j):
                print(f"[REAL 완료] {rid} 성공: {fmt_payload(j.get('result_payload'))}", flush=True)
            elif st == "failed" and is_real_result(j):
                print(f"[REAL 완료] {rid} 실패: {j.get('error_code')} {j.get('error_message')}", flush=True)
            elif st == "cancelled" and rid in announced_running:
                print(f"[REAL 취소됨] {rid}", flush=True)
            # fake 결과(succeeded/failed, seconds_iv<=10)는 조용히 무시한다
        seen_status[rid] = st
