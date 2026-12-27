# Searches

A search (a "track" in the code and URLs) is a role the user wants. `/tracks` lists them; `/tracks/<id>` shows
one with its matches, What to look for, How we work, History and Improve tabs.

## Sub-features

- New search dialog (Describe it, Pick a template, Copy a search; Field of work; role; optional name); search
  page with numbers and tabs; list with More menu (Duplicate, Archive); View matches; Find jobs now

## How to get to it (user POV)

Click "Searches" in the left navigation, then "New search".

## Driving it with control.mjs

Preconditions: `login`.

| Action           | Command                                                              | Proof                                                                   |
| ---------------- | -------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Open the list    | `node $C open /tracks`                                               | snapshot has `heading "Searches"` and `button "New search"`             |
| Start a search   | `node $C click button "New search" --nth 1`                          | snapshot has `dialog "New search"` with `tab "Describe it" [selected]`  |
| Describe it      | `node $C fill "What role are you looking for?" "Cook, chef, kitchen, Manila"` | `ok`, `errors` empty                                           |
| Create           | `node $C click button "Create search"`                               | `"url"` is `/tracks/<uuid>`; snapshot has `heading "Cook, chef, kitchen, Manila"` and `No search has run yet.` |
| Persisted        | `node $C open /tracks`                                               | the list has `link "Cook, chef, kitchen, Manila ..."` after a full reload |
| Capture          | `node $C screenshot --name searches-1280`                            | PNG of the list                                                         |

## Gotchas

- When the account already has searches, "New search" appears twice (header and the last list item), and plain
  `click button "New search"` refuses the ambiguous name. `--nth 1` is the header button, so it works either way.
- Do not click "Find jobs now": a discovery run fetches real job sites on the internet. Locally there are no
  search provider keys, and the search page says "No source can search this yet" for most fields, so Matches stay
  0. Jobs-based journeys are not mapped for this reason.
- "Field of work" defaults to the workspace's field (Technology and software for the test user).
- Each create adds a row to this worktree's database that stays after `down`; use distinct role text when you
  need to find yours.
