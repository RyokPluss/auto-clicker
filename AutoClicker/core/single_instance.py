# Publisher: ToshiroSky
# All rights reserved.

"""
single_instance.py

Stops a second copy of the app from ever actually starting - launching
it again (double-clicking the exe, a shortcut, "Open" from the OS,
etc.) while one is already running just brings the existing window to
the front instead of opening a duplicate.

Implemented directly against two small, well-documented Win32 kernel
objects via ctypes, rather than PyQt6.QtNetwork's QSharedMemory +
QLocalServer/QLocalSocket:

1. A named Mutex (CreateMutexW) as the lock. Whichever process calls
   CreateMutexW first for a given name "wins" it; every later caller
   gets a handle to that same kernel object, and GetLastError()
   reports ERROR_ALREADY_EXISTS, which is how they know they're not
   first. This is atomic at the OS level - the same guarantee
   QSharedMemory gave us, so it's still safe if two copies launch at
   almost exactly the same moment.

   Unlike QSharedMemory, a named mutex needs no manual stale-state
   cleanup at all: Windows automatically releases a mutex (and lets a
   later CreateMutexW actually create a fresh one) the instant its
   owning process exits or is killed, crash or not. The old
   attach()+detach()-before-create() dance existed purely to work
   around QSharedMemory not doing that on its own.

2. A named auto-reset Event (CreateEventW) as the "someone tried to
   launch me again" signal. CreateEventW with a name that already
   exists just returns a handle to the *existing* event object
   instead of creating a new one (its bInitialState argument is
   ignored in that case) - so a later launch calls CreateEventW with
   the same name and SetEvent()s it; the first instance waits on it
   from a background thread and emits activation_requested when it's
   signaled. Emitting a Qt signal is thread-safe regardless of which
   thread emits it: since this QObject's thread affinity is whatever
   thread constructed it (the GUI thread here), slots connected to it
   are still invoked there, via an automatic queued connection.

Neither of these opens a TCP/UDP socket, resolves DNS, or does
anything that leaves the local Windows session - same as the old
QLocalServer/QLocalSocket approach, just without pulling in the whole
QtNetwork module (and its DLL) for what's fundamentally two small
kernel-object calls. AutoClicker.windows.spec now excludes
PyQt6.QtNetwork from the frozen build entirely as a result.
"""

import ctypes
import threading
from ctypes import wintypes

from PyQt6.QtCore import QObject, pyqtSignal

from utils.logging_setup import get_logger

log = get_logger("single_instance")

# Namespaced and specific enough to be very unlikely to collide with
# an unrelated app's named objects on the same machine. Bump the
# suffix (e.g. "-v2") if this ever needs to stop recognizing older
# still-running instances after an update.
_KEY = "com.toshirosky.autoclicker.single-instance-v1"

# "Local\" scopes these to the current login session (as opposed to
# "Global\", which needs a privilege normal desktop apps don't have
# and isn't needed here anyway - every instance of this app runs in
# the same user session).
_MUTEX_NAME = "Local\\" + _KEY + ".mutex"
_EVENT_NAME = "Local\\" + _KEY + ".activate-event"

_ERROR_ALREADY_EXISTS = 183
_WAIT_OBJECT_0 = 0
_WAIT_FAILED = 0xFFFFFFFF
_WATCH_POLL_MS = 500  # how often the watch thread wakes up to check for shutdown

_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

_kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateMutexW.restype = wintypes.HANDLE

_kernel32.CreateEventW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateEventW.restype = wintypes.HANDLE

_kernel32.SetEvent.argtypes = [wintypes.HANDLE]
_kernel32.SetEvent.restype = wintypes.BOOL

_kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
_kernel32.WaitForSingleObject.restype = wintypes.DWORD

_kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
_kernel32.CloseHandle.restype = wintypes.BOOL


