import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
from rig_audit import compare, inspect, partition
from vts import collect


class AuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "test.moc3").write_bytes(b"MOC3test")
        (self.root / "tex.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        self.refs = dict(Moc="test.moc3", Textures=["tex.png"])
        self.model()

    def write(self, key, obj):
        path = self.root / key
        path.write_text(json.dumps(obj), encoding="utf-8")
        return path

    def model(self, **refs):
        self.refs.update(refs)
        self.write("test.model3.json", dict(FileReferences=self.refs))

    def test_unknown_is_not_zero(self):
        report = inspect(self.root)
        self.assertIsNone(report["layers"])
        for key in ("parameters", "physics_groups", "vts_rows"):
            self.assertIsNone(report["counts"][key])
        self.assertNotIn("added_parameter_ids", compare(report, report))

    def test_shared_inputs_and_distinct_targets(self):
        self.model(Physics="test.physics3.json", DisplayInfo="test.cdi3.json")
        self.write("test.cdi3.json", {"Parameters": [{"Id": "A"}, {"Id": "B"}]})
        output = dict(Destination=dict(Id="A"), VertexIndex=1)
        group = dict(Output=[output, output], Vertices=[{}, {}])
        self.write("test.physics3.json", dict(PhysicsSettings=[group]))
        mapping = [dict(Input="X", OutputLive2D=k) for k in ("A", "B")]
        self.write("test.vtube.json", dict(FileReferences=dict(Model="test.model3.json"),
                                           ParameterSettings=mapping))
        before = inspect(self.root)
        self.assertEqual(before["counts"]["output_rows"], 2)
        self.assertEqual(before["counts"]["distinct_outputs"], 1)
        self.assertEqual(before["counts"]["distinct_vts_inputs"], 1)
        self.assertEqual(before["physics_and_vts_targets"], ["A"])
        self.write("test.cdi3.json", {"Parameters": [{"Id": "C"}, {"Id": "A"}]})
        after = inspect(self.root)
        diff = compare(before, after)
        self.assertEqual(diff["added_parameter_ids"], ["C"])
        self.assertEqual(diff["removed_parameter_ids"], ["B"])
        self.assertTrue(after["review"])

    def test_screen_buttons(self):
        for button, good in ((-1, True), (1, True), (8, True), (9, False), (12, False)):
            hotkey = dict(Name="Wave", File="", Triggers=dict(Trigger1="N1", ScreenButton=button))
            self.write("test.vtube.json", dict(FileReferences=dict(Model="test.model3.json"),
                                               Hotkeys=[hotkey]))
            with self.subTest(button=button):
                if good:
                    collect(self.root)
                else:
                    with self.assertRaisesRegex(ValueError, "1 to 8"):
                        collect(self.root)

    def test_hand_gestures(self):
        cases = (("", "", True), ("HandGesture_OK", "", True), ("HandGesture_OK", "HandGesture_Peace", True),
                 ("HandGesture_Triangle", "HandGesture_Triangle", True), ("HandGesture_Triangle", "", True),
                 ("OK", "", False), ("", "HandGesture_Heart", False),
                 ("HandGesture_Triangle", "HandGesture_OK", False))
        for left, right, good in cases:
            hotkey = dict(Name="Heart", File="", HandGestureSettings=dict(GestureLeft=left, GestureRight=right))
            self.write("test.vtube.json", dict(FileReferences=dict(Model="test.model3.json"),
                                               Hotkeys=[hotkey]))
            with self.subTest(left=left, right=right):
                if good:
                    collect(self.root)
                else:
                    with self.assertRaisesRegex(ValueError, "gesture"):
                        collect(self.root)

    def test_layers(self):
        rows = [dict(id=k, category=k) for k in
                ("structure", "detail", "variant", "gesture", "excluded")]
        stats = partition(self.write("layers.json", rows))
        self.assertEqual((stats["base"], stats["effective"]), (2, 4))
        with self.assertRaises(ValueError):
            partition(self.write("layers.json", rows + rows[:1]))


if __name__ == "__main__":
    unittest.main()
