# Publisher: ToshiroSky
# All rights reserved.

"""
click_engine.py

Windows click engine.

This used to be a ctypes wrapper around a Windows-only ClickEngine.dll.
It's now a pure-Python engine built on top of `pynput`, which injects
mouse events via Win32 SendInput. The public API is unchanged, so
nothing else in the app needs to know the implementation swapped
underneath it.

Usage:
    from click_engine import ClickEngine

    engine = ClickEngine()
    engine.start(x=500, y=500, interval_ms=50, button="Left",
                 double_click=False, use_fixed_pos=True, repeat_count=-1)
    ...
    engine.update_params(interval_ms=20)   # live update while running
    ...
    engine.stop()
"""

import sys
import time
import threading

from pynput.mouse import Controller, Button

from utils.logging_setup import get_logger

log = get_logger("click_engine")


def _lower_current_thread_priority():
    """
    Best-effort: drop the calling thread's OS scheduling priority
    below normal, so that if the system is ever CPU-bound (all cores
    busy - the only scenario where this thread could cost anything
    else measurable frame time), the scheduler favors the foreground
    game/app's own threads over this one. Purely a fairness hint to
    the OS scheduler - it doesn't change what the thread does, just
    how eagerly it's scheduled when there's contention.
    """
    try:
        import ctypes
        THREAD_PRIORITY_BELOW_NORMAL = -1
        handle = ctypes.windll.kernel32.GetCurrentThread()
        ctypes.windll.kernel32.SetThreadPriority(
            handle, THREAD_PRIORITY_BELOW_NORMAL)
    except Exception:
        log.debug("Couldn't lower click-loop thread priority; "
                  "continuing at normal priority.", exc_info=True)


class ClickEngineError(RuntimeError):
    """Kept for backwards compatibility with code that imports it."""
    pass


