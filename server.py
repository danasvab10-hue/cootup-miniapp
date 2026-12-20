import math
import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

EPOCH_START = 1767225600.0  # фиксированная точка отсчёта для всех игроков
COUNTDOWN_SEC = 4.0
CRASH_PAUSE_SEC = 2.5
SECONDS_PER_X = 12.0


def crash_point_for_round(round_id: int) -> float:
    # Детерминированный краш: у всех игроков одинаковый для одного round_id
    x = abs(math.sin(round_id * 12.9898 + 78.233) * 43758.5453) % 1.0
    if x < 0.52:
        val = 1.10 + (x / 0.52) * 0.80
    elif x < 0.85:
        val = 1.95 + ((x - 0.52) / 0.33) * 2.05
    elif x < 0.96:
        val = 4.10 + ((x - 0.85) / 0.11) * 3.90
    else:
        val = 8.20 + ((x - 0.96) / 0.04) * 6.80
    return round(min(15.0, val), 2)


def round_durations(round_id: int):
    crash_at = crash_point_for_round(round_id)
    flight_sec = max(1.0, (crash_at - 1.0) * SECONDS_PER_X)
    total_sec = COUNTDOWN_SEC + flight_sec + CRASH_PAUSE_SEC
    return crash_at, flight_sec, total_sec


def get_live_state(now: float):
    if now < EPOCH_START:
        now = EPOCH_START

    t = EPOCH_START
    round_id = 1
    approx_total = COUNTDOWN_SEC + 1.8 * SECONDS_PER_X + CRASH_PAUSE_SEC
    skipped = max(0, int((now - EPOCH_START) / approx_total) - 2)
    if skipped > 0:
        round_id += skipped
        t += skipped * approx_total

    while True:
        crash_at, flight_sec, total_sec = round_durations(round_id)
        if t + total_sec > now:
            break
        t += total_sec
        round_id += 1

    elapsed = now - t
    if elapsed < COUNTDOWN_SEC:
        phase = "countdown"
        phase_started_at = t
    elif elapsed < COUNTDOWN_SEC + flight_sec:
        phase = "flying"
        phase_started_at = t + COUNTDOWN_SEC
    else:
        phase = "crashed"
        phase_started_at = t + COUNTDOWN_SEC + flight_sec

    history = [
        f"{crash_point_for_round(r):.2f}x"
        for r in range(max(1, round_id - 15), round_id)
    ][::-1]

    return {
        "round_id": round_id,
        "phase": phase,
        "phase_started_at": phase_started_at,
        "countdown_sec": COUNTDOWN_SEC,
        "crash_pause_sec": CRASH_PAUSE_SEC,
        "seconds_per_x": SECONDS_PER_X,
        "crash_at": crash_at,
        "history": history,
        "server_now": now,
    }


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/live")
def live():
    return get_live_state(time.time())
