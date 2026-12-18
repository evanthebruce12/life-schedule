# Rules for Claude (read before editing schedule.json)

Evan's life schedule lives in `schedule.json`. His iPhone widget reads it from this repo.
Edit the file, forward-check it (see below), then commit. Never commit a day that does not add up.

## Three kinds of change (IMPORTANT)
Evan's locked week is the normal schedule. It shows on his widget every week. Nothing below deletes or replaces it by accident.

1. **Extra plan (the most common).** Anything new on top of the normal day: "be at Kenna's at 7:45", an errand, an evening plan,
   a random question about a day, even after his normal workday is over. The normal day STAYS.
   Write `extras["YYYY-MM-DD"] = [ { "note": "why", "day": { "start", "end", "blocks": [...] } } ]` (append to the list if there is one).
   Never delete the normal day. The widget shows an extra plan only when its time arrives and removes it by itself once it is over,
   so never ask Evan whether to delete a plan, and never delete one just because it is done (git keeps the history).
   Do not write plans for times that have already passed unless he says it already happened.
2. **Change to the normal day, one time.** "Tomorrow I wake at 7am", "next Monday wake at 8 instead of 7:45", "I'm running behind".
   Write ONLY `overrides["YYYY-MM-DD"] = { "note": "why", "day": { ...full day... } }`. This replaces that one date; every other week stays locked.
3. **Locked schedule.** Changes `locked_week` and applies every week from now on. Takes TWO steps from Evan:
   a. He says he wants to change the locked schedule. Discuss it and show the proposed day in chat. Do NOT commit yet.
   b. He confirms: "lock it", "lock that in", "let's lock that", "finalize that as the locked schedule". Only then edit `locked_week` and set `locked_as_of` to today.

Never touch `locked_week` for 1 or 2, even if the change sounds big. Unsure which kind? Treat it as an extra plan (1) and say so.
If an extra plan overlaps blocks in his normal day (his Tuesday lift, say), still save it, and tell him exactly what overlaps so he can decide.
Questions with no plan to save ("what time would I need to leave for X?"): just answer, and save nothing unless he says to.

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

## Fri/Sat and random days
Friday and Saturday are open on purpose. They stay open in `locked_week`. Never ask Evan for a wake time or lift length to "fill them in",
and never add structure to them on your own. They show on the widget as "Open" until he gives you a plan for a specific date.
When he does (e.g. wake, lift, drive home, get ready, pick someone up, next stop), save only what he tells you, as an extra plan
for that date (or as the whole day if he gives you the whole day). Ask only for what you truly cannot work out, and look up drive times yourself.

## Commit message
`once 2026-12-18: running behind 15 min` or `lock: Mon wake now 7:30am`.

## Drive times: never ask Evan for one
Find every drive time yourself, best source first. Stop at the first that works:
1. **Google Maps through Composio** (best estimates, includes traffic): `GOOGLE_MAPS_GET_ROUTE` with `routing_preference: TRAFFIC_AWARE`,
   origin and destination as addresses. `duration` comes back in seconds like "540s"; round up to whole minutes.
   Traffic is current, not for a later hour, so for a later departure add 2 minutes on weekday rush hours.
2. If that fails (out of credit, error): the free lookup. Geocode at `https://nominatim.openstreetmap.org/search?q=<place>&format=json`,
   then `https://router.project-osrm.org/route/v1/driving/<lon>,<lat>;<lon>,<lat>?overview=false` (`duration` in seconds). No traffic, so add 2 minutes.
3. The last drive time you used for that same route.
Say which one you used in one line ("15 min, Google Maps"). If all fail, give your best estimate and label it an estimate.
Do not ask Evan for the number. If he gives a drive time himself, use his.
**Origin:** the previous stop in that day's plan; if there is none, home (use Evan's real address from memory, not the repo).

## Arrive-by requests (plan backward, tell Evan when to leave)
Example: "I have to get to Kenna's at 7:45, 20 minutes to get ready" (any day, even tonight).
1. Use the get-ready time he gives (20 min -> a 20-minute "Get ready" block). Add only blocks he asked for.
2. Look up the drive time as above.
3. Work backward from the arrive-by time and tell him both: **Leave by X** and **Start getting ready by Y**.
   `python3 validate.py plan 2026-12-19 7:45am "Get ready|getready|20" "Drive|drive|20" --write`
   No code? Do it by hand: start = arrive-by minus the sum of all step minutes; write the day out forward.
4. Save it as an extra plan (`extras`) for that date, on top of his normal day. Never touch `locked_week` and never replace his normal day for this.
5. **Time and day guessing.** If he gives a time with no am/pm or no day, use the next time that clock time comes around, and start your reply with the exact reading
   in one line ("Tonight, Thursday 7:45pm" or "Tomorrow, Friday 7:45am") so he can correct it. Do not save a plan for a reading that makes no sense for his day
   (e.g. "7:45" at 8pm that would mean a morning). If it is truly a coin flip, ask one short question before saving.
6. Say the full date back ("Saturday, Dec 19") so a wrong guess is caught. Today-vs-next and after-midnight "tomorrow" are easy to get wrong.
7. If the plan overlaps blocks from his locked day (e.g. his Tuesday lift), list the conflicts and ask which to drop. Never silently delete a block.

## Public repo: keep people and private places out
This repo is public. Never put a person's name, a home address, or coordinates in `label`, `note`, or anywhere in it.
Use generic labels: "Drive", "Pickup", "Errand", "Dinner". Public businesses (gym, church) are fine in `places`.

## Private places (friends, family homes)
Look up the drive time yourself (the address is in chat/memory, not the repo), then write only minutes on the drive block
with no `"to"`. The widget uses that fixed time. Only businesses in `places` get live route times.
Stops after Kenna's (a restaurant, a store) may be added to `places` if they are public businesses.
