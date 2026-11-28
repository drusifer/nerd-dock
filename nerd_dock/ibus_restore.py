"""Sets an IBus engine once Nerd-Dock has disconnected. Run by ``ibus_engine``.

Usage: ``python -m nerd_dock.ibus_restore ENGINE_NAME``
"""

import sys
import time

import gi

gi.require_version("IBus", "1.0")
from gi.repository import IBus

SETTLE_SECONDS = 1.0  # let IBus notice that Nerd-Dock is gone


def main(argv: list[str] | None = None) -> int:
    name = (sys.argv[1:] if argv is None else argv)[0]
    time.sleep(SETTLE_SECONDS)
    IBus.init()
    return 0 if IBus.Bus().set_global_engine(name) else 1


if __name__ == "__main__":
    sys.exit(main())
