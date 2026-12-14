"""Check a single exported Live2D folder. Package only referenced runtime assets."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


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
    return model.removesuffix(".model3.json"), files


def pack(folder, output=None):
    name, files = collect(folder)
    if not name or re.search(r'[<>:"/\\|?*]', name) or name in (".", ".."):
        raise ValueError("Unsafe archive folder name")
    if output:
        with ZipFile(output, "x", ZIP_DEFLATED) as archive:
            for key, path in sorted(files.items()):
                archive.write(path, f"{name}/{key}")
        with ZipFile(output) as archive:
            for key, path in files.items():
                if archive.read(f"{name}/{key}") != path.read_bytes():
                    raise ValueError(f"Verification failed for {key}")
    return sorted(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--zip", type=Path, help="New ZIP path. Existing files are preserved.")
    args = parser.parse_args()
    try:
        entries = pack(args.folder, args.zip)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as error:
        parser.error(str(error))
    print(*entries, sep="\n")
    print(f"{len(entries)} runtime files. Static checks only.")
