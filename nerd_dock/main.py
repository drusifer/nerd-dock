"""Main entry point for Nerd-Dock: logging and wiring."""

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

from nerd_dock.stt_stream import SERVER_URL, StreamingSTT, asr_url, load_api_key

logger = logging.getLogger("nerd_dock.main")


def _run_app() -> int:
    # Imported here so they only load after the GTK check.
    from pathlib import Path

    from gi.repository import GLib

    from nerd_dock.app import NerdDockApp
    from nerd_dock.cleanup import AgyCleaner
    from nerd_dock.cleanup_mode import CleanupMode
    from nerd_dock.codex_server import CodexCleaner
    from nerd_dock.comparison import Comparison
    from nerd_dock.dictation import Dictation
    from nerd_dock.ibus_engine import IBusTextEntry
    from nerd_dock.model_choice import ModelChoice
    from nerd_dock.other_models import ClaudeCleaner
    from nerd_dock.portal_shortcut import PortalShortcut
    from nerd_dock.sentence_cleanup import SentenceMode
    from nerd_dock.sounds import CLEANUP, CLOSED, FAILED, READY, Sounds
    from nerd_dock.talk_mode import TalkMode
    from nerd_dock.tinker_cleanup import InklingCleaner

    text_entry = IBusTextEntry()
    api_key = load_api_key()
    sounds = Sounds()

    def new_stream(on_text=None) -> StreamingSTT:
        return StreamingSTT(
            SERVER_URL,
            api_key,
            on_text or text_entry.commit_from_thread,
            on_open=lambda: sounds.play(READY),
            on_close=lambda: sounds.play(CLOSED),
            on_fail=lambda: sounds.play(FAILED),
        )

    logger.info("Dictation server: %s", asr_url(SERVER_URL))
    # argv carries --gapplication-service when D-Bus starts us: no window then.
    config = Path(GLib.get_user_config_dir()) / "nerd-dock"
    inkling = InklingCleaner(str(config / "tinker.env"))
    models = (AgyCleaner(), ClaudeCleaner(), CodexCleaner(), inkling)
    choice = ModelChoice(models, config / "cleanup-model")
    comparison = Comparison(
        models, config / "compare-mode", primary=lambda: choice.selected
    )
    cleanup = CleanupMode(
        choice,
        text_entry,
        config / "cleanup-mode",
        comparison=comparison,
        sentences=SentenceMode(config / "sentence-mode"),
    )
    cleanup.on_applied = lambda: sounds.play(CLEANUP)
    cleanup.on_failed = lambda: sounds.play(FAILED)
    dictation = Dictation(new_stream, text_entry, cleanup)
    dictation.on_failed = lambda: sounds.play(FAILED)
    talk_mode = TalkMode(dictation, PortalShortcut())
    try:
        return NerdDockApp(dictation, talk_mode, cleanup).run(sys.argv)
    finally:
        sounds.close()


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )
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
        logger.exception("Nerd-Dock failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
