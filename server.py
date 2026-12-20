import random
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

SECONDS_PER_X = 5.0
COUNTDOWN_SEC = 5.0
CRASH_TABLE = [
    (1.0, 70.0), (2.0, 9.0), (3.0, 6.0), (4.0, 4.5), (5.0, 3.2),
    (6.0, 2.3),  (7.0, 1.6), (8.0, 1.1), (9.0, 0.8), (10.0, 0.5),
    (11.0, 0.35), (12.0, 0.25), (13.0, 0.18), (14.0, 0.12), (15.0, 0.05),
]


def pick_crash() -> float:
    total = sum(c for _, c in CRASH_TABLE)
    roll = random.random() * total
    for x, c in CRASH_TABLE:
        if roll < c:
            jitter = random.random() * (0.95 if x == 1.0 else 0.99)
            return 15.0 if x == 15.0 else min(15.0, round(x + jitter, 2))
        roll -= c
    return 1.0


history = ["1.12x", "1.04x", "2.35x", "1.08x", "4.10x"]
round_id = 1
phase = "countdown"
phase_started_at = time.time()
crash_at = pick_crash()


def current_mult(now: float) -> float:
    return min(15.0, round(1.0 + (now - phase_started_at) / SECONDS_PER_X, 2))


@app.get("/live")
def live():
    global round_id, phase, phase_started_at, crash_at, history
    now = time.time()

    if phase == "countdown" and now - phase_started_at >= COUNTDOWN_SEC:
        phase = "flying"
        phase_started_at = now
        crash_at = pick_crash()
    elif phase == "flying" and current_mult(now) >= crash_at:
        history = [f"{crash_at:.2f}x"] + history[:9]
        round_id += 1
        phase = "countdown"
        phase_started_at = now

    return {
        "round_id": round_id,
        "phase": phase,
        "server_now": now,
        "phase_started_at": phase_started_at,
        "seconds_per_x": SECONDS_PER_X,
        "countdown_sec": COUNTDOWN_SEC,
        "crash_at": crash_at if phase != "flying" else None,
        "history": history,
    }
