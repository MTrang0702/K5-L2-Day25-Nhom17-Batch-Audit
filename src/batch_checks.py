"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0

# Thresholds fixed in ket-qua/audit_plan.md (T2), before the script was run on the lots.
MIN_N = 15             # boxes of one class needed before a lot rule may flag that class
MIN_N_YAW = 10         # boxes with a Car within YAW_RADIUS needed for the yaw rule
RULE_CLASSES = ("Car", "Cyclist")
Z_ABS = 0.20           # |median(base - ground)| in metres
Z_PEER = 0.15          # and that far from the other lots' median
SIZE_PEER = 0.10       # one edge median more than 10 % from the other lots
XY_ABS = 0.25          # |median(points centroid - box centre)| in metres
XY_PEER = 0.15
XY_MIN_POINTS = 10
XY_MARGIN = 0.6         # grow the footprint by this much per side when collecting object points
YAW_RADIUS = 8.0
YAW_REVERSED = math.radians(135)
YAW_RATE = 0.30        # share of reversed boxes
YAW_PEER_FACTOR = 2.0  # and at least 2x the other lots' median


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}
        self._cache = {}
        self.stats = {}   # this lot's lot_stats(), filled by run()
        self.peers = {}   # {other lot name: its lot_stats()}, filled by run()

    def cached(self, kind, box, compute):
        key = (kind, box["frame"], box["box_id"])
        if key not in self._cache:
            self._cache[key] = compute(box)
        return self._cache[key]

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        return self.cached("points_in", box, self._points_in)

    def _points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        return self.cached("ground_z", box, self._ground_z)

    def _ground_z(self, box):
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def yaw_gap(a, b):
    """Smallest angle between two headings, 0 … pi."""
    return abs((a - b + math.pi) % math.tau - math.pi)


def nearest_car(box, ctx):
    cars = [o for o in ctx.neighbors(box, YAW_RADIUS) if o["label"] == "Car"]
    return min(cars, key=lambda o: math.hypot(o["x"] - box["x"], o["y"] - box["y"])) if cars else None


def points_near(box, ctx, ground):
    """Object points around a box: footprint grown by XY_MARGIN on each side, ground points dropped.
    points_in() alone would see only the overlap of a shifted box with its object, i.e. about half the shift."""
    pts, u, v = ctx.footprint(box)
    floor = (ground if ground is not None else base(box)) + 0.2
    keep = ((u <= box["l"] / 2 + XY_MARGIN) & (v <= box["w"] / 2 + XY_MARGIN)
            & (pts[:, 2] > floor) & (pts[:, 2] <= box["z"] + box["h"] / 2 + 0.3))
    return pts[keep]


def median_or_none(values):
    return statistics.median(values) if values else None


def lot_stats(lot, ctx):
    """Per class numbers that the lot rules compare across lots. Computed once per lot by run()."""
    stats = {}
    for cls in SIZES:
        group = [b for b in lot if b["label"] == cls]
        if not group:
            continue
        ground = [(b, ctx.ground_z(b)) for b in group]
        offsets = [base(b) - g for b, g in ground if g is not None]
        shifts = []
        for (b, g) in ground:
            pts = points_near(b, ctx, g)
            if len(pts) >= XY_MIN_POINTS:
                shifts.append((float(pts[:, 0].mean()) - b["x"], float(pts[:, 1].mean()) - b["y"]))
        gaps = []
        for b in group:
            car = nearest_car(b, ctx)
            if car is not None:
                gaps.append(yaw_gap(b["yaw"], car["yaw"]))
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        stats[cls] = {
            "n": len(group),
            "base": statistics.median(base(b) for b in group),
            "n_ground": len(offsets),
            "ground_offset": median_or_none(offsets),
            **{k: statistics.median(b[k] for b in group) for k in "lwh"},
            "inside": inside / len(group),
            "n_xy": len(shifts),
            "shift_x": median_or_none([s[0] for s in shifts]),
            "shift_y": median_or_none([s[1] for s in shifts]),
            "n_yaw": len(gaps),
            "reversed": sum(g > YAW_REVERSED for g in gaps) / len(gaps) if gaps else None,
        }
    return stats


def peer_median(ctx, cls, key, min_n_key="n", min_n=5):
    """Median of one statistic over the other lots that have enough boxes of this class."""
    values = [s[cls][key] for s in ctx.peers.values()
              if cls in s and s[cls].get(key) is not None and s[cls][min_n_key] >= min_n]
    return statistics.median(values) if values else None


def r(value, digits=3):
    return None if value is None else round(value, digits)


