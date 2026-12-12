"""i3-only leftover GUI cleanup must never remove i3, and must target screensavers."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS = ROOT / "defaults" / "main.yml"


def _load_defaults() -> dict:
    return yaml.safe_load(DEFAULTS.read_text(encoding="utf-8")) or {}


class I3OnlyDefaultsTests(unittest.TestCase):
    def test_i3_only_defaults_are_opt_in(self) -> None:
        defaults = _load_defaults()
        self.assertFalse(defaults.get("regolith_i3_only"))

    def test_keep_packages_are_never_removed(self) -> None:
        defaults = _load_defaults()
        keep = set(defaults["regolith_i3_keep_packages"])
        remove = set(defaults["regolith_i3_remove_packages"])
        self.assertTrue(keep)
        overlap = keep & remove
        self.assertEqual(overlap, set(), msg=f"keep/remove overlap: {sorted(overlap)}")
        for pkg in ("i3", "i3-wm", "i3lock", "i3status", "xss-lock"):
            self.assertIn(pkg, keep)
            self.assertNotIn(pkg, remove)

    def test_remove_list_covers_leftover_screensavers_and_sessions(self) -> None:
        defaults = _load_defaults()
        remove = set(defaults["regolith_i3_remove_packages"])
        for pkg in (
            "xscreensaver",
            "xscreensaver-data",
            "xscreensaver-gl",
            "gnome-screensaver",
            "cinnamon-screensaver",
            "xfce4-screensaver",
            "light-locker",
            "xfce4-session",
            "gnome-session",
            "cinnamon",
        ):
            self.assertIn(pkg, remove)

    def test_idle_inhibit_packages_include_caffeine_and_xssproxy(self) -> None:
        defaults = _load_defaults()
        idle = set(defaults["regolith_i3_idle_packages"])
        self.assertIn("caffeine", idle)
        self.assertIn("xssproxy", idle)
        self.assertIn("x11-xserver-utils", idle)

    def test_idle_inhibit_helper_is_valid_shell(self) -> None:
        script = ROOT / "files" / "i3_only" / "firefox-jellyfin-idle-inhibit.sh"
        result = subprocess.run(
            ["bash", "-n", str(script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)


if __name__ == "__main__":
    unittest.main()
