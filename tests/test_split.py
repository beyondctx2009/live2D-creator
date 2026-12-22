import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PWSH = shutil.which("pwsh")
CSC = next(iter(sorted(Path(os.environ.get("WINDIR", "/none")).glob(
    "Microsoft.NET/Framework*/v4*/csc.exe"))), None)
TOOL = Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts/split.ps1"
# A native program is needed to hit the real Windows command line limit.
STUB = """
using System; using System.IO;
class Stub { static int Main(string[] a) {
  string root = AppDomain.CurrentDomain.BaseDirectory;
  File.AppendAllText(root + "calls.txt", String.Join("\\u001f", a) + "\\n");
  if (File.Exists(root + "fail")) return 3;
  File.Copy(a[1], a[a.Length - 1]);
  return 0;
} }
"""


@unittest.skipUnless(sys.platform == "win32" and PWSH and CSC, "Requires Windows and PowerShell 7.3")
class SplitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.bin = Path(tmp.name)
        (cls.bin / "stub.cs").write_text(STUB)
        subprocess.check_output([CSC, "/nologo", f"/out:{cls.bin / 'photo craft.exe'}",
                                 cls.bin / "stub.cs"])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.base = self.folder / "base [1].psd"
        self.base.write_bytes(b"8BPS")
        self.dest = self.folder / "parts.psd"
        for name in ("calls.txt", "fail"):
            (self.bin / name).unlink(missing_ok=True)

    def invoke(self, plan, *args):
        path = self.folder / "plan.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        result = subprocess.run([PWSH, "-NoProfile", "-File", TOOL, "-PhotoCraft",
                                 self.bin / "photo craft.exe", "-SourcePsd", self.base, "-Plan", path,
                                 "-Destination", self.dest, *args], capture_output=True)
        log = self.bin / "calls.txt"
        calls = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
        return result, [c.split("\x1f") for c in calls]

    @staticmethod
    def plan(count, points=12):
        return [dict(source="front hair", name=f"髮束 {i}", overlap=4,
                     points=[[1200 + k, 800 + i] for k in range(points)]) for i in range(count)]

    def test_long_plan_runs_in_passes(self):
        result, calls = self.invoke(self.plan(80))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreater(len(calls), 1)
        self.assertEqual(calls[0][1], str(self.base))
        self.assertEqual(calls[-1][-1], str(self.dest))
        names = []
        for i, call in enumerate(calls):
            self.assertLess(len(subprocess.list2cmdline(call)), 32000)
            if i:
                self.assertEqual(call[1], calls[i - 1][-1])
                self.assertFalse(Path(call[1]).exists())
            steps = [(call[k + 1], json.loads(call[k + 3])) for k in range(2, len(call) - 2, 4)]
            self.assertEqual(steps[0][0], "layer.select")
            self.assertEqual(steps[-1][0], "select.deselect")
            names += [v["name"] for key, v in steps if key == "layer.setProps"]
        self.assertEqual(names, [f"髮束 {i}" for i in range(80)])
        self.assertTrue(self.dest.exists())

    def test_short_plan_and_failures(self):
        result, calls = self.invoke(self.plan(3))
        self.assertEqual((result.returncode, len(calls)), (0, 1), result.stderr)
        # An existing result is never replaced.
        result, calls = self.invoke(self.plan(3))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(calls), 1)

    def test_errors_leave_no_output(self):
        broken = self.plan(80)
        broken[-1]["points"] = [[1, 2]]
        for plan in (broken, self.plan(1, points=4000)):
            result, calls = self.invoke(plan)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(calls, [])
        (self.bin / "fail").touch()
        result, calls = self.invoke(self.plan(80))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(calls), 1)
        self.assertFalse(Path(calls[0][-1]).parent.exists())
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