class ClickEngine:
    """Thread-based click engine.

    Mirrors the old native DLL's behavior:
    - runs the click loop on a background thread
    - re-reads live params every iteration so update_params() takes
      effect on the very next click / next wait
    - uses a sleep-then-spin wait so short intervals stay accurate
      without pinning a CPU core at 100% for longer intervals
    - repeat_count is fixed at start() time (stop/restart to change it)
    """

    BUTTON_MAP = {"Left": Button.left, "Right": Button.right, "Middle": Button.middle}

    # How close to the target time we switch from sleeping to a tight
    # spin, for sub-millisecond click accuracy. Mirrors the old DLL.
    _SPIN_THRESHOLD = 0.002   # 2ms
    _CPU_FLOOR = 0.001        # below this we just do a 1ms sleep each click
    _MAX_CHUNK_SLEEP = 0.005  # 5ms max sleep chunk, for responsiveness

    def __init__(self):
        self._mouse = Controller()

        self._lock = threading.Lock()
        self._thread = None
        self._running = threading.Event()
        self._stop_flag = threading.Event()
        self._click_count = 0

        # Live, update-able parameters (protected by _lock)
        self._params = {
            "x": 0,
            "y": 0,
            "interval_ms": 100,
            "button": "Left",
            "double_click": False,
            "use_fixed_pos": False,
        }
        # Bumped on every start()/update_params() call. Lets the hot
        # loop skip re-acquiring the lock and re-copying the params
        # dict on every single click (which, at a fast interval, was
        # allocating and immediately discarding a dict dozens/hundreds
        # of times a second for no reason - pure GC churn) and only
        # pay that cost on the iteration right after something
        # actually changed.
        self._params_version = 0
        self._repeat_count = -1  # set only at start(); -1 = infinite

        log.debug("ClickEngine initialized (platform=%s).", sys.platform)

    # ------------------------------------------------------------------
    # Public API (same shape as the old ctypes wrapper)
    # ------------------------------------------------------------------
    def start(self, x=0, y=0, interval_ms=100, button="Left",
              double_click=False, use_fixed_pos=False, repeat_count=-1):
        """
        Start the click loop.

        repeat_count: -1 (or None) for "until stopped", or a positive
        integer for a fixed number of clicks.
        """
        if self.is_running():
            return False  # already running - call stop() first

        if repeat_count is None:
            repeat_count = -1

        with self._lock:
            self._params.update({
                "x": int(x),
                "y": int(y),
                "interval_ms": max(int(interval_ms), 0),
                "button": button,
                "double_click": bool(double_click),
                "use_fixed_pos": bool(use_fixed_pos),
            })
            self._repeat_count = int(repeat_count)
            self._click_count = 0
            self._params_version += 1

        self._stop_flag.clear()
        self._running.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        """Stop the click loop and block briefly until the thread exits."""
        self._stop_flag.set()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=1.0)
        self._running.clear()

    def is_running(self):
        return self._running.is_set()

    def update_params(self, x=None, y=None, interval_ms=None, button=None,
                       double_click=None, use_fixed_pos=None):
        """
        Live-update parameters while the engine is running (or before the
        next start() call). Any argument left as None keeps its current
        value.
        """
        with self._lock:
            p = self._params
            if x is not None: p["x"] = int(x)
            if y is not None: p["y"] = int(y)
            if interval_ms is not None: p["interval_ms"] = max(int(interval_ms), 0)
            if button is not None: p["button"] = button
            if double_click is not None: p["double_click"] = bool(double_click)
            if use_fixed_pos is not None: p["use_fixed_pos"] = bool(use_fixed_pos)
            self._params_version += 1

    def get_click_count(self):
        with self._lock:
            return self._click_count

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    # Exception types a transient, environment-level click failure can
    # legitimately raise (a permissions hiccup, a backend-level
    # plumbing error). Deliberately does NOT include
    # TypeError/AttributeError/KeyError/etc: those mean a bug in this
    # code, not a flaky OS, and should surface instead of being
    # logged-and-swallowed forever. Caught by the common base classes
    # pynput's Windows backend errors actually derive from.
    _TRANSIENT_INPUT_ERRORS = (OSError, RuntimeError)

    def _do_click(self, button_name, double_click):
        btn = self.BUTTON_MAP.get(button_name, Button.left)
        try:
            self._mouse.click(btn, 2 if double_click else 1)
        except self._TRANSIENT_INPUT_ERRORS:
            # Don't let a transient OS-level click failure (e.g. a
            # permissions hiccup) take down the whole loop thread.
            log.exception("Click injection failed.")

    def _loop(self):
        _lower_current_thread_priority()
        try:
            self._loop_body()
        except Exception:
            # _do_click/_wait_until already handle the *expected*
            # transient failures. Anything that reaches here is an
            # actual bug - log it loudly and re-raise (rather than
            # swallowing it) so it isn't hidden, but ALWAYS still fall
            # through to the finally below: without that, a crash here
            # would leave _running set forever and start() would
            # refuse to ever run again until the app is restarted.
            log.exception("Click loop crashed unexpectedly.")
            raise
        finally:
            self._running.clear()

    def _loop_body(self):
        repeat_count = self._repeat_count
        count = 0

        next_click_time = time.perf_counter()

        # Cache the params snapshot across iterations and only pay for
        # a fresh lock + dict copy when update_params()/start() has
        # actually bumped the version since we last read it. At a fast
        # click interval this is the difference between one dict
        # allocation total (for a run with no live edits) versus one
        # per click - real CPU/GC pressure removed from the one loop
        # that runs continuously while the app is doing its job.
        cached_version = None
        params = None

        while True:
            if self._stop_flag.is_set():
                break
            if repeat_count >= 0 and count >= repeat_count:
                break

            with self._lock:
                if self._params_version != cached_version:
                    params = dict(self._params)
                    cached_version = self._params_version

            if params["use_fixed_pos"]:
                try:
                    self._mouse.position = (params["x"], params["y"])
                except self._TRANSIENT_INPUT_ERRORS:
                    log.exception("Failed to set cursor position.")

            self._do_click(params["button"], params["double_click"])

            count += 1
            # Plain attribute write, no lock: CPython guarantees this
            # single assignment is atomic under the GIL, and readers
            # (get_click_count(), the UI poll timer) only need an
            # up-to-date-ish progress number, not a torn-free
            # transaction with the click loop. Avoids a lock
            # acquisition on every single click.
            self._click_count = count

            if repeat_count >= 0 and count >= repeat_count:
                break

            interval_sec = params["interval_ms"] / 1000.0

            if interval_sec < self._CPU_FLOOR:
                time.sleep(0.001)
                next_click_time = time.perf_counter()
                continue

            next_click_time += interval_sec
            now = time.perf_counter()
            if next_click_time < now:
                next_click_time = now  # don't build up a backlog if behind

            self._wait_until(next_click_time)

    def _wait_until(self, target_time):
        """Sleep in small chunks so stop()/update_params() are picked up
        quickly, then tight-spin the last couple of milliseconds for
        accuracy."""
        while True:
            if self._stop_flag.is_set():
                return

            remaining = target_time - time.perf_counter()
            if remaining <= 0:
                return

            if remaining > self._SPIN_THRESHOLD:
                sleep_for = min(remaining - self._SPIN_THRESHOLD, self._MAX_CHUNK_SLEEP)
                time.sleep(max(sleep_for, 0.001))
            else:
                while (target_time - time.perf_counter()) > 0:
                    if self._stop_flag.is_set():
                        return