"""Compare declared rig controls, physics and VTS mappings. Static metadata only."""
import argparse
from collections import Counter
import json
from pathlib import Path

from vts import collect


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def partition(path):
    """A manifest uses stable PSD source IDs. Never infer PSD layers from drawables."""
    data = load(path)
    if not isinstance(data, list):
        raise ValueError("Expected an array of {id, category} layer records")
    ids, counts = set(), Counter()
    for row in data:
        ident = row["id"]
        category = row["category"]
        if not isinstance(ident, str) or not ident.strip() or ident in ids:
            raise ValueError(f"Empty or repeated layer ID {ident!r}")
        if category not in {"structure", "detail", "gesture", "variant", "excluded"}:
            raise ValueError(f"Unknown layer category {category!r}")
        ids.add(ident)
        counts[category] += 1
    return dict(categories=dict(counts), base=counts["structure"] + counts["detail"],
                effective=len(ids) - counts["excluded"])


def inspect(folder, layers=None):
    model, files = collect(folder)
    refs = load(files[model + ".model3.json"])["FileReferences"]

    def read(key):
        return load(files[refs[key].replace(chr(92), "/")]) if refs.get(key) else {}

    display = read("DisplayInfo")
    physics = read("Physics")
    vts = next((load(p) for k, p in files.items() if k.endswith(".vtube.json")), None)
    groups = physics.get("PhysicsSettings", [])
    mapping = (vts or {}).get("ParameterSettings", [])
    declared = [p["Id"] for p in display.get("Parameters", [])]
    parameters = set(declared)
    warnings = []
    used = set()
    outputs = []
    for group in groups:
        used.update(item["Source"]["Id"] for item in group.get("Input", []))
        for item in group.get("Output", []):
            outputs.append(item["Destination"]["Id"])
            index = item.get("VertexIndex")
            if not isinstance(index, int) or not 0 < index < len(group.get("Vertices", [])):
                warnings.append(f"Check pendulum index in {group.get('Id')}")
    meta = physics.get("Meta", {})
    totals = dict(PhysicsSettingCount=len(groups), TotalOutputCount=len(outputs),
                  TotalInputCount=sum(len(g.get("Input", [])) for g in groups),
                  VertexCount=sum(len(g.get("Vertices", [])) for g in groups))
    for name, count in totals.items():
        if name in meta and meta[name] != count:
            warnings.append(f"Physics metadata mismatch for {name}")
    for key, path in files.items():
        if key.endswith(".motion3.json"):
            used.update(c["Id"] for c in load(path)["Curves"] if c["Target"] == "Parameter")
        elif key.endswith(".exp3.json"):
            used.update(e["Id"] for e in load(path)["Parameters"])
    mapped = {x["OutputLive2D"] for x in mapping if x.get("OutputLive2D")}
    inputs = {x["Input"] for x in mapping if x.get("Input")}
    used.update(mapped)
    used.update(outputs)
    if not parameters:
        warnings.append("No parameter list in display metadata. Check IDs in Core.")
    else:
        if len(declared) != len(parameters):
            warnings.append("Repeated parameter IDs in display metadata")
        for pid in sorted(used - parameters):
            warnings.append(f"Referenced ID absent from display metadata: {pid}")
    counts = dict(parameters=len(parameters) if parameters else None,
                  physics_groups=len(groups) if physics else None,
                  output_rows=len(outputs) if physics else None,
                  distinct_outputs=len(set(outputs)) if physics else None,
                  vts_rows=len(mapping) if vts else None,
                  distinct_vts_inputs=len(inputs) if vts else None,
                  mapped_targets=len(mapped) if vts else None,
                  moc_bytes=files[refs["Moc"].replace(chr(92), "/")].stat().st_size)
    return dict(counts=counts, layers=partition(layers) if layers else None,
                parameter_ids=sorted(parameters), input_names=sorted(inputs),
                physics_and_vts_targets=sorted(mapped.intersection(outputs)),
                review=warnings)


def compare(before, after):
    delta = {k: v-before["counts"][k] for k, v in after["counts"].items()
             if v is not None and before["counts"][k] is not None}
    result = dict(delta=delta)
    for key, metric in [("parameter_ids", "parameters"), ("input_names", "vts_rows")]:
        if None not in (after["counts"][metric], before["counts"][metric]):
            result["added_"+key] = sorted(set(after[key])-set(before[key]))
            result["removed_"+key] = sorted(set(before[key])-set(after[key]))
    if before["layers"] and after["layers"]:
        result["base_delta"] = after["layers"]["base"] - before["layers"]["base"]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--layers", type=Path)
    parser.add_argument("--before-layers", type=Path)
    args = parser.parse_args()
    if args.before_layers and not args.before:
        parser.error("--before-layers requires --before")
    try:
        report = {"evidence": "static metadata and optional author layer manifest",
                  "after": inspect(args.folder, args.layers)}
        if args.before:
            report["before"] = inspect(args.before, args.before_layers)
            report["change"] = compare(report["before"], report["after"])
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as error:
        parser.error(str(error))
