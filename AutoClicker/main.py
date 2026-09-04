# Publisher: ToshiroSky
# All rights reserved.

"""
main.py

Entry point. Run this to start Auto Clicker (`python main.py`), or point
the Nuitka build script at it (see build/AutoClicker.windows.build.ps1).

Kept as a thin wrapper so the actual window/app-setup code lives in
app/main_window.py alongside the rest of the package structure
(ui/, core/, config/, utils/) instead of at the project root.
"""

from app.main_window import main

if __name__ == "__main__":
    main()
