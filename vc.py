import json
import sys

MISSING = object()


def flatten(timeline):
    entities = {}
    for track in timeline["tracks"]:
        for clip in track["clips"]:
            props = {k: v for k, v in clip.items() if k != "id"}
            props["track"] = track["id"]
            entities[clip["id"]] = props
    return entities


def rebuild(entities, track_ids):
    tracks = {t: [] for t in track_ids}
    for cid, props in entities.items():
        clip = {"id": cid, **{k: v for k, v in props.items() if k != "track"}}
        tracks.setdefault(props["track"], []).append(clip)
    return {
        "tracks": [
            {"id": t, "clips": sorted(c, key=lambda x: x["start"])}
            for t, c in tracks.items()
        ]
    }


def describe(cid, prop, old, new):
    if prop == "track":
        return f"{cid}: moved from track {old} to {new}"
    if prop == "start":
        return f"{cid}: moved on timeline {old}s -> {new}s"
    if prop == "src_out":
        d = round(abs(old - new), 2)
        return f"{cid}: {'trimmed' if new < old else 'extended'} end by {d}s"
    if prop == "src_in":
        d = round(abs(old - new), 2)
        return f"{cid}: {'trimmed' if new > old else 'extended'} start by {d}s"
    return f"{cid}: {prop} changed {old} -> {new}"


def diff(a, b):
    ea, eb = flatten(a), flatten(b)
    out = []
    for cid in eb.keys() - ea.keys():
        out.append(f"{cid}: added on track {eb[cid]['track']} at {eb[cid]['start']}s")
    for cid in ea.keys() - eb.keys():
        out.append(f"{cid}: removed")
    for cid in ea.keys() & eb.keys():
        for prop in sorted(ea[cid].keys() | eb[cid].keys()):
            old, new = ea[cid].get(prop, MISSING), eb[cid].get(prop, MISSING)
            if old != new:
                out.append(describe(cid, prop, old, new))
    return sorted(out)


def merge(base, ours, theirs, take=None):
    eb, eo, et = flatten(base), flatten(ours), flatten(theirs)
    merged, conflicts = {}, []

    for cid in eb.keys() | eo.keys() | et.keys():
        b, o, t = eb.get(cid), eo.get(cid), et.get(cid)

        if o is None and t is None:
            continue
        if b is not None and (o is None or t is None):
            survivor = o if o is not None else t
            if survivor == b:
                continue
            side = "ours" if o is None else "theirs"
            conflicts.append((cid, "<clip>", "modified", f"deleted by {side}", None))
            if take and ((take == "ours") == (o is not None)):
                merged[cid] = survivor
            continue

        b = b or {}
        o = o if o is not None else t
        t = t if t is not None else o
        result = {}
        for prop in b.keys() | o.keys() | t.keys():
            bv, ov, tv = (x.get(prop, MISSING) for x in (b, o, t))
            if ov == tv or tv == bv:
                val = ov
            elif ov == bv:
                val = tv
            else:
                conflicts.append((cid, prop, bv, ov, tv))
                val = (ov if take == "ours" else tv) if take else ov
            if val is not MISSING:
                result[prop] = val
        merged[cid] = result

    track_ids = [t["id"] for t in ours["tracks"]]
    return rebuild(merged, track_ids), conflicts


def load(path):
    with open(path) as f:
        return json.load(f)


def main():
    if len(sys.argv) < 4:
        print("usage: vc.py diff A.json B.json")
        print("       vc.py merge BASE.json OURS.json THEIRS.json [--take ours|theirs]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "diff":
        for line in diff(load(sys.argv[2]), load(sys.argv[3])):
            print(" ", line)
    elif cmd == "merge":
        base, ours, theirs = (load(p) for p in sys.argv[2:5])
        take = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == "--take" else None
        merged, conflicts = merge(base, ours, theirs, take)
        print("ours changes:")
        for line in diff(base, ours):
            print(" ", line)
        print("theirs changes:")
        for line in diff(base, theirs):
            print(" ", line)
        print(f"\nconflicts: {len(conflicts)}")
        for cid, prop, bv, ov, tv in conflicts:
            print(f"  {cid}.{prop}: base={bv} ours={ov} theirs={tv}")
        with open("merged.json", "w") as f:
            json.dump(merged, f, indent=2)
        print("\nwrote merged.json")


if __name__ == "__main__":
    main()
