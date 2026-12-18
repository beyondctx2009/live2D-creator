import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PWSH = shutil.which("pwsh")
TOOL = Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts/atlas_bleed.ps1"


@unittest.skipUnless(sys.platform == "win32" and PWSH, "Requires Windows and PowerShell 7")
class AtlasTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.source = self.folder / "edge [1].png"
        self.dest = self.folder / "result.png"
        self.ps("""
            Add-Type -AssemblyName System.Drawing
            $b = [Drawing.Bitmap]::new(5,3)
            $b.SetPixel(4,0,[Drawing.Color]::FromArgb(83,130,42,215))
            $b.Save('edge [1].png',[Drawing.Imaging.ImageFormat]::Png)
            $b.Dispose()
        """)

    def ps(self, code):
        return subprocess.check_output([PWSH, "-NoProfile", "-Command",
                                        "$ErrorActionPreference='Stop';" + code],
                                       cwd=self.folder, text=True).strip()

    def invoke(self, *args, fail=False):
        result = subprocess.run([PWSH, "-NoProfile", "-File", TOOL, *args],
                                cwd=self.folder, capture_output=True)
        if fail:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

    def test_rectangular_atlas_and_corner(self):
        original = self.source.read_bytes()
        args = ["-Atlas", self.source, "-Radius", "1"]
        scan = self.invoke(*args)
        self.assertEqual(scan["differingTransparentPixels"], 2)
        self.assertIsNone(scan["output"])
        self.assertFalse(self.dest.exists())
        report = self.invoke(*args, "-OutputPng", self.dest)
        self.assertEqual(report["mode"], "verified-export")
        self.assertEqual(self.source.read_bytes(), original)
        rgba = self.ps("""
            Add-Type -AssemblyName System.Drawing
            $b=[Drawing.Bitmap]::new('result.png')
            foreach ($c in @($b.GetPixel(4,0),$b.GetPixel(3,0),$b.GetPixel(4,1),$b.GetPixel(0,1))) {
                "$($c.A),$($c.R),$($c.G),$($c.B)"
            }
            $b.Dispose()
        """)
        self.assertEqual(rgba.splitlines(), ["83,130,42,215", "0,130,42,215",
                                             "0,130,42,215", "0,0,0,0"])
        again = self.invoke("-Atlas", self.dest, "-Radius", "1")
        self.assertEqual(again["differingTransparentPixels"], 0)

    def test_no_overwrite_or_invalid_export(self):
        original = self.source.read_bytes()
        self.invoke("-Atlas", self.source, "-OutputPng", self.source, fail=True)
        self.assertEqual(self.source.read_bytes(), original)
        self.invoke("-Atlas", self.source, "-Radius", "0", "-OutputPng", self.dest, fail=True)
        self.invoke("-Atlas", TOOL, "-OutputPng", self.dest, fail=True)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
