import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
from vts import pack, skill_version


root = Path(__file__).resolve().parents[1]


class VersionTest(unittest.TestCase):
    def test_readmes_match_the_skill(self):
        skill = root / "skills/live2d-creator"
        tools = [p.name for p in (skill / "scripts").iterdir() if p.suffix in (".py", ".ps1", ".java")]
        readmes = list(root.glob("README*.md"))
        self.assertEqual(len(readmes), 4)
        for path in readmes:
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"/releases/tag/v{skill_version()})", text.splitlines()[0], path.name)
            for name in tools:
                self.assertIn(f"(skills/live2d-creator/scripts/{name})", text, path.name)
        entry = (skill / "SKILL.md").read_text(encoding="utf-8")
        for guide in (skill / "references").glob("*.md"):
            self.assertIn(f"(references/{guide.name}", entry)

    def test_creation_and_repack(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            moc = b"MOC3demo"
            (folder / "a.moc3").write_bytes(moc)
            (folder / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (folder / "a.model3.json").write_text(json.dumps({
                "FileReferences": {"Moc": "a.moc3", "Textures": ["a.png"]}}))
            plain = folder / "plain.zip"
            entries = pack(folder, plain)
            with ZipFile(plain) as z:
                self.assertEqual(sorted(z.namelist()), ["a/" + k for k in entries])
            for made, expected in [("current", skill_version()), ("v0.6.2", "0.6.2"), (None, "unknown")]:
                archive = folder / (expected + ".zip")
                pack(folder, archive, model_version="v2.1", built_with=made)
                with ZipFile(archive) as z:
                    info = json.loads(z.read("a/live2d-creator.build.json"))
                    self.assertEqual(info["model_version"], "2.1")
                    self.assertEqual(info["packaged_with"], skill_version())
                    self.assertEqual(info["built_with"], expected)
                    self.assertEqual(info["moc3_sha256"], hashlib.sha256(moc).hexdigest())
            major = folder / "major.zip"
            pack(folder, major, model_version="v2", built_with="1.0.0")
            with ZipFile(major) as z:
                info = json.loads(z.read("a/live2d-creator.build.json"))
                self.assertEqual(info["model_version"], "2")
                self.assertEqual(info["built_with"], "1.0.0")
                self.assertEqual(info["packaged_with"], skill_version())
            with self.assertRaises(ValueError):
                pack(folder, folder / "bad.zip", model_version="v2.", built_with="current")
            with self.assertRaises(ValueError):
                pack(folder, folder / "bad.zip", model_version="2.1", built_with="main")
            self.assertFalse((folder / "bad.zip").exists())


if __name__ == "__main__":
    unittest.main()
