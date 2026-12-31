"""Validate the installed calculation toolkit without importing the source checkout."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sysconfig
import unittest

from calc_suite import __version__, core


class InstalledToolkitTests(unittest.TestCase):
    def test_library_api(self):
        self.assertEqual(version("python-calculation-suite"), __version__)
        self.assertEqual(core.ohms_law_voltage(2, 5), 10)
        self.assertEqual(core.triangle_area(4, 3), 6)
        with self.assertRaises(ValueError):
            core.divide(3, 0)

    def test_console_script(self):
        script = Path(sysconfig.get_path("scripts")) / "calculation-suite"
        if not script.exists():
            script = script.with_suffix(".exe")
        result = subprocess.run(
            [str(script)], input="1\n2\n3\n0\n",
            capture_output=True, text=True, check=True,
        )
        self.assertIn("Result — Addition: 5.0", result.stdout)
        self.assertIn("Goodbye!", result.stdout)


if __name__ == "__main__":
    unittest.main()
