#!/usr/bin/env python3
"""Forward-check and helpers for schedule.json.

  python3 validate.py                 check everything (run before every commit)
  python3 validate.py show 2026-12-18 print the resolved day (override, else locked week)
  python3 validate.py sleep 10:30pm [wake 6:50am]
                                      asleep = start falling asleep + 15 min
  python3 validate.py week            weekly work total
  python3 validate.py plan 2026-12-19 8:30am "Get ready|getready|20" "Drive to Kenna's|drive|15" [--write]
                                      plan BACKWARD from an arrive-by time; steps in order,
                                      the last one ends at the arrive-by time. --write saves
                                      a one-time override (full day, forward-checked).
"""
import json, re, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).parent
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
TIME_RE = re.compile(r"^(1[0-2]|[1-9])(?::([0-5][0-9]))?(am|pm)$")


def parse(t):
    m = TIME_RE.match(t.strip().lower())
    if not m:
        raise ValueError(f'bad time "{t}" (use 9am, 2:15pm, 12:20pm)')
    h, mi, ap = int(m[1]) % 12, int(m[2] or 0), m[3]
    return (h + (12 if ap == "pm" else 0)) * 60 + mi


def fmt(mins):
    mins %= 1440
    h, mi = divmod(mins, 60)
    ap = "pm" if h >= 12 else "am"
    h12 = h % 12 or 12
    return f"{h12}{ap}" if mi == 0 else f"{h12}:{mi:02d}{ap}"


def resolve(day):
    """Return [(label, start, end, block)] for a day object."""
    t = parse(day["start"])
    out = []
    for b in day["blocks"]:
        out.append((b["label"], t, t + b["min"], b))
        t += b["min"]
    return out


def check_day(name, day, errors):
    if day.get("unstructured"):
        return
    try:
        start, end = parse(day["start"]), parse(day["end"])
    except (KeyError, ValueError) as e:
        errors.append(f"{name}: {e}")
        return
    total = 0
    for b in day.get("blocks", []):
        if not b.get("label") or not b.get("kind"):
            errors.append(f"{name}: block needs label and kind: {b}")
        if not isinstance(b.get("min"), int) or b["min"] < 0:
            errors.append(f"{name}: '{b.get('label')}' min must be a whole number >= 0")
            return
        total += b["min"]
    if start + total != end:
        errors.append(
            f"{name}: durations add to {total} min, so it ends {fmt(start + total)}, "
            f"but expected end is {fmt(end)} (off by {end - start - total} min)"
        )


def load():
    return json.loads((ROOT / "schedule.json").read_text())


def validate(data):
    errors = []
    for d in DAYS:
        if d not in data["locked_week"]:
            errors.append(f"locked_week missing {d}")
        else:
            check_day(f"locked_week.{d}", data["locked_week"][d], errors)
    for date, ov in data.get("overrides", {}).items():
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            errors.append(f"override key {date} is not YYYY-MM-DD")
            continue
        if "day" not in ov:
            errors.append(f"override {date} needs a full 'day'")
        else:
            check_day(f"overrides.{date}", ov["day"], errors)
    for date, lst in data.get("extras", {}).items():
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            errors.append(f"extras key {date} is not YYYY-MM-DD")
            continue
        for i, ex in enumerate(lst):
            if "day" not in ex:
                errors.append(f"extras {date}[{i}] needs a 'day'")
            else:
                check_day(f"extras.{date}[{i}]", ex["day"], errors)
    for b in [b for d in data["locked_week"].values() for b in d.get("blocks", [])]:
        if b["kind"] == "drive" and b.get("to") not in data["places"]:
            errors.append(f"drive '{b['label']}' has unknown place '{b.get('to')}'")
    return errors


def work_minutes(day):
    return sum(b["min"] for b in day.get("blocks", []) if b["kind"] == "work")


def day_for(data, date):
    ov = data.get("overrides", {}).get(date.isoformat())
    if ov:
        return ov["day"], "one-time override"
    return data["locked_week"][DAYS[date.weekday()]], "locked week"


def main(argv):
    data = load()
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "check":
        errors = validate(data)
        for p, v in data["places"].items():
            if v["lat"] is None:
                print(f"note: place '{p}' has no lat/lon yet (widget falls back to written drive time)")
        if errors:
            print("FAIL"); [print(" -", e) for e in errors]; return 1
        print("OK: all days forward-check"); return 0
    if cmd == "show":
        date = datetime.date.fromisoformat(argv[2])
        day, src = day_for(data, date)
        print(f"{date} ({src})")
        if day.get("unstructured"):
            print("unstructured: needs", ", ".join(day["needs"]))
        else:
          for label, s, e, _ in resolve(day):
            print(f"  {fmt(s)}-{fmt(e)}  {label}" if e > s else f"  {fmt(s)}  {label}")
        for ex in data.get("extras", {}).get(date.isoformat(), []):
            print(f"  + extra: {ex.get('note', '')}")
            for label, s, e, _ in resolve(ex["day"]):
                print(f"    {fmt(s)}-{fmt(e)}  {label}" if e > s else f"    {fmt(s)}  {label}")
        return 0
    if cmd == "sleep":
        fall = parse(argv[2]); asleep = fall + data["prefs"]["fall_asleep_min"]
        print(f"asleep at {fmt(asleep)}")
        if len(argv) > 3:
            wake = parse(argv[-1]); span = (wake - asleep) % 1440
            print(f"sleep until {fmt(wake)} = {span // 60}h {span % 60}m")
        return 0
    if cmd == "week":
        tot = sum(work_minutes(d) for d in data["locked_week"].values())
        print(f"locked week work total: {tot // 60}h {tot % 60}m"); return 0
    if cmd == "plan":
        date = argv[2]; datetime.date.fromisoformat(date)
        arrive = parse(argv[3])
        steps = [a for a in argv[4:] if not a.startswith("--")]
        blocks = []
        for st in steps:
            label, kind, mins = (st.split("|") + ["", ""])[:3]
            blocks.append({"label": label, "min": int(mins), "kind": kind})
        start = arrive - sum(b["min"] for b in blocks)
        day = {"start": fmt(start), "end": fmt(arrive), "blocks": blocks}
        for label, s, e, _ in resolve(day):
            print(f"  {fmt(s)}-{fmt(e)}  {label}")
        print(f"start by {fmt(start)} to arrive at {fmt(arrive)}")
        if "--write" in argv:
            data.setdefault("extras", {}).setdefault(date, []).append({"note": "arrive-by plan", "day": day})
            errs = validate(data)
            if errs:
                print("FAIL"); [print(" -", e) for e in errs]; return 1
            (ROOT / "schedule.json").write_text(json.dumps(data, indent=2) + "\n")
            print(f"wrote extra plan for {date} (added on top of the normal day)")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
