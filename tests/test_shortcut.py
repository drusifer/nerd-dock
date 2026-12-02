"""GNOME shortcut installation against an in-memory gsettings."""

import ast
import unittest

from nerd_dock import shortcut

OTHER = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/"


class FakeSettings:
    def __init__(self) -> None:
        item = f"{shortcut.ITEM_SCHEMA}:{OTHER}"
        self.values = {
            (shortcut.LIST_SCHEMA, "custom-keybindings"): repr([OTHER]),
            (item, "binding"): repr("<Super>z"),
            (item, "command"): repr("/opt/other.sh"),
        }

    def __call__(self, verb: str, schema: str, key: str = "", value: str = "") -> str:
        if verb == "reset-recursively":
            for entry in [k for k in self.values if k[0] == schema]:
                del self.values[entry]
        if verb == "set":
            self.values[(schema, key)] = value
        return self.values.get((schema, key), repr(""))

    def read(self, path: str, key: str):
        return ast.literal_eval(self.values[(f"{shortcut.ITEM_SCHEMA}:{path}", key)])


class TestShortcut(unittest.TestCase):
    def test_replaces_the_other_entry_and_is_repeatable(self) -> None:
        settings = FakeSettings()
        shortcut.install(settings)
        shortcut.install(settings)
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "<Super>z")
        self.assertEqual(settings.read(shortcut.OUR_PATH, "command"), shortcut.COMMAND)
        other = f"{shortcut.ITEM_SCHEMA}:{OTHER}"
        self.assertEqual([k for k in settings.values if k[0] == other], [])
        paths = ast.literal_eval(
            settings.values[(shortcut.LIST_SCHEMA, "custom-keybindings")]
        )
        self.assertEqual(paths, [shortcut.OUR_PATH])

    def test_the_key_is_taken_and_given_back(self) -> None:
        settings = FakeSettings()
        shortcut.set_enabled(False, settings)  # not installed: nothing to change
        self.assertNotIn(shortcut.OUR_PATH, str(settings.values))
        shortcut.install(settings)
        shortcut.set_enabled(False, settings)
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "")
        shortcut.set_enabled(True, settings)
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "<Super>z")
        item = f"{shortcut.ITEM_SCHEMA}:{shortcut.OUR_PATH}"
        settings("set", item, "binding", repr("F9"))  # moved by the user
        shortcut.set_enabled(False, settings)
        shortcut.set_enabled(True, settings)
        self.assertEqual(settings.read(shortcut.OUR_PATH, "binding"), "F9")


if __name__ == "__main__":
    unittest.main()