def batch_rule_base(lot, ctx):
    """Median box base per class against REF_BASE (README) and against the other lots."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        s = ctx.stats.get(cls)
        if not s or s["n"] < 5:
            continue
        peer = peer_median(ctx, cls, "base")
        key = cls.lower()
        evidence[f"median_base_{key}"] = r(s["base"])
        evidence[f"n_{key}"] = s["n"]
        if (s["n"] >= MIN_N and abs(s["base"] - ref) > 0.25
                and peer is not None and abs(s["base"] - peer) > Z_PEER):
            flag = True
            evidence[f"ref_{key}"] = ref
            evidence[f"peer_median_base_{key}"] = r(peer)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_ground(lot, ctx):
    """L-Z: median (box base - local ground) per class, against 0 and against the other lots."""
    evidence, flag = {}, False
    for cls in RULE_CLASSES:
        s = ctx.stats.get(cls)
        if not s or s["ground_offset"] is None:
            continue
        peer = peer_median(ctx, cls, "ground_offset", "n_ground")
        key = cls.lower()
        evidence[f"median_base_minus_ground_{key}"] = r(s["ground_offset"])
        evidence[f"n_ground_{key}"] = s["n_ground"]
        evidence[f"peer_median_{key}"] = r(peer)
        if (s["n_ground"] >= MIN_N and abs(s["ground_offset"]) > Z_ABS
                and peer is not None and abs(s["ground_offset"] - peer) > Z_PEER):
            flag = True
            evidence[f"suggest_dz_{key}"] = r(peer - s["ground_offset"], 2)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: median length / width / height per class against the other lots and Table 4.3."""
    evidence, flag = {}, False
    for cls in RULE_CLASSES:
        s = ctx.stats.get(cls)
        if not s:
            continue
        key = cls.lower()
        peer_inside = peer_median(ctx, cls, "inside")
        evidence[f"n_{key}"] = s["n"]
        evidence[f"inside_table_{key}"] = r(s["inside"], 2)
        evidence[f"peer_inside_table_{key}"] = r(peer_inside, 2)
        for edge in "lwh":
            peer = peer_median(ctx, cls, edge)
            evidence[f"median_{edge}_{key}"] = r(s[edge], 2)
            evidence[f"peer_median_{edge}_{key}"] = r(peer, 2)
            if peer is None:
                continue
            ratio = s[edge] / peer
            if s["n"] >= MIN_N and abs(ratio - 1) > SIZE_PEER:
                flag = True
                evidence[f"suggest_scale_{edge}_{key}"] = r(1 / ratio, 3)
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """L-XY: median offset between the LiDAR points inside a box and the box centre, against the other lots."""
    evidence, flag = {}, False
    for cls in RULE_CLASSES:
        s = ctx.stats.get(cls)
        if not s or s["shift_x"] is None:
            continue
        key = cls.lower()
        px = peer_median(ctx, cls, "shift_x", "n_xy")
        py = peer_median(ctx, cls, "shift_y", "n_xy")
        own = math.hypot(s["shift_x"], s["shift_y"])
        evidence[f"n_xy_{key}"] = s["n_xy"]
        evidence[f"median_shift_x_{key}"] = r(s["shift_x"])
        evidence[f"median_shift_y_{key}"] = r(s["shift_y"])
        evidence[f"peer_shift_x_{key}"] = r(px)
        evidence[f"peer_shift_y_{key}"] = r(py)
        if px is None or py is None:
            continue
        diff_x, diff_y = s["shift_x"] - px, s["shift_y"] - py
        if s["n_xy"] >= MIN_N and own > XY_ABS and math.hypot(diff_x, diff_y) > XY_PEER:
            flag = True
            evidence[f"suggest_dx_{key}"] = r(diff_x, 2)
            evidence[f"suggest_dy_{key}"] = r(diff_y, 2)
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW: share of boxes turned > 135° from the nearest Car within 8 m, against the other lots.
    Only a sign: confirm on camera images (at least 2 boxes) before fixing."""
    evidence, flag = {}, False
    for cls in RULE_CLASSES:
        s = ctx.stats.get(cls)
        if not s or s["reversed"] is None:
            continue
        key = cls.lower()
        peer = peer_median(ctx, cls, "reversed", "n_yaw", MIN_N_YAW)
        evidence[f"n_yaw_{key}"] = s["n_yaw"]
        evidence[f"reversed_rate_{key}"] = r(s["reversed"], 2)
        evidence[f"peer_reversed_rate_{key}"] = r(peer, 2)
        if (s["n_yaw"] >= MIN_N_YAW and s["reversed"] >= YAW_RATE
                and peer is not None and s["reversed"] >= YAW_PEER_FACTOR * peer):
            flag = True
            evidence[f"suggest_dyaw_{key}"] = round(math.pi, 4)
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_box_flags(lot, ctx):
    """Share of boxes per E code from the box rules. Evidence only, never flags a lot (plan, section 2)."""
    counts = {}
    for b in lot:
        for name, rule in BOX_RULES:
            for code in rule(b, ctx):
                counts[code] = counts.get(code, 0) + 1
    evidence = {f"rate_{code}": round(n / len(lot), 3) for code, n in sorted(counts.items())} if lot else {}
    evidence["n_boxes"] = len(lot)
    return {"flag": False, "type": "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


BOX_RULES = [(n, f) for n, f in list(globals().items()) if n.startswith("rule_") and callable(f)]


def run(lots):
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    # Pass 1: read every lot and its per-class statistics, so each lot rule can compare with the others.
    loaded = {}
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        ctx.stats = lot_stats(boxes, ctx)
        loaded[name] = (boxes, ctx)
    # Pass 2: box rules and lot rules.
    for name, (boxes, ctx) in loaded.items():
        ctx.peers = {other: c.stats for other, (_, c) in loaded.items() if other != name}
        for box in boxes:
            for rule_name, rule in BOX_RULES:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, quiet = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            else:
                quiet.update({f"{rule_name.removeprefix('batch_rule_')}.{k}": v
                              for k, v in result.get("evidence", {}).items()})
        # A lot with no flag still carries every measured number, so round 1 can read why it passed.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": quiet}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
