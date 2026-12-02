# App flow clarity review

**Date:** 2026-11-19 · **Method:** ux-clarity-review five questions against live route guides and code · **Scope:** core loops (not a visual redesign)

## Summary

Signal chrome is in place, but several loops still fail **what happens if I click** and **is anything waiting on me**. The worst gap is Find jobs: the run ends without a completion moment, and **View matches** opens the Jobs board on All, so new openings stay invisible.

## Section scores

| Screen / loop | Q1 Where | Q2 For | Q3 Next | Q4 Happens | Q5 Waiting | Overall |
| --- | --- | --- | --- | --- | --- | --- |
| Today | pass | partial | fail | fail | partial | fail |
| Searches list | pass | pass | pass | pass | pass | pass |
| Matches (`/tracks/:id`) | pass | pass | pass | fail | fail | fail |
| Jobs reader | pass | pass | pass | partial | fail | fail |
| What to look for | pass | pass | pass | pass | pass | pass |
| Tailor | pass | pass | partial | partial | pass | partial |
| Applications | pass | pass | pass | pass | partial | partial |
| Needs you | pass | pass | pass | pass | pass | pass |
| Profile / Settings | pass | partial | partial | pass | pass | partial |

## Ranked issues (max six)

1. **Find jobs has no completion.** Before: button flips to Running, then idle last-search line. After: results sheet with Searching / Done / Error and **Review N new matches**. Why: Q4, Q5.
2. **View matches ≠ new openings.** Before: `/jobs?track=` with All. After: deep-link `/jobs?track=&status=new` when the last run linked new jobs. Why: Q2, W2.
3. **Jobs New chip is local only.** Before: `statusFilter` ignores the URL; rows have no New marker. After: seed and write `?status=`, New glyph+word on rows, banner when filtered to New. Why: Q5, B8.
4. **Today says Run search for navigation.** Before: CTA label Run search opens Matches without discovering. After: **Open search** (or keep Find jobs now only on Matches). Why: Q3, W2, glossary verb+object.
5. **Background runs invisible on Matches.** Before: live UI only while the click-owned poll runs. After: treat latest history run `queued`/`running` as live. Why: Q5.
6. **Jobs empty sends users to /tracks.** Before: no scoped Find jobs now. After: when `?track=` is set, link to that search's Matches. Why: Q3, S1.

## One fix that matters most

Ship the Find jobs results sheet and `/jobs?status=new` deep links so a finished search always answers "what did we find?" in one click.

## Backlog (later slices)

1. Today: one primary next step that never uses Run for navigation-only.
2. Jobs: stronger unread/seen beyond status filter.
3. Tailor: Accept vs Edit clarity.
4. Applications: Needs you vs Watching.
5. Profile / Settings density.

## Related plan

`docs/workflow/done/find-jobs-ux-flow.md`
