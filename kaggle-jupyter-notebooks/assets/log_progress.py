"""Paste into the Kaggle configuration cell to log progress under WORK."""

import faulthandler
import math
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from tqdm.auto import tqdm

WORK = Path("/kaggle/working")
LOGS = WORK / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
RUN_START = globals().get("RUN_START", time.time())
_last_log = [RUN_START]


def log(message):
    """Timestamped line on stdout (the only output a saved run's log shows) and in logs/notebook.log."""
    _last_log[0] = time.time()
    line = f"[{time.strftime('%H:%M:%S')} +{(_last_log[0] - RUN_START) / 60:.1f}m] {message}"
    print(line, flush=True)
    with open(LOGS / "notebook.log", "a") as handle:
        handle.write(line + "\n")


@contextmanager
def heartbeat(desc, status=None, quiet_seconds=120, stall_seconds=1200):
    """Proof of life for a long step. Logs `desc` (and `status()`) whenever nothing has been logged
    for `quiet_seconds`. If `status` is given and its value stops changing for `stall_seconds`, dumps
    every thread's stack to logs/stacks.log, so a deadlock shows where it is stuck."""
    stop, start = threading.Event(), time.time()

    def beat():
        last, changed = (status() if status else None), time.time()
        while not stop.wait(15):
            now, current = time.time(), (status() if status else None)
            if current != last:
                last, changed = current, now
            if now - _last_log[0] >= quiet_seconds:
                log(
                    f"{desc}: still running after {(now - start) / 60:.1f} min {current or ''}".rstrip()
                )
            if status and now - changed >= stall_seconds:
                with open(LOGS / "stacks.log", "a") as handle:
                    handle.write(
                        f"\n=== {time.strftime('%H:%M:%S')} {desc}: no progress ===\n"
                    )
                    handle.flush()
                    faulthandler.dump_traceback(file=handle, all_threads=True)
                log(
                    f"WARNING {desc}: no progress for {(now - changed) / 60:.0f} min, stacks in logs/stacks.log"
                )
                changed = now

    thread = threading.Thread(target=beat, daemon=True)
    log(f"{desc}: started")
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=15)
        log(f"{desc}: finished in {(time.time() - start) / 60:.1f} min")


def progress(iterable, desc, total=None, log_fraction=0.1):
    """tqdm bar plus log lines every tenth of the items, a heartbeat while the log is quiet, and a
    stack dump if no item finishes for 20 minutes."""
    if total is None and hasattr(iterable, "__len__"):
        total = len(iterable)
    step = max(1, math.ceil(total * log_fraction)) if total else None
    done, start = [0], time.time()
    with heartbeat(desc, status=lambda: f"({done[0]}/{total or '?'} done)"):
        for item in tqdm(iterable, total=total, desc=desc):
            yield item
            done[0] += 1
            if step and done[0] % step == 0:
                elapsed = time.time() - start
                eta = (total - done[0]) * elapsed / done[0]
                log(
                    f"{desc}: {done[0]}/{total} in {elapsed / 60:.1f} min, ETA {eta / 60:.1f} min"
                )
