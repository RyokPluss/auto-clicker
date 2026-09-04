# Publisher: ToshiroSky
# All rights reserved.

"""
screen_utils.py

Small helper for validating an absolute screen coordinate against the
monitors that are actually connected right now.

Why this exists: a fixed click position (set via "Pick location",
then persisted to config.json) is only meaningful for the monitor
layout that was active when it was picked. If a monitor gets
unplugged, a display is reconfigured (resolution/arrangement change),
or a config.json gets copied to a different machine, that saved
(x, y) can end up pointing at a screen that no longer exists.
Windows will still happily deliver a SendInput click "somewhere" in
that case, silently clicking whatever's under the stale coordinate
(or nothing at all) instead of the location the user actually meant -
with no indication anything went wrong. This lets callers check for
that up front instead of clicking blind.
"""

from PyQt6.QtWidgets import QApplication


def is_point_on_any_screen(x, y):
    """True if (x, y) falls within the geometry of at least one
    currently connected screen (evaluated fresh on every call, since
    the set of connected screens can change at any time)."""
    for screen in QApplication.screens():
        if screen.geometry().contains(x, y):
            return True
    return False