class SingleInstanceGuard(QObject):
    """
    Usage (see main() in auto_clicker_app.py):

        guard = SingleInstanceGuard()
        if not guard.try_acquire():
            guard.notify_running_instance()
            sys.exit(0)
        # ... create the main window ...
        guard.activation_requested.connect(window.tray.restore_from_tray)
        ...
        guard.release()  # on clean shutdown
    """

    # Emitted (on the first/owning instance) whenever a later launch
    # attempt is detected, so the app can bring its window forward.
    activation_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mutex_handle = None
        self._event_handle = None
        self._watch_thread = None
        self._stop_watching = threading.Event()

    def try_acquire(self):
        """
        Call once, right after creating QApplication and before
        creating any windows. Returns True if this is the only
        instance - the caller should proceed with startup normally.
        Returns False if another instance already holds the lock - the
        caller should call notify_running_instance() and exit without
        creating a window.
        """
        self._mutex_handle = _kernel32.CreateMutexW(None, False, _MUTEX_NAME)
        if not self._mutex_handle:
            # CreateMutexW itself failed - extremely unlikely (it's
            # about as basic a Win32 call as they come). Don't fail
            # startup over it; proceed without single-instance
            # protection rather than refuse to launch at all.
            log.error("CreateMutexW failed (error %s); proceeding without "
                       "single-instance protection.", ctypes.get_last_error())
            return True

        if ctypes.get_last_error() == _ERROR_ALREADY_EXISTS:
            log.info("Another instance already holds the single-instance "
                      "lock; this launch will hand off to it.")
            _kernel32.CloseHandle(self._mutex_handle)
            self._mutex_handle = None
            return False

        # We're the first/only instance - create the activation event
        # and start watching it on a background thread so a later
        # launch attempt can signal us to come to the foreground.
        self._event_handle = _kernel32.CreateEventW(None, False, False, _EVENT_NAME)
        if not self._event_handle:
            log.warning("CreateEventW failed (error %s); a later launch "
                        "attempt won't be able to bring this window "
                        "forward.", ctypes.get_last_error())
            return True

        self._watch_thread = threading.Thread(
            target=self._watch_for_activation, daemon=True)
        self._watch_thread.start()
        return True

    def _watch_for_activation(self):
        # Runs on a background thread for the whole life of the app.
        # Wakes up periodically (rather than blocking indefinitely) so
        # release() can ask it to stop during a clean shutdown instead
        # of leaving it blocked in the kernel wait forever.
        while not self._stop_watching.is_set():
            result = _kernel32.WaitForSingleObject(self._event_handle, _WATCH_POLL_MS)
            if result == _WAIT_OBJECT_0:
                self.activation_requested.emit()
            elif result == _WAIT_FAILED:
                log.warning("WaitForSingleObject on the activation event "
                            "failed (error %s); stopping the watch thread.",
                            ctypes.get_last_error())
                return

    def notify_running_instance(self):
        """
        Call after try_acquire() returns False. Signals the running
        instance's activation event so it emits activation_requested
        and raises its window; this instance should exit immediately
        afterward regardless of whether the signal reaches it (if it
        doesn't, the other instance is still running - there's nothing
        else productive this instance can do).
        """
        event_handle = _kernel32.CreateEventW(None, False, False, _EVENT_NAME)
        if not event_handle:
            log.warning("Could not reach the running instance's activation "
                        "event (error %s). It's still running; exiting "
                        "anyway.", ctypes.get_last_error())
            return
        try:
            _kernel32.SetEvent(event_handle)
        finally:
            _kernel32.CloseHandle(event_handle)

    def release(self):
        """
        Call once during clean shutdown (see main()) to stop the watch
        thread and close the held handles. Not strictly required for
        correctness - Windows releases the mutex automatically on
        process exit regardless - but it makes shutdown deterministic
        instead of relying on process teardown, and avoids leaving the
        watch thread's kernel wait outstanding a moment longer than it
        needs to be.
        """
        self._stop_watching.set()
        if self._watch_thread is not None:
            self._watch_thread.join(timeout=1.0)
            self._watch_thread = None
        if self._event_handle:
            _kernel32.CloseHandle(self._event_handle)
            self._event_handle = None
        if self._mutex_handle:
            _kernel32.CloseHandle(self._mutex_handle)
            self._mutex_handle = None