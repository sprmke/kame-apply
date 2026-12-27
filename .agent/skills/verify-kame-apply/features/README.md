# Kame Apply feature map

`C=.agent/skills/verify-kame-apply/control.mjs`. Baseline for every feature: `node $C up` returned `ok`,
`node $C doctor` is `ok`, then `node $C login` (or a new account from [sign-in.md](sign-in.md)).

Local data: the test user `verify@example.com` ("Verify Tester", workspace "Personal") in this worktree's own
database. Nothing else is seeded: no jobs, no AI key, no search provider keys. The database outlives `down`, so
the test user keeps what earlier runs added; a journey that needs an empty account starts from a new account.

Conventions: find names with `snapshot`; 375 and 1280 render different layouts (bottom tab bar on phones, sidebar
on desktop), so prove a UI change at both; a width stays set until the next `--width`. The left navigation is a
`navigation "Main"` of links: Today `/`, Searches `/tracks`, Jobs `/jobs`, Applications `/applications`, Profile
`/profile`, then Needs you, Help, Settings.

| Feature                    | Route                   | File                                 |
| -------------------------- | ----------------------- | ------------------------------------ |
| Sign in, create an account | `/login`, `/register`   | [sign-in.md](sign-in.md)             |
| Today                      | `/`                     | [today.md](today.md)                 |
| Searches                   | `/tracks`, `/tracks/id` | [searches.md](searches.md)           |
| Set up from your resume    | `/start`, `/profile`    | [resume-setup.md](resume-setup.md)   |

Not mapped yet: Jobs, Applications and tailoring (need job postings, which only a live discovery run fetches from
real job sites), AI features (need a provider key), Settings, the browser extension.
