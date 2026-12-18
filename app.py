from datetime import date


def parse_day(value):
    if not isinstance(value, str):
        raise ValueError("visit dates must use YYYY-MM-DD")
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("visit dates must use YYYY-MM-DD")
    return result


def inspect_box(box):
    raw = box["visits"]
    if not isinstance(raw, list) or len(raw) > 3660:
        raise ValueError("visits must be a list of at most 3660 records per box")
    visits = {}
    for visit in raw:
        day = parse_day(visit["date"])
        status = visit["status"]
        if status not in ("occupied", "empty", "unknown"):
            raise ValueError("visit status must be occupied, empty, or unknown")
        if day in visits:
            raise ValueError("a box can have only one visit per date")
        visits[day] = status

    previous = start = best_start = best_end = None
    current = longest = occupied = surveyed = 0
    for day, status in sorted(visits.items()):
        surveyed += status != "unknown"
        if status == "occupied":
            occupied += 1
            if current and (day - previous).days == 1:
                current += 1
            else:
                start, current = day, 1
            if current > longest:
                best_start, best_end, longest = start, day, current
        else:
            current = 0
        previous = day

    unvisited_days = (max(visits) - min(visits)).days + 1 - len(visits) if visits else 0
    return current, {"surveyed_dates": surveyed, "occupied_dates": occupied,
            "occupancy_percent": round(100 * occupied / surveyed, 2) if surveyed else None,
            "unknown_dates": len(visits) - surveyed, "unvisited_days": unvisited_days,
            "longest_streak": {"days": longest, "from": best_start.isoformat() if best_start else None,
                               "through": best_end.isoformat() if best_end else None}}


def analyze(payload):
    boxes = payload["boxes"]
    if not isinstance(boxes, list) or not 1 <= len(boxes) <= 500:
        raise ValueError("enter 1 through 500 boxes")
    results = {}
    latest = {}
    for box in boxes:
        name = box["box"]
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
            raise ValueError("box names must be nonempty labels of at most 80 characters")
        name = name.strip()
        if name in results:
            raise ValueError("box names must be unique")
        latest[name], results[name] = inspect_box(box)
    return {"latest_streaks": dict(sorted(latest.items())),
            "box_count": len(results),
            "results": [{"box": name, **result} for name, result in sorted(results.items())]}

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8-sig")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
