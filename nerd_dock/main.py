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
    from nerd_dock.app import NerdDockApp
    from nerd_dock.dictation import Dictation
    from nerd_dock.ibus_engine import IBusTextEntry
    from nerd_dock.portal_shortcut import PortalShortcut
    from nerd_dock.talk_mode import TalkMode

    text_entry = IBusTextEntry()
    api_key = load_api_key()

    def new_stream() -> StreamingSTT:
        return StreamingSTT(SERVER_URL, api_key, text_entry.commit_from_thread)

    logger.info("Dictation server: %s", asr_url(SERVER_URL))
    # argv carries --gapplication-service when D-Bus starts us: no window then.
    dictation = Dictation(new_stream, text_entry)
    talk_mode = TalkMode(dictation, PortalShortcut())
    return NerdDockApp(dictation, talk_mode).run(sys.argv)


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
