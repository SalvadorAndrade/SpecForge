import tempfile
import unittest
from pathlib import Path

from SPEC_PROJECT_PACKAGE.cli import normalize


class NormalizeTests(unittest.TestCase):
    def test_normalize_csv_preserves_values_and_header(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "in.csv"
            output = root / "out.csv"
            source.write_text("id,value\n1,synthetic\n", encoding="utf-8")
            self.assertEqual(normalize(source, output), 1)
            self.assertEqual(output.read_text(encoding="utf-8"), "id,value\n1,synthetic\n")


if __name__ == "__main__":
    unittest.main()
