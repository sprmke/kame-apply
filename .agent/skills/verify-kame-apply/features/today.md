# Today

The home page (`/`). It greets the user by first name, shows the workspace, one "Next step" card, a setup
checklist or a "Setup done" panel, counts (new matches, needs you, applied this week, interviews) and the "Needs
you" list.

## Sub-features

- Greeting and summary line; verify-email banner; Next step card; Finish setup checklist (Turn on AI, Add your
  resume, Start a search) or Setup done panel; numbers; Needs you list with View all

## How to get to it (user POV)

Sign in, or click "Today" in the left navigation (desktop) or the bottom tab bar (phone).

## Driving it with control.mjs

Preconditions: `login`.

| Action           | Command                                 | Proof                                                                           |
| ---------------- | --------------------------------------- | ------------------------------------------------------------------------------- |
| Open             | `node $C open /`                        | snapshot has `heading "Welcome, Verify"` and a `paragraph: Next step`           |
| Desktop capture  | `node $C screenshot --width 1280`       | `today-1280.png`: sidebar navigation, Next step card                            |
| Phone capture    | `node $C screenshot --width 375`        | `today-375.png`: bottom tab bar (Today, Searches, Jobs, Apps, More), no sidebar |
| Phone layout     | `node $C snapshot`                      | `"viewport": {"width": 375 ...}`, `banner` holds Switch workspace, no `navigation "Main"` |
| Follow next step | `node $C click link "Continue"` or the Next step button | `"url"` changes to that step's page                             |

## Gotchas

- The content follows the account's state. A new account shows "Add your resume" as the next step and the Finish
  setup checklist; after resume setup it shows "Setup done" and "Run your first search". Assert on the headings
  that match the state you set up, not on fixed copy.
- More than one "Continue" link exists while the checklist shows; `click` refuses an ambiguous name, so use
  `snapshot` and click a unique one (for example `click button "Add resume"`).
- Set the width back with `--width 1280` after phone captures.
