"""Check a single exported Live2D folder. Package only referenced runtime assets."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


# Gesture IDs as VTube Studio 1.35.10 stores them in HandGestureSettings.
ONE_HAND = {"HandGesture_" + name for name in (
    "OK", "Peace", "ThumbsUp", "Rock", "Palm", "Pinky", "Pointing", "Three", "Four",
    "MiddleFinger", "Tracked", "Untracked")}
TWO_HANDS = {"HandGesture_Triangle", "HandGesture_IsForMe"}


def collect(folder):
    root = Path(folder).resolve(strict=True)
    models = list(root.glob("*.model3.json"))
    if len(models) != 1:
        raise ValueError("Expected one model3.json in the model folder")
    files = {}

    def asset(name, suffix):
        if not isinstance(name, str) or not name.endswith(suffix):
            raise ValueError(f"Unexpected file reference {name!r}")
        parts = name.replace("\\", "/").split("/")
        if any(p in ("", ".", "..") or ":" in p for p in parts):
            raise ValueError(f"Unsafe reference {name!r}")
        path = root.joinpath(*parts)
        if not path.resolve().is_relative_to(root) or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or external file {name!r}")
        files["/".join(parts)] = path
        if name.endswith(".json"):
            return json.loads(path.read_text(encoding="utf-8-sig"))
        with path.open("rb") as stream:
            header = stream.read(8)
        if name.endswith(".moc3") and not header.startswith(b"MOC3"):
            raise ValueError("Invalid MOC3 signature")
        if name.endswith(".png") and header != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Invalid PNG signature {name}")
        return None

    model = models[0].name
    refs = asset(model, ".model3.json")["FileReferences"]
    asset(refs["Moc"], ".moc3")
    if not refs["Textures"]:
        raise ValueError("No textures")
    for name in refs["Textures"]:
        asset(name, ".png")
    for key, suffix in (("Physics", ".physics3.json"), ("Pose", ".pose3.json"),
                        ("DisplayInfo", ".cdi3.json"), ("UserData", ".userdata3.json")):
        if refs.get(key):
            asset(refs[key], suffix)
    for exp in refs.get("Expressions", []):
        asset(exp["File"], ".exp3.json")
    for motions in refs.get("Motions", {}).values():
        for motion in motions:
            asset(motion["File"], ".motion3.json")
            if motion.get("Sound"):
                asset(motion["Sound"], (".wav", ".mp3", ".ogg"))
    configs = list(root.glob("*.vtube.json"))
    if len(configs) > 1:
        raise ValueError("Ambiguous VTube Studio config")
    if configs:
        config = asset(configs[0].name, ".vtube.json")
        vr = config["FileReferences"]
        if vr["Model"] != model:
            raise ValueError("VTube Studio points to another model")
        if vr.get("Icon"):
            asset(vr["Icon"], (".png", ".jpg", ".jpeg"))
        for key in ("IdleAnimation", "IdleAnimationWhenTrackingLost"):
            if vr.get(key):
                asset(vr[key], ".motion3.json")
        for hotkey in config.get("Hotkeys", []):
            if hotkey.get("File"):
                asset(hotkey["File"], (".motion3.json", ".exp3.json"))
            button = (hotkey.get("Triggers") or {}).get("ScreenButton") or -1
            if button > 8:
                raise ValueError(f"Hotkey {hotkey.get('Name')}: screen button {button}. "
                                 "VTube Studio has buttons 1 to 8, use -1 for none")
            gesture = hotkey.get("HandGestureSettings") or {}
            left, right = gesture.get("GestureLeft") or "", gesture.get("GestureRight") or ""
            for value in filter(None, (left, right)):
                if value not in ONE_HAND | TWO_HANDS:
                    raise ValueError(f"Hotkey {hotkey.get('Name')}: unknown gesture {value}. "
                                     "VTube Studio clears it without a message")
            if left and right and left != right and {left, right} & TWO_HANDS:
                raise ValueError(f"Hotkey {hotkey.get('Name')}: a two-handed gesture cannot be "
                                 "combined with another one")
    return model.removesuffix(".model3.json"), files


def skill_version():
    text = (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8-sig")
    header = text.split("---", 2)[1]
    version = re.search(r'^  version: "(\d+\.\d+\.\d+)"$', header, re.M)
    if not version:
        raise ValueError("Missing metadata.version in SKILL.md")
    return version[1]


def pack(folder, output=None, *, model_version=None, built_with=None):
    name, files = collect(folder)
    if not name or re.search(r'[<>:"/\\|?*]', name) or name in (".", ".."):
        raise ValueError("Unsafe archive folder name")
    manifest = None
    if model_version is not None or built_with is not None:
        if not output or not re.fullmatch(r"v?\d+(?:\.\d+){0,2}", model_version or ""):
            raise ValueError("Versioned builds need --zip and --model-version (e.g. v2 or 2.1)")
        current = skill_version()
        made = current if built_with == "current" else built_with
        if made is not None and not re.fullmatch(r"v?\d+\.\d+\.\d+", made):
            raise ValueError("Use current or a Skill version such as 1.0.0")
        moc = next(path for key, path in files.items() if key.endswith(".moc3"))
        info = dict(model=name, model_version=model_version.removeprefix("v"),
                    skill="live2d-creator", built_with=(made or "unknown").removeprefix("v"),
                    packaged_with=current, moc3_sha256=hashlib.sha256(moc.read_bytes()).hexdigest())
        manifest = json.dumps(info, indent=2, ensure_ascii=False).encode("utf-8")
    if output:
        with ZipFile(output, "x", ZIP_DEFLATED) as archive:
            for key, path in sorted(files.items()):
                archive.write(path, f"{name}/{key}")
            if manifest:
                archive.writestr(f"{name}/live2d-creator.build.json", manifest)
        with ZipFile(output) as archive:
            if manifest and archive.read(f"{name}/live2d-creator.build.json") != manifest:
                raise ValueError("Build metadata verification failed")
            for key, path in files.items():
                if archive.read(f"{name}/{key}") != path.read_bytes():
                    raise ValueError(f"Verification failed for {key}")
    return sorted(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="live2d-creator " + skill_version())
    parser.add_argument("--model-version", help="Add a build record to the ZIP, e.g. v2 or 2.1")
    parser.add_argument("--built-with", help="Skill version that made the rig, or current if known")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--zip", type=Path, help="New ZIP path. Existing files are preserved.")
    args = parser.parse_args()
    try:
        entries = pack(args.folder, args.zip, model_version=args.model_version, built_with=args.built_with)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as error:
        parser.error(str(error))
    print(*entries, sep="\n")
    print(f"{len(entries)} runtime files. Static checks only.")
