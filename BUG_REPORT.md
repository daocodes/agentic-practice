# Bug: Expenses added for certain dates disappear after saving

**Reported by:** Finance ops (via PM)
**Severity:** High. Monthly totals are wrong, and people are re-entering expenses they think didn't save, which creates duplicates.
**Environment:** Local build, Chrome, macOS

## What happened

I was closing out my expenses for the month and added a dinner I'd forgotten to log. I filled in the description, picked "Food", typed the amount, picked the date, and clicked **Add expense**. The description and amount fields cleared like they always do, and I didn't see any error, but the dinner never showed up in the list. The monthly total at the top didn't change either.

I thought it hadn't saved, so I added it again. Same thing. I tried flipping to the next month in case it went there by mistake. It's not there either.

Other expenses I added the same afternoon, with different dates, showed up fine. So it's not that saving is broken across the board; it's something about that specific entry.

A teammate says she's seen "missing" expenses before around month-end, but she assumed she'd forgotten to click save.

## Steps to reproduce

1. Open the app and stay on the current month (December 2026).
2. Add an expense: "Team dinner", Food, $84.00, date **December 31, 2026**.
3. Click **Add expense**.

**Expected:** "Team dinner" appears in the December list, and the December total goes up by $84.00.
**Actual:** The form clears as if it saved, but the expense doesn't appear in December or January, and the total doesn't change.

For comparison, the same expense dated December 30 shows up right away.

## Notes

- I don't know if the data is lost or only hidden. If it's being saved somewhere, the duplicates I created will need cleaning up.
- This matters most at month-end close, which is exactly when people are entering last-day expenses.
