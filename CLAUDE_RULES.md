# Rules for Claude (read before editing schedule.json)

Evan's life schedule lives in `schedule.json`. His iPhone widget reads it from this repo.
Edit the file, forward-check it (see below), then commit. Never commit a day that does not add up.

## One-time vs locked
- **Default = one-time.** "I'm running behind", "tomorrow I'm doing X", "this Friday..." write ONLY
  `overrides["YYYY-MM-DD"] = { "note": "why", "day": { ...full day... } }`. Never touch `locked_week`.
- **Locked only on these words:** "lock it", "permanent", "we're changing it". Then edit `locked_week`
  and update `locked_as_of` to today.
- Unsure which? Ask once: "One-time or lock it?"
- Delete overrides older than yesterday when you're editing anyway.

## Day shape
`{ "start": "6:50am", "end": "2:55pm", "blocks": [ {label, min, kind, to?} ... ] }`
Blocks run back to back from `start`. Each has a duration in minutes (`min`); a Wake block is 0.
Kinds: wake, bible, meal, getready, drive, workout, work, errand, pickup, buffer.
Drive blocks add `"to": "<place key>"`; add new places to `places` with lat/lon (look them up).
The widget shows live route time next to a drive block (and flags it if it runs over) but keeps the schedule's `min` as written, so write a realistic `min`.

## Forward-check (required)
If you can run code, use `python3 validate.py`. If you cannot, do the same check by hand before committing:
add every block's `min` for the day, add that total to `start`, and confirm it equals `end`
(example: 6:50am + 445 min = 2:15pm). Show Evan the sum in your reply. Never skip it.
Durations must add up to the expected end: `start + sum(min) == end`.
Compute it and set `end` to the intended time. Fix mismatches by
changing a duration or the end, and tell Evan which you changed. Never fudge a block to make it fit silently.

## Time format
Write times like `9am`, `2:15pm`, `12:20pm`. No 24-hour, no `:00`.

## Sleep math
Evan gives when he starts falling asleep. He is asleep 15 minutes later; count sleep from then.
`python3 validate.py sleep 10:30pm wake 6:50am` -> asleep 10:45pm, 8h 5m.

## Standard blocks
- "Bible & Breakfast" = 60 min. Just breakfast = 30 min (Sunday's breakfast is 15 min as locked).

## Random days (Fri/Sat or any one-off)
Build the whole day as an override from what he tells you, e.g. wake, lift (ask length), drive home,
get ready, drive to pick up Kenna, then the next stop. Ask for missing wake time and lift length.
Fri/Sat are the second half of the upper/lower lift split.

## Commit message
`once 2026-12-18: running behind 15 min` or `lock: Mon wake now 7:30am`.

## Arrive-by requests (plan backward)
"I need to be at Kenna's by 8:30, 20 min to get ready" -> work backward from the arrive time:
`python3 validate.py plan 2026-12-19 8:30am "Get ready|getready|20" "Drive to Kenna's|drive|15" --write`
Steps are in order; the last one ends at the arrive-by time.
No code? Do it by hand: start = arrive-by minus the sum of all step minutes; write the day out forward from there. Say the start-by time back to Evan.

## Private places (Kenna, friends, family homes)
This repo is PUBLIC. Never write a private home address or coordinates here. Look up the drive time
yourself (Kenna's address is in chat/memory, not the repo), then write only minutes on the drive block
with no `"to"`. The widget uses that fixed time. Only businesses in `places` get live route times.
Stops after Kenna's (a restaurant, a store) may be added to `places` if they are public businesses.
