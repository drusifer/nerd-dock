"""Main entry point for SaySo: logging and wiring."""

import logging
import sys

try:
    import gi

    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    gi.require_version("IBus", "1.0")
    from gi.repository import Adw, IBus  # noqa: F401

    HAS_GRAPHICS = True
except (ImportError, ValueError) as e:
    HAS_GRAPHICS = False
    GRAPHICS_ERROR = e

from sayso import former_name, server_config
from sayso.stt_stream import StreamingSTT, asr_url

logger = logging.getLogger("sayso.main")


def _run_app() -> int:
    # Imported here so they only load after the GTK check.
    from pathlib import Path

    from gi.repository import GLib

    from sayso.app import SaySoApp
    from sayso.best_cleanup import BestCleaner
    from sayso.cleanup import AgyCleaner
    from sayso.cleanup_mode import CleanupMode
    from sayso.codex_server import CodexCleaner
    from sayso.comparison import Comparison
    from sayso.dictation import Dictation
    from sayso.first_cleanup import FirstCleaner
    from sayso.ibus_engine import IBusTextEntry, SaySoEngine
    from sayso.jev_judge import JevJudge
    from sayso.model_choice import ModelChoice
    from sayso.model_switches import ModelSwitches
    from sayso.other_models import ClaudeCleaner
    from sayso.portal_shortcut import PortalShortcut
    from sayso.sounds import CLEANUP, CLOSED, FAILED, READY, Sounds
    from sayso.talk_mode import TalkMode
    from sayso.tinker_cleanup import InklingCleaner

    text_entry = IBusTextEntry()
    sounds = Sounds()

    def new_stream(on_text=None) -> StreamingSTT:
        server = server_config.load()
        return StreamingSTT(
            server.url,
            server.api_key,
            on_text or text_entry.commit_from_thread,
            on_open=lambda: sounds.play(READY),
            on_close=lambda: sounds.play(CLOSED),
            on_fail=lambda: sounds.play(FAILED),
        )

    server = server_config.load()
    if server.problem:
        logger.warning(server.problem)
    else:
        logger.info("Dictation server: %s", asr_url(server.url))
    # argv carries --gapplication-service when D-Bus starts us: no window then.
    config = Path(GLib.get_user_config_dir()) / "sayso"
    inkling = InklingCleaner(str(config / "tinker.env"))
    models = (AgyCleaner(), ClaudeCleaner(), CodexCleaner(), inkling)
    switches = ModelSwitches(config / "models-off")
    judge = JevJudge(str(config / "typesafe.env"))
    best = BestCleaner(models, judge, switches)
    first = FirstCleaner(models, switches)
    choice = ModelChoice((*models, best, first), config / "cleanup-model")
    comparison = Comparison(
        models,
        config / "compare-mode",
        primary=lambda: choice.selected,
        groups=(best, first),
        switches=switches,
    )
    cleanup = CleanupMode(
        choice,
        text_entry,
        config / "cleanup-mode",
        comparison=comparison,
        memory=text_entry.memory,  # `fix` reads what the input method records
    )
    cleanup.on_applied = lambda: sounds.play(CLEANUP)
    cleanup.on_failed = lambda: sounds.play(FAILED)
    dictation = Dictation(
        new_stream,
        text_entry,
        cleanup,
        setup_problem=lambda: server_config.load().problem,
    )
    dictation.on_failed = lambda: sounds.play(FAILED)
    portal = PortalShortcut()
    SaySoEngine.on_shortcut_key_up = portal.key_up
    talk_mode = TalkMode(dictation, portal)
    try:
        return SaySoApp(dictation, talk_mode, cleanup).run(sys.argv)
    finally:
        sounds.close()


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )
    former_name.copy_config()  # before anything reads a setting
    if sys.argv[1:] == ["setup"]:
        # Needs no GTK: it only writes files and sets the shortcut.
        from sayso import desktop_setup

        return desktop_setup.run()
    if not HAS_GRAPHICS:
        logger.error(
            "GTK 4 / libadwaita / IBus are not available. Run "
            "'make install-system-deps' and use a desktop session. Error: %s",
            GRAPHICS_ERROR,
        )
        return 1
    try:
        return _run_app()
    except Exception:
        logger.exception("SaySo failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
