#!/usr/bin/env python3
import os
import sys
import signal
import threading
from importlib.resources import files
from pathlib import Path

from PySide6.QtGui  import QGuiApplication, QIcon
from PySide6.QtCore import QUrl, QSettings, QResource
from PySide6.QtQml  import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication

from .auth                import AuthManager
from .anilist_service      import AniListService
from .anime_themes_service import AnimeThemesService
from .themechanger import ThemeChanger
from .settings import Settings
from .about import About


def _configure_frozen_runtime():
    """Point Qt at the plugins/QML modules bundled by PyInstaller on Windows."""
    if not getattr(sys, "frozen", False):
        return

    bundle = Path(sys._MEIPASS)

    for plugin_dir in (
        bundle / "qt6" / "plugins",
        bundle / "PySide6" / "Qt" / "plugins",
        bundle / "PySide6" / "plugins",
    ):
        if plugin_dir.is_dir():
            # Override (not setdefault): PyInstaller's PySide6 runtime hook
            # points QT_PLUGIN_PATH at the wheel-style PySide6/plugins path,
            # which does not exist in the MSYS2-based Windows bundle. That
            # leaves Qt unable to load imageformat/TLS plugins (cover images
            # stay blank). On macOS the hook path is already correct and is
            # simply set to the same directory here.
            os.environ["QT_PLUGIN_PATH"] = str(plugin_dir)
            platforms = plugin_dir / "platforms"
            if platforms.is_dir():
                os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(platforms)
            break

    for qml_dir in (
        bundle / "qt6" / "qml",
        bundle / "PySide6" / "qml",
        bundle / "PySide6" / "Qt" / "qml",
    ):
        if qml_dir.is_dir():
            if qml_dir == bundle / "qt6" / "qml":
                # Windows/MSYS2 layout: override the hook's nonexistent
                # PySide6/qml path so bundled QML modules are found.
                os.environ["QML_IMPORT_PATH"] = str(qml_dir)
                os.environ["QML2_IMPORT_PATH"] = str(qml_dir)
            else:
                # macOS .app bundles split QML data across Resources and
                # Frameworks; preserve the hook's dual path if present.
                os.environ.setdefault("QML_IMPORT_PATH", str(qml_dir))
                os.environ.setdefault("QML2_IMPORT_PATH", str(qml_dir))
            break


def main():
    _configure_frozen_runtime()

    if not os.environ.get("QT_QUICK_CONTROLS_STYLE"):
        if sys.platform == "darwin":
            # Qt Quick Controls' built-in Fusion style works reliably with
            # Kirigami on macOS; org.kde.desktop relies on Qt private APIs
            # that may not match between Qt builds.
            os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
        else:
            os.environ["QT_QUICK_CONTROLS_STYLE"] = "org.kde.desktop"

    app = QGuiApplication(sys.argv)

    icon = QIcon.fromTheme("com.github.abdulrafaymirza.knilist")
    if icon.isNull():
        icon_file = files("knilist").joinpath("icon", "knilist.png")
        if icon_file.is_file():
            icon = QIcon(str(icon_file))
    app.setWindowIcon(icon)

    if getattr(sys, "frozen", False):
        icon_roots = [
            Path(sys._MEIPASS) / "share" / "icons",
            Path(sys._MEIPASS).parent / "Resources" / "share" / "icons",
        ]
        registered_icons = False
        for icon_root in icon_roots:
            if not icon_root.is_dir():
                continue
            for rcc_name in ("icontheme.rcc", "breeze-icons.rcc"):
                rcc_file = icon_root / rcc_name
                if rcc_file.is_file():
                    registered_icons |= bool(QResource.registerResource(str(rcc_file), "/breeze"))
        if registered_icons:
            QIcon.setThemeSearchPaths([":/"] + QIcon.themeSearchPaths())
            QIcon.setThemeName("breeze")

    app.setOrganizationName("knilist")
    app.setApplicationName("config")
    app.setDesktopFileName("com.github.abdulrafaymirza.knilist")

    signal.signal(signal.SIGINT, signal.SIG_DFL)

    engine = QQmlApplicationEngine()

    auth    = AuthManager()
    service = AniListService(auth)
    auth.loginSuccess.connect(service.fetchAnime)
    auth.loginSuccess.connect(service.fetchManga)
    auth.loginSuccess.connect(service.fetchHomeProfile)
    auth.loginSuccess.connect(service.fetchProfile)

    def _verify_pasted_token():
        # submitToken() has already stored the pasted token provisionally
        # and flipped isLoggedIn — this runs a Viewer query (the same one
        # AniListService already uses elsewhere) to confirm AniList
        # actually accepts it before anything else treats the user as
        # logged in. Runs on AniListService's existing worker thread
        # inside _fetch_viewer_raw/_gql, not the Qt UI thread.
        def _run():
            try:
                viewer = service._fetch_viewer_raw()
                if not viewer.get("id"):
                    raise RuntimeError("AniList returned no viewer for this token.")
                service._apply_viewer_bookkeeping(viewer)
                auth.confirmVerified()
            except Exception as exc:
                auth.rejectVerification(
                    f"That token wasn't accepted by AniList: {exc}"
                )

        threading.Thread(target=_run, daemon=True).start()

    auth.tokenPendingVerification.connect(_verify_pasted_token)

    settings = Settings()

    anime_themes_service = AnimeThemesService()

    theme_changer = ThemeChanger()
    theme_changer.restoreTheme()

    about = About()

    engine.rootContext().setContextProperty("authManager",       auth)
    engine.rootContext().setContextProperty("anilistService",    service)
    engine.rootContext().setContextProperty("animeThemesService", anime_themes_service)
    engine.rootContext().setContextProperty("themeChanger", theme_changer)
    engine.rootContext().setContextProperty("settings", settings)
    engine.rootContext().setContextProperty("about", about)

    base_path = files("knilist").joinpath("qml", "Main.qml")
    engine.load(QUrl.fromLocalFile(str(base_path)))

    if not engine.rootObjects():
        sys.exit(-1)

    if auth.isLoggedIn:
        service.fetchAnime()
        service.fetchManga()
        service.fetchHomeProfile()
        service.fetchProfile()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
