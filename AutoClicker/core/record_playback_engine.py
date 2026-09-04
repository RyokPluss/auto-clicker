# Publisher: ToshiroSky
# All rights reserved.

"""
record_playback_engine.py

Records mouse moves/clicks/scrolls and keyboard presses with relative
timestamps, and plays a recorded sequence back. Two classes, mirroring
click_engine.py's shape so the rest of the app already knows how to
treat them:

    RecordEngine   - start()/stop()/is_recording(), backed by pynput
                     mouse+keyboard Listeners (which run their own
                     threads already; nothing extra needed here).
    PlaybackEngine - start(events, ...)/stop()/is_running(), backed by
                     a single background thread driving pynput
                     Controllers, same start/stop/poll shape as
                     ClickEngine.

Recorded events are plain JSON-serializable dicts (see _serialize_key/
_deserialize_key for the one field - keyboard keys - that isn't
JSON-native on its own), so a recording can be saved/loaded as a
regular .json macro file by record_playback_dialog.py.
"""

import time
import threading

from pynput.mouse import Button, Controller as MouseController, Listener as MouseListener
from pynput.keyboard import (
    Key, KeyCode, Controller as KeyboardController, Listener as KeyboardListener,
)

from utils.logging_setup import get_logger

log = get_logger("record_playback_engine")

# Exception types a transient, environment-level input failure can
# legitimately raise. Mirrors click_engine.py's _TRANSIENT_INPUT_ERRORS:
# deliberately does NOT include TypeError/AttributeError/KeyError/etc,
# since those mean a bug in this code (or a corrupt macro file) and
# should surface rather than being logged-and-swallowed forever.
_TRANSIENT_INPUT_ERRORS = (OSError, RuntimeError)


# ----------------------------------------------------------------------
# Key (de)serialization
#
# pynput represents a keyboard key as either a Key enum member (named
# keys: esc, f6, ctrl_l, ...) or a KeyCode (character keys / raw
# virtual-key codes). Neither is JSON-native, so every recorded key
# event stores one of these three shapes instead:
#   {"kind": "special", "name": "f6"}   - Key.f6
#   {"kind": "char", "char": "a"}       - KeyCode.from_char("a")
#   {"kind": "vk", "vk": 65}            - KeyCode.from_vk(65) fallback
# ----------------------------------------------------------------------
def _serialize_key(key):
    if isinstance(key, Key):
        return {"kind": "special", "name": key.name}
    if isinstance(key, KeyCode):
        if key.char is not None:
            return {"kind": "char", "char": key.char}
        if key.vk is not None:
            return {"kind": "vk", "vk": key.vk}
    return None


def _deserialize_key(data):
    if not data:
        return None
    kind = data.get("kind")
    try:
        if kind == "special":
            return getattr(Key, data["name"])
        if kind == "char":
            return KeyCode.from_char(data["char"])
        if kind == "vk":
            return KeyCode.from_vk(int(data["vk"]))
    except (AttributeError, KeyError, ValueError, TypeError):
        log.warning("Couldn't reconstruct recorded key %r; skipping.", data)
    return None


class RecordEngine:
    """
    Records mouse moves (throttled), clicks, scrolls, and keyboard
    presses/releases into a flat, time-ordered list of dicts, each
    timestamped in seconds relative to start().

    Usage:
        engine = RecordEngine()
        engine.start(on_stop_requested=self._esc_pressed)
        ...
        events = engine.stop()   # or: the on_stop_requested callback
                                  # fires when the user presses Esc,
                                  # and events are already sitting in
                                  # get_events() at that point.

    Esc is reserved as the "end the recording" key system-wide (the
    recording dialog hides itself while recording, so there's no
    on-screen Stop button to click) and is never itself recorded as an
    action.
    """

    # Throttle: only keep a "move" sample this often, so a recording
    # doesn't end up with hundreds of near-duplicate mouse-move events
    # per second of normal hand movement. 0.02s = 50 samples/sec -
    # enough to capture the actual path shape; playback smooths the
    # gaps between samples via interpolation (see PlaybackEngine),
    # so this doesn't need to be pushed any higher just for smoothness.
    _MOVE_MIN_INTERVAL = 0.02  # seconds

    # Safety net against unbounded memory growth if a recording is
    # accidentally left running for a long time (Esc not reaching the
    # app because focus is elsewhere, a remote/scripted session no one
    # is watching, etc). At the throttled move-sample rate above, this
    # cap alone represents multiple hours of continuous recording, so
    # it's not something a normal recording session should ever come
    # close to - it's just a floor under "how much this can end up
    # holding in memory" rather than a real-world usage limit.
    _MAX_EVENTS = 200_000

    def __init__(self):
        self._mouse_listener = None
        self._keyboard_listener = None
        self._lock = threading.Lock()
        self._events = []
        self._start_time = None
        self._last_move_t = 0.0
        self._recording = threading.Event()
        self._on_stop_requested = None

    def start(self, on_stop_requested=None):
        """Starts recording. on_stop_requested (optional) is called -
        from the keyboard listener thread, not the Qt thread - the
        moment Esc ends the recording, so the caller can hop back onto
        its own thread (e.g. via QTimer.singleShot(0, ...)) to update
        the UI."""
        if self.is_recording():
            return False

        self._on_stop_requested = on_stop_requested
        with self._lock:
            self._events = []
        self._start_time = time.perf_counter()
        self._last_move_t = 0.0
        self._recording.set()

        self._mouse_listener = MouseListener(
            on_move=self._on_move, on_click=self._on_click, on_scroll=self._on_scroll,
        )
        self._keyboard_listener = KeyboardListener(
            on_press=self._on_key_press, on_release=self._on_key_release,
        )
        self._mouse_listener.start()
        self._keyboard_listener.start()
        return True

    def stop(self):
        """Stops recording (if active) and returns the recorded events."""
        self._recording.clear()
        self._stop_listeners()
        return self.get_events()

    def is_recording(self):
        return self._recording.is_set()

    def get_events(self):
        with self._lock:
            return list(self._events)

    def get_event_count(self):
        with self._lock:
            return len(self._events)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    def _stop_listeners(self):
        # pynput's Listener.stop() just flags the listener to exit and
        # doesn't block, so this is safe to call from within one of
        # the listener's own callbacks (see _on_key_press below).
        for listener in (self._mouse_listener, self._keyboard_listener):
            if listener is not None:
                try:
                    listener.stop()
                except Exception:
                    pass
        self._mouse_listener = None
        self._keyboard_listener = None

    def _now(self):
        return time.perf_counter() - self._start_time

    def _append(self, event):
        stop_now = False
        with self._lock:
            if len(self._events) >= self._MAX_EVENTS:
                return  # already at the cap; drop stragglers from any race
            self._events.append(event)
            if len(self._events) >= self._MAX_EVENTS:
                stop_now = True
        if stop_now:
            self._auto_stop_on_limit()

    def _auto_stop_on_limit(self):
        """Recording hit _MAX_EVENTS - stop it the same way Esc does
        (see _on_key_press), so on_stop_requested still fires and the
        UI notices instead of the recording silently running forever
        with no more events actually being kept."""
        if not self._recording.is_set():
            return
        log.warning(
            "Recording hit the %d-event safety cap; stopping it "
            "automatically.", self._MAX_EVENTS,
        )
        self._recording.clear()
        self._stop_listeners()
        if self._on_stop_requested is not None:
            self._on_stop_requested()

    def _on_move(self, x, y):
        if not self._recording.is_set():
            return False
        t = self._now()
        if t - self._last_move_t < self._MOVE_MIN_INTERVAL:
            return
        self._last_move_t = t
        self._append({"type": "move", "t": t, "x": int(x), "y": int(y)})

    def _on_click(self, x, y, button, pressed):
        if not self._recording.is_set():
            return False
        self._append({
            "type": "click", "t": self._now(), "x": int(x), "y": int(y),
            "button": button.name, "pressed": bool(pressed),
        })

    def _on_scroll(self, x, y, dx, dy):
        if not self._recording.is_set():
            return False
        self._append({
            "type": "scroll", "t": self._now(), "x": int(x), "y": int(y),
            "dx": int(dx), "dy": int(dy),
        })

    def _on_key_press(self, key):
        if not self._recording.is_set():
            return False
        if key == Key.esc:
            # Esc ends the recording; it's a control action, not
            # something to play back. Stop both listeners (not just
            # this one) so the mouse listener's thread doesn't keep
            # accumulating events after we've already flagged done.
            self._recording.clear()
            self._stop_listeners()
            if self._on_stop_requested is not None:
                self._on_stop_requested()
            return False
        self._append({
            "type": "key", "t": self._now(), "action": "press",
            "key": _serialize_key(key),
        })

    def _on_key_release(self, key):
        if not self._recording.is_set() or key == Key.esc:
            return False
        self._append({
            "type": "key", "t": self._now(), "action": "release",
            "key": _serialize_key(key),
        })


class PlaybackEngine:
    """
    Replays a recorded event list on a background thread, driving
    pynput Controllers and honoring the original relative timing
    between events (optionally scaled by `speed`).

    Same start()/stop()/is_running() shape as ClickEngine, so the
    dialog can poll it exactly the way AutoClickerWindow polls
    ClickEngine.

    Usage:
        engine = PlaybackEngine()
        engine.start(events, repeat_count=1, speed=1.0)
        ...
        engine.is_running()   # poll this to notice a finite run ending
        ...
        engine.stop()
    """

    BUTTON_MAP = {"left": Button.left, "right": Button.right, "middle": Button.middle}

    # How often to update cursor position while gliding between two
    # recorded points (see _interpolate_move). ~60Hz reads as smooth
    # to the eye; recorded samples themselves come in at 50Hz (see
    # RecordEngine._MOVE_MIN_INTERVAL), so this is comfortably above
    # that and isn't the bottleneck.
    _INTERP_INTERVAL = 1.0 / 60

    def __init__(self):
        self._mouse = MouseController()
        self._keyboard = KeyboardController()
        self._thread = None
        self._running = threading.Event()
        self._stop_flag = threading.Event()
        self._events = []
        self._repeat_count = 1
        self._speed = 1.0
        self._loop_count = 0

    def start(self, events, repeat_count=1, speed=1.0):
        """
        events: the list produced by RecordEngine.get_events() (or
        loaded from a saved macro file).
        repeat_count: -1 (or None) for "until stopped", else a
        positive integer for a fixed number of full passes.
        speed: playback speed multiplier (2.0 = twice as fast, i.e.
        half the recorded delays).
        """
        if self.is_running():
            return False
        if not events:
            return False

        self._events = list(events)
        self._repeat_count = -1 if repeat_count is None else int(repeat_count)
        self._speed = max(float(speed), 0.01)
        self._loop_count = 0

        self._stop_flag.clear()
        self._running.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        self._stop_flag.set()
        thread = self._thread
        if thread is not None:
            thread.join(timeout=1.0)
        self._running.clear()

    def is_running(self):
        return self._running.is_set()

    def get_loop_count(self):
        """How many full passes over the recorded events have
        completed so far in the current run."""
        return self._loop_count

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    def _loop(self):
        try:
            self._loop_body()
        except Exception:
            # Same reasoning as ClickEngine._loop: log it loudly and
            # re-raise rather than swallow, but always fall through to
            # the finally so _running gets cleared and start() isn't
            # refused forever after a crash.
            log.exception("Playback loop crashed unexpectedly.")
            raise
        finally:
            self._running.clear()

    def _loop_body(self):
        count = 0
        while True:
            if self._stop_flag.is_set():
                return
            if self._repeat_count >= 0 and count >= self._repeat_count:
                return
            self._play_once()
            count += 1
            self._loop_count = count

    def _play_once(self):
        pass_start = time.perf_counter()
        last_target_time = pass_start
        last_x, last_y = self._mouse.position
        for event in self._events:
            if self._stop_flag.is_set():
                return
            target_time = pass_start + (event["t"] / self._speed)

            # Events that carry a position (move/click/scroll) get the
            # cursor glided smoothly toward them over the gap since the
            # previous positioned event, instead of jumping there the
            # instant target_time arrives. Recorded points are ~50Hz
            # (RecordEngine._MOVE_MIN_INTERVAL) with real gaps between
            # them wherever the pointer was moving fast, so without
            # this the cursor visibly teleported between samples.
            if "x" in event and "y" in event:
                end_x, end_y = event["x"], event["y"]
                self._interpolate_move(last_target_time, target_time, last_x, last_y, end_x, end_y)
                last_x, last_y = end_x, end_y
            else:
                self._wait_until(target_time)

            last_target_time = target_time
            if self._stop_flag.is_set():
                return
            # Snaps to the exact recorded coordinates and performs the
            # action (press/release/scroll/key) - the interpolation
            # above only handles the glide leading up to this moment,
            # so timing/position precision here is unaffected.
            self._apply_event(event)

    def _interpolate_move(self, seg_start_time, seg_end_time, start_x, start_y, end_x, end_y):
        """Moves the cursor from (start_x, start_y) to (end_x, end_y)
        at ~_INTERP_INTERVAL steps, timed to land exactly at
        seg_end_time. No-ops (falls through to a plain wait) if the
        segment is effectively instantaneous or the endpoints match -
        no point animating a click that landed on the same pixel as
        the previous event."""
        duration = seg_end_time - seg_start_time
        if duration <= 0 or (start_x == end_x and start_y == end_y):
            self._wait_until(seg_end_time)
            return
        while True:
            if self._stop_flag.is_set():
                return
            now = time.perf_counter()
            if now >= seg_end_time:
                return
            frac = max(0.0, min(1.0, (now - seg_start_time) / duration))
            x = start_x + (end_x - start_x) * frac
            y = start_y + (end_y - start_y) * frac
            self._mouse.position = (int(round(x)), int(round(y)))
            time.sleep(min(self._INTERP_INTERVAL, seg_end_time - now))

    def _wait_until(self, target_time):
        """Sleep in small chunks so stop() is picked up quickly rather
        than only after a long final wait."""
        while True:
            if self._stop_flag.is_set():
                return
            remaining = target_time - time.perf_counter()
            if remaining <= 0:
                return
            time.sleep(min(remaining, 0.01))

    def _apply_event(self, event):
        etype = event.get("type")
        try:
            if etype == "move":
                self._mouse.position = (event["x"], event["y"])
            elif etype == "click":
                self._mouse.position = (event["x"], event["y"])
                btn = self.BUTTON_MAP.get(event.get("button"), Button.left)
                if event.get("pressed"):
                    self._mouse.press(btn)
                else:
                    self._mouse.release(btn)
            elif etype == "scroll":
                self._mouse.position = (event["x"], event["y"])
                self._mouse.scroll(event.get("dx", 0), event.get("dy", 0))
            elif etype == "key":
                key = _deserialize_key(event.get("key"))
                if key is None:
                    return
                if event.get("action") == "press":
                    self._keyboard.press(key)
                else:
                    self._keyboard.release(key)
        except _TRANSIENT_INPUT_ERRORS:
            log.exception("Playback action failed (event=%r).", event)