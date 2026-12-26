import tempfile
import unittest
from pathlib import Path

from tempmon import parse_windows_temps, read_temps


class ReadTempsTest(unittest.TestCase):
    def test_converts_and_skips_unreadable(self):
        with tempfile.TemporaryDirectory() as root:
            for i, (name, temp) in enumerate([("cpu", "48500\n"), ("outside", "-2000\n"), ("broken", "")]):
                zone = Path(root, f"thermal_zone{i}")
                zone.mkdir()
                (zone / "type").write_text(name + "\n")
                (zone / "temp").write_text(temp)
            self.assertEqual(read_temps(root), [("cpu", 48.5), ("outside", -2.0)])

    def test_parses_windows_output(self):
        temps = parse_windows_temps("\\_TZ.CPUZ|3232\n\\_TZ.IDLE|0\n\\_TZ.NONE|\n")
        self.assertEqual([(n, round(t, 2)) for n, t in temps], [("\\_TZ.CPUZ", 50.05)])


if __name__ == "__main__":
    unittest.main()
