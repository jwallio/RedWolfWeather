---
name: verify
description: Check a Red Wolf Weather change end to end in a real browser before saying it is done, committing or releasing it.
---
# Verify Red Wolf Weather

1. Run the browser check from the repo root:
   ```bash
   pip install playwright   # first time; uses installed Chrome, else run: playwright install chromium
   python .claude/skills/verify/check.py            # with live weather data
   python .claude/skills/verify/check.py --offline  # every outside source down
   ```
   Both must end in `PASS`. They cover all tabs and deep links, phone and desktop, light and dark, script errors and sideways scrolling.
2. Open the screenshots in the folder it prints, and look at the part you changed in both themes and at phone width.
3. If you changed a number, compare it with its source (NWS, ACIS, SPC or the station) for the same time. State both values.
4. If you changed a data source, also test its failure. The page must say data is missing, not show a stale or calm value.

"Blocked or rate-limited sources" are listed as notes, not failures. Say which ones you could not check.
Do not weaken `check.py` to make a change pass. Report what you ran, what you saw and what remains unchecked.
