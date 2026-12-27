# Set up from your resume

`/start` turns a resume (file or pasted text) into a profile, job-form answers and a first search, in three steps:
Your resume, Reading, Check. Nothing saves until the user clicks "Use these and start searching" (or "Save for
later"). Without an AI key it fills the basics: name, headline, location, skills, field of work.

## Sub-features

- Upload a file or paste text; "What do you want next?"; Check step with Keep checkboxes per fact, Answers for job
  forms with common answers, Lowest pay, Searches, Writing style, Resume studio, timezone; Save for later; Use
  these and start searching; Setup done panel on Today with Undo setup; the saved Profile page

## How to get to it (user POV)

A new account lands here after sign-up. Otherwise Today's "Add your resume" step, or open `/start`.

## Driving it with control.mjs

Preconditions: a new account from [sign-in.md](sign-in.md) (lands on `/start`), so the profile starts empty.

| Action        | Command                                                         | Proof                                                                              |
| ------------- | --------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Open          | `node $C open /start`                                           | snapshot has `heading "Set up from your resume"` and `Step 1 of 3`                 |
| Paste         | `node $C fill "Or paste your resume" "$RESUME"` (below)         | `ok`, `errors` empty                                                               |
| Read it       | `node $C click button "Read my resume"`                         | snapshot has `Step 3 of 3`, `textbox "Name": ANA REYES`, `textbox "Headline": Registered Nurse` |
| Save          | `node $C click button "Use these and start searching"`          | `"url"` is `/tracks/<uuid>?setup_done=1`, `errors` empty                           |
| Profile saved | `node $C open /profile`                                         | snapshot has `heading "ANA REYES"`, `Registered Nurse`, skills `patient care triage mentoring EMR` |
| Today         | `node $C open /`                                                | snapshot has `region "Setup done"` with `button "Undo setup"`                      |

`RESUME` (bash; plain text in, nothing personal):

```bash
RESUME=$'ANA REYES\nRegistered Nurse\nManila, Philippines\nana@example.com\n\nSummary\nRegistered nurse with 6 years in acute care.\n\nSkills: patient care, triage, mentoring, EMR\n\nExperience\n2019 - Present Charge Nurse at St. Luke Medical Center\n\nEducation\n2013 - 2017 BS Nursing, University of Santo Tomas'
```

## Gotchas

- Without AI the Experience section of the profile stays empty ("No roles yet") and the Check step says "Turn on
  AI to read your full work history". That is expected locally, not a failure.
- "Upload a file" needs a file chooser; `control.mjs` has no upload command, so use paste.
- Running it again on an account that already finished setup adds to that profile; start from a new account for a
  clean result.
- The Check step is long: `snapshot` output runs to hundreds of lines. Look for the heading and the two buttons at
  the end.
