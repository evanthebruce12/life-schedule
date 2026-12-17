# Rules for Claude (read before editing schedule.json)

Evan's life schedule lives in `schedule.json`. His iPhone widget reads it from this repo.
Edit the file, forward-check it (see below), then commit. Never commit a day that does not add up.

## One-time vs locked (IMPORTANT)
**Never change `locked_week` by default. Every change is one-time unless Evan clearly says otherwise.**
- "I need to wake at 7am tomorrow", "next Monday wake at 8 instead of 7:45", "I'm running behind",
  "this Friday I'm lifting" -> ONLY write `overrides["YYYY-MM-DD"] = { "note": "why", "day": { ...full day... } }`.
  This is true even if it sounds like a big change or a repeat. Do not touch `locked_week`.
- Changing the locked schedule takes TWO steps from Evan:
  1. He says he wants to change the locked schedule ("I want to change the locked schedule...").
     Discuss it and show the proposed new locked day in chat. Do NOT commit yet.
  2. He confirms with words like "lock it", "lock that in", "let's lock that", or
     "finalize that as the locked schedule". Only then edit `locked_week` and set `locked_as_of` to today.
- Unsure whether he means one-time or locked? Treat it as one-time. If it matters, ask once.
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

## Drive times: never ask Evan for one
Find every drive time yourself. Try in this order, and stop at the first that works:
1. A Google Maps tool if you have one (for example Composio: `GOOGLE_MAPS_GET_ROUTE` with `routing_preference: TRAFFIC_AWARE`,
   origin and destination as addresses; `duration` comes back in seconds like "540s"). Any other maps connector works too.
   Traffic is current, not for a later hour, so for tomorrow add a couple of minutes of cushion.
2. Fetch it from the web: geocode both places (nominatim.openstreetmap.org/search?q=...&format=json),
   then `https://router.project-osrm.org/route/v1/driving/<lon>,<lat>;<lon>,<lat>?overview=false`
   (`duration` is in seconds). Round up to whole minutes.
3. The last drive time you used for that same route.
Say which one you used in one line ("15 min, Maps"). A number within a few minutes of the widget's own is fine.
If all three fail, give your best estimate and label it an estimate. Do not ask Evan for the number.
If he gives a drive time himself, use his.
**Origin:** the previous stop in that day's plan; if there is none, home (use Evan's real address from memory, not the repo).

## Arrive-by requests (plan backward, tell Evan when to leave)
Example: "I have to get to Kenna's at 7:45, 20 minutes to get ready" (any day, even tonight).
1. Use the get-ready time he gives (20 min -> a 20-minute "Get ready" block). Add only blocks he asked for.
2. Look up the drive time as above.
3. Work backward from the arrive-by time and tell him both: **Leave by X** and **Start getting ready by Y**.
   `python3 validate.py plan 2026-12-19 7:45am "Get ready|getready|20" "Drive|drive|20" --write`
   No code? Do it by hand: start = arrive-by minus the sum of all step minutes; write the day out forward.
4. Save it as a one-time override for that date. Never touch `locked_week` for this.
5. Say the full date back ("Saturday, Dec 19") so a wrong guess is caught. Today-vs-next and after-midnight "tomorrow" are easy to get wrong.
6. If the plan overlaps blocks from his locked day (e.g. his Tuesday lift), list the conflicts and ask which to drop. Never silently delete a block.

## Public repo: keep people and private places out
This repo is public. Never put a person's name, a home address, or coordinates in `label`, `note`, or anywhere in it.
Use generic labels: "Drive", "Pickup", "Errand", "Dinner". Public businesses (gym, church) are fine in `places`.

## Private places (friends, family homes)
Look up the drive time yourself (the address is in chat/memory, not the repo), then write only minutes on the drive block
with no `"to"`. The widget uses that fixed time. Only businesses in `places` get live route times.
Stops after Kenna's (a restaurant, a store) may be added to `places` if they are public businesses.
