<#
Publisher: ToshiroSky
All rights reserved.
#>

<#
AutoClicker.windows.build.ps1

Windows-only Nuitka build script. Replaces AutoClicker.windows.spec
(PyInstaller) with an equivalent Nuitka --onefile build that aims for
the same trimmed-down bundle: only the PyQt6 submodules this app
actually imports (QtCore/QtGui/QtWidgets), only the Qt plugin
categories it actually needs (platform integration + native Windows
styling), and no Qt translation files.

WHY NUITKA INSTEAD OF PYINSTALLER
----------------------------------
PyInstaller ships bundled bytecode inside a Python interpreter it
carries with it. Nuitka instead compiles the app's Python source (and,
for --onefile, embeds the CPython runtime + compiled code + data
files) down to C and links a native binary, which tends to start
faster and is harder to false-positive as generic "packed Python
malware" with AV/SmartScreen heuristics than a PyInstaller bootloader.

WHAT THIS SCRIPT DOES, AND WHY (mirrors the retired .spec's reasoning)
-----------------------------------------------------------------------
- --enable-plugin=pyqt6
    Nuitka's own PyQt6 plugin. Like PyInstaller's PyQt6 hook, it only
    pulls in the Qt shared libraries this app actually imports from
    (QtCore/QtGui/QtWidgets) - grep across the source tree confirms
    that's the full set (single_instance.py used to also need
    PyQt6.QtNetwork for QLocalServer/QLocalSocket, but now implements
    single-instance detection directly against a Win32 mutex + event
    via ctypes instead - see that module's docstring).
- --include-qt-plugins=sensible,styles
    "sensible" is Nuitka's own curated minimal set (platform
    integration plugin only - qwindows.dll - nothing else). "styles"
    adds the windows11/windowsvista style plugins so the app still
    gets the native Windows 11 look. Together these are the Qt-plugin
    equivalent of what the old .spec deliberately left untouched.
    Neither "iconengines" (SVG) nor "imageformats" (TIFF/WEBP/etc.) is
    requested: the app only ever loads assets/icons/*.png, and PNG
    decoding is built directly into QtGui's core, so those plugin
    categories would be pure dead weight - exactly the reasoning the
    old .spec used to strip them post-hoc.
- --noinclude-qt-translations
    Auto Clicker never constructs a QTranslator anywhere (grep the
    source - it doesn't), so Qt's own qt_*.qm/qtbase_*.qm translation
    files would never be seen by any user in any locale.
- --nofollow-import-to=... (the long PyQt6.* list below)
    Belt-and-suspenders, same spirit as the old .spec's
    _UNUSED_QT_MODULES list: Nuitka already only compiles in modules
    that are actually imported, so none of these should ever be
    pulled in anyway. Listing them explicitly means a future
    accidental import of one of these (e.g. during a refactor) fails
    fast at build time instead of silently ballooning the bundle.
- --python-flag=no_asserts,no_docstrings
    Same effect as the old .spec's `optimize=2` (~= `python -OO`):
    strips assert statements and docstrings from the compiled code.
    Safe here - grep confirms zero `assert` statements in the
    application code (only in tests, which aren't part of this build).
- --windows-console-mode=disable
    Equivalent of PyInstaller's --windowed/console=False: no console
    window pops up behind the GUI.
- --product-name / --file-version / --product-version / --copyright /
  --file-description
    Replace version_info.txt (a PyInstaller-specific VSVersionInfo
    literal that Nuitka can't consume) - these populate the exact same
    "Details" tab fields on the built .exe's file Properties dialog.
    Kept as the single block below so there's one place to bump the
    version instead of a separate resource file. --file-description is
    passed as an empty string on purpose - without it, Nuitka fills
    "File description" in with $ProductName, and this keeps that field
    blank instead.
- --windows-icon-from-ico=assets\icons\icon.ico
    Brands the .exe itself, same as the old .spec's `icon=` argument.
    app_icon.py's own docstring already notes this .ico is never
    opened at runtime by the app - only consumed here, at build time.
- --include-data-files (icon.png / record.png / playback.png)
    The three PNGs the app actually opens at runtime (see
    app_icon.py) - deliberately not the whole assets/ folder, for the
    same reason the old .spec's `_app_datas` list was explicit rather
    than a wholesale folder copy.
- --assume-yes-for-downloads
    Nuitka downloads a couple of small helper components (e.g. a
    dependency walker) on first use; this avoids an interactive
    prompt blocking a CI/scripted build.
- --output-dir=dist / --output-filename=AutoClicker.exe
    Keeps the same dist\AutoClicker.exe output path the old PyInstaller
    build used, so tools/self_sign_windows.ps1 keeps working unchanged.
    dist\ is created under the project root (this script cd's there
    first - see below), not under build\, since build\ only holds
    packaging tooling, not build output.

PROJECT LAYOUT NOTE
--------------------
This script now lives in build\ alongside the rest of the packaging
tooling, one level below the project root that main.py, assets\, and
the app\/ui\/core\/config\/utils\ packages hang off of. It resolves
that root via $PSScriptRoot and cd's into it before invoking Nuitka,
so all the paths below (assets\icons\..., main.py) are still written
relative to the project root and can be run from anywhere.

NOT CARRIED OVER FROM THE OLD .SPEC
-------------------------------------
- UPX compression: Nuitka's onefile mode already compresses the
  payload itself (see --onefile-no-compression if you ever want to
  turn that off); layering UPX on top of a Nuitka binary is unsupported
  and not recommended, so there's deliberately no UPX step here.
- The `_UPX_EXCLUDE` stability margin for vcruntime140[_1].dll /
  python3*.dll: not applicable now that UPX isn't in the picture.

REQUIREMENTS
------------
    pip install -r requirements.txt -r requirements-build.txt
A working C compiler is also required (Nuitka will offer to fetch
MinGW64 automatically on Windows if MSVC isn't found - that's what
--assume-yes-for-downloads is unblocking above).

USAGE
-----
    .\build\AutoClicker.windows.build.ps1
    (run from the project root, or from anywhere - it cd's to the
    project root itself, see the PROJECT LAYOUT NOTE above)
#>

$ErrorActionPreference = "Stop"

# This script lives in build\; Nuitka needs to run from the project
# root so main.py, assets\icons\..., etc. resolve correctly below.
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

# ----------------------------------------------------------------------
# Single source of truth for the .exe's version-resource fields (used
# to live in version_info.txt, a PyInstaller-only file format).
# ----------------------------------------------------------------------
$ProductName     = "AutoClicker"
$FileVersion     = "2.0.0.0"
$ProductVersion  = "2.0.0.0"
$Copyright       = "Copyright (c) 2026 ToshiroSky. All rights reserved."
# Left blank on purpose: Nuitka falls back to $ProductName for the
# "File description" field on the .exe's Properties > Details tab if
# this isn't passed explicitly. Passing an empty string here overrides
# that fallback so the field is blank instead.
$FileDescription = ""

# Same belt-and-suspenders exclude list as the old .spec's
# _UNUSED_QT_MODULES - see the docstring above for why these are safe
# no-ops today and worth keeping as a tripwire.
$UnusedQtModules = @(
    "PyQt6.QtNetwork",
    "PyQt6.QtQml", "PyQt6.QtQuick", "PyQt6.QtQuickWidgets", "PyQt6.QtQuick3D",
    "PyQt6.QtMultimedia", "PyQt6.QtMultimediaWidgets", "PyQt6.QtSpatialAudio",
    "PyQt6.QtBluetooth", "PyQt6.QtNfc", "PyQt6.QtSerialPort",
    "PyQt6.QtPositioning", "PyQt6.QtSensors",
    "PyQt6.QtSql", "PyQt6.QtXml", "PyQt6.QtHelp", "PyQt6.QtDesigner",
    "PyQt6.QtPrintSupport", "PyQt6.QtPdf", "PyQt6.QtPdfWidgets",
    "PyQt6.QtDBus", "PyQt6.QtRemoteObjects",
    "PyQt6.QtWebSockets", "PyQt6.QtWebChannel", "PyQt6.QtNetworkAuth",
    "PyQt6.QtWebEngineCore", "PyQt6.QtWebEngineWidgets", "PyQt6.QtWebEngineQuick",
    "PyQt6.QtStateMachine", "PyQt6.QtSvg", "PyQt6.QtSvgWidgets",
    "PyQt6.QtOpenGL", "PyQt6.QtOpenGLWidgets",
    "PyQt6.QtTest", "PyQt6.QtCharts", "PyQt6.QtDataVisualization",
    "PyQt6.QtTextToSpeech", "PyQt6.QAxContainer",
    "PyQt6.Qt3DCore", "PyQt6.Qt3DRender", "PyQt6.Qt3DInput",
    "PyQt6.Qt3DLogic", "PyQt6.Qt3DAnimation", "PyQt6.Qt3DExtras",
    "PyQt6.QtGraphs", "PyQt6.QtGraphsWidgets"
)
$NoFollowArgs = $UnusedQtModules | ForEach-Object { "--nofollow-import-to=$_" }

$DataFileArgs = @(
    "--include-data-files=assets\icons\icon.png=assets\icons\icon.png",
    "--include-data-files=assets\icons\record.png=assets\icons\record.png",
    "--include-data-files=assets\icons\playback.png=assets\icons\playback.png"
)

$Args = @(
    "-m", "nuitka",
    "--mode=onefile",
    "--windows-console-mode=disable",
    "--enable-plugin=pyqt6",
    "--include-qt-plugins=sensible,styles",
    "--noinclude-qt-translations",
    "--python-flag=no_asserts,no_docstrings",
    "--assume-yes-for-downloads",
    "--product-name=$ProductName",
    "--file-version=$FileVersion",
    "--product-version=$ProductVersion",
    "--copyright=$Copyright",
    "--file-description=$FileDescription",
    "--windows-icon-from-ico=assets\icons\icon.ico",
    "--output-dir=dist",
    "--output-filename=AutoClicker.exe",
    "--report=build\compilation-report.xml"
) + $DataFileArgs + $NoFollowArgs + @("main.py")

Write-Host "Running: python $($Args -join ' ')"
python @Args

if ($LASTEXITCODE -ne 0) {
    throw "Nuitka build failed (exit code $LASTEXITCODE)."
}

Write-Host ""
Write-Host "Done. Output: dist\AutoClicker.exe"
Write-Host "(Optional) sign it with: .\build\tools\self_sign_windows.ps1 -ExePath dist\AutoClicker.exe -GenerateNewCert"