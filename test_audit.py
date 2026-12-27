from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import unittest
from zipfile import ZipFile
from audit import compare, sample


class SplitChecks(unittest.TestCase):
    def test_denominator(self):
        self.assertEqual(sample(), dict(training_files=2, training_unique=2, validation_files=3,
                                        validation_unique=2, shared_unique=1, validation_only=1,
                                        union_unique=3, validation_overlap=50.0))

    def test_empty_input_is_not_a_clean_bill_of_health(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                compare(folder, folder)

    def test_names_do_not_determine_overlap(self):
        with TemporaryDirectory() as folder:
            a, b = Path(folder)/"a.zip", Path(folder)/"b.zip"
            for archive, value in [(a, b"one"), (b, b"two")]:
                with ZipFile(archive, "w") as z:
                    z.writestr("train/SAME.JPG", value)
                    z.writestr("__MACOSX/._file.png", b"skip")
                    z.writestr("info.txt", b"skip")
            self.assertEqual(compare(a,b)["shared_unique"], 0)
            with ZipFile(b, "a") as z:
                z.writestr("val/changed.png", b"one")
            self.assertEqual(compare(a,b)["shared_unique"], 1)

    def test_cli_exit_status(self):
        command = [sys.executable, str(Path(__file__).with_name("audit.py")), "--demo"]
        result = subprocess.run(command+["--fail-on-overlap"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["validation_overlap"], 50.0)
        self.assertNotIn(".bmp", result.stdout)


if __name__ == "__main__":
    unittest.main()
