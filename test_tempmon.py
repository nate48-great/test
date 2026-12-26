import tempfile
import unittest
from pathlib import Path

from tempmon import read_temps


class ReadTempsTest(unittest.TestCase):
    def test_converts_and_skips_unreadable(self):
        with tempfile.TemporaryDirectory() as root:
            for i, (name, temp) in enumerate([("cpu", "48500\n"), ("outside", "-2000\n"), ("broken", "")]):
                zone = Path(root, f"thermal_zone{i}")
                zone.mkdir()
                (zone / "type").write_text(name + "\n")
                (zone / "temp").write_text(temp)
            self.assertEqual(read_temps(root), [("cpu", 48.5), ("outside", -2.0)])


if __name__ == "__main__":
    unittest.main()
