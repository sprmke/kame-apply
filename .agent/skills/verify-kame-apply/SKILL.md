---
name: verify-kame-apply
description: Launch this worktree's Kame Apply (API and web) on its own local database, sign in as the local test user, drive the web app like a user and capture screenshots. Use to prove a UI or flow change works in the real app before review.
---

# verify-kame-apply

`control.mjs` is a small CLI on the repo's `@playwright/test`. Each command prints one JSON object; `"ok": false`
exits 1 with `error` and `hint`. From the worktree root: `C=.agent/skills/verify-kame-apply/control.mjs`, then
`node $C --help`. Feature map: [features/README.md](features/README.md).

Needs `pnpm install && uv sync --all-packages` in the worktree and Docker running on a local socket (`up` refuses a remote Docker context). Never `playwright install`: the browsers are installed once on this
Mac; if Chromium is missing, the browser step fails with that message and Mike installs it.

## Launch

`node $C up` does, in order:

1. `pnpm run dev:docker`: the shared local Postgres (127.0.0.1:5442), MinIO and Mailpit.
2. Creates this worktree's own database, `kame_apply_verify_<8 hex of the worktree path>`, on that Postgres, with
   the same role grants as `scripts/dev/ensure-db-roles.sh`, and runs the migrations to head on it from
   `.local/verify/run` (step 3), so no `apps/api/.env` is read.
3. Starts the API (`uvicorn --reload`) on a free port in 8700-8799 and the web (`nuxt dev`) on the matching port in
   3700-3799, both on 127.0.0.1. The API runs from `.local/verify/run`, a folder with no `.env`, with only `PATH`,
   `HOME`, `USER`, `LOGNAME`, `SHELL`, `TMPDIR`, `LANG`, `LC_ALL` passed through, plus `ENVIRONMENT=local`, the two
   local database URLs, `AUTH_RATE_LIMIT_ENABLED=false`, `SCHEDULER_ENABLED=false` and the API, web and CORS
   origins. Every other setting is the code default: local MinIO, local Mailpit, no Sentry, no Resend, no search
   provider keys. The web gets `NUXT_PUBLIC_API_BASE` (this API) and an empty `NUXT_PUBLIC_SENTRY_DSN`; these
   win over any `apps/web/.env`, and step 5 checks what is actually served.
4. Registers the test user `verify@example.com` (password: `PASSWORD` in `e2e/helpers.ts`) through the API when
   the database lacks it, signs it in through the API and checks the row landed in this worktree's database.
5. Refuses unless `/login` is served with `apiBase` equal to this worktree's loopback API, the API's CORS allows
   this web origin, and `/login` hydrates in headless Chrome.

`ok: true` means the app is usable. A cold start (new database, every migration, first Vite build) took about 4
minutes; with the database already there about 2. Run `up` in the background or with a 10 minute timeout. A
second `up` while one is starting waits for it and returns `"reused": true`; do not `down` a starting `up`
(`down` refuses anyway). Logs: `.local/verify/{api,web,browser}.log`. State (PIDs with start time and folder,
ports, width): `.local/verify/state.json`, created with an exclusive create and removed whenever `up` fails or is
interrupted.

## Doctor

`node $C doctor` is read-only. Drive only when `ok` is true. Checks: local Postgres answers; the API and web PIDs
are the processes `up` started (same start time and folder); each port's listener is in that process group;
`/readyz` is ready; `/login` serves `apiBase` equal to this worktree's loopback API; this database is at the
alembic head; the test user row exists. It also reports `head`, `upHead` and `dirty`: uvicorn `--reload` and
Vite HMR follow the working tree, but a new migration needs `down` then `up`.

## Drive

```bash
node $C login                                   # fresh sign-in as verify@example.com on /login
node $C open /tracks                            # a path on this worktree's web origin only
node $C snapshot                                # accessibility tree: roles and names
node $C click button "New search"               # exact name first, then a unique substring
node $C click button More --nth 2               # the 2nd exact match when a name repeats
node $C fill "What role are you looking for?" "Cook, chef, kitchen, Manila"
node $C press Escape
node $C wait-settle
node $C console                                 # errors since the last command
```

- Every command but `console` checks the page is on this worktree's exact web origin after it acts (`click`,
  `fill`, `press` and the rest also before; `open` and `login` refuse a target off it), then waits
  until requests finish and the layout stops moving (`"settled": true`; when false, `pending` lists open
  requests). The first visit to a route in `nuxt dev` compiles it; run `wait-settle` if it did not settle.
  `settled` only covers requests started during that command. Requests an earlier command left in `pending` are
  not tracked, so after `"settled": false` check the page with `snapshot` before trusting the next result.
- `errors` lists console errors, uncaught page errors and failed requests since the previous command. Chrome
  keeps what the current page logged while no command ran and hands it to the next command, so a late error is
  still reported. It drops that when the page navigates on its own between commands (a timed redirect): after
  such a page, run `console` before the redirect fires. Failed commands still return `url`,
  `viewport` and `errors`. Every entry is a finding except one: a `401` from `/api/v1/auth/refresh` when the page
  loads signed out (the app checks for a session).
- `login` clears the browser's cookies and local storage first, so it always ends signed in as the test user.
- One headless Chrome per worktree stays open between commands, so a dialog or menu opened by one command is
  still open for the next. Run drive commands one at a time: two at once can each start a Chrome. The window
  keeps the `--width` between commands too (headless Chrome's window is at least 500 px wide, so 320 to 414 sit
  at 500 between commands, below the app's 1024 and 1280 breakpoints).
- Handles are roles, accessible names and labels; never coordinates.

## Evidence

`node $C screenshot [--name today-375] [--width <w>] [--theme light|dark] [--pr <n>] [--full]` waits for the layout to settle
(and captures nothing, `ok: false`, when it does not) and writes `~/Projects/personal-projects/kame-ops/state/evidence/kame-apply-<pr|local>/<head>/<name>.png`
(`<head>` is the 12-character commit at capture time; `dirty` says whether the tree had changes). The default
name is `<path>-<width>`, or `<path>-dark-<width>` in the dark theme. It never writes inside the worktree, and refuses a path that resolves outside the
evidence folder. `<w>` is one of the repo's test widths: 320, 375, 414, 768, 820, 1024, 1280, 1440, 1920, 2560.
`--width` and `--theme` also work on `open`; both stay for later commands until changed. `--theme` sets the browser's
color scheme (default light), which the app follows until the user picks a theme with the header switch. If that
switch was used, `login` clears the saved choice; check that the capture shows the theme you asked for. With `--pr`,
`st-agent evidence upload <pr url>` finds the files. Never commit media.

Proof standards:

- Drive the real user path (links, buttons, forms), never test-only endpoints or internal setters.
- Capture the action and the resulting state with `errors` empty (save for the signed-out refresh 401), and
  check the side effect the user relies on: the item still there after `open` reloads the page, or the mail in
  local Mailpit (`curl -s 'http://127.0.0.1:8125/api/v1/search?query=to:<email>'`).
- Prove a UI change at least at 375, 820 and 1440 (`.cursor/rules/mobile-responsive.mdc`), and 375 and 1280 for
  the ship card's before and after; the layouts differ (bottom tab bar on phones, sidebar on desktop). The design
  system's full matrix (`docs/design/design-system.md`, required test widths) is every width above, in both
  `--theme light` and `--theme dark`: use it for design work and layout changes.
- Local data and the test user only. When the data lacks what a journey needs, the journey fails and the reason
  goes in that feature's Gotchas. Never weaken a journey to make it pass.

## Cleanup

`node $C down` stops the browser, web and API process groups that `up` started, each only after checking the
recorded PID, start time and folder still match (anything else is listed under `skipped`, never signalled). It
removes the state file and the browser profile, and leaves Docker, this worktree's database and the evidence. Run
it after every failed attempt too.

## Gotchas

- Docker is shared by every checkout and worktree: one Postgres server (127.0.0.1:5442), one MinIO bucket
  `kame-apply`, one Mailpit. The database is not shared: each worktree has its own `kame_apply_verify_*`, so a
  branch's migrations never touch another checkout's data. Never run `pnpm run stop:docker` or `db:reset:local`
  for this skill; other checkouts use those services.
- If Docker or its containers stop while you drive (doctor shows `local postgres` false, `errors` show CORS blocks
  or `ERR_FAILED` on API calls), run `pnpm run dev:docker`, then `doctor`. After a Docker restart MinIO's health
  check can time out once and fail `dev:docker`; wait a few seconds and run it again.
- The worktree database outlives `down` and keeps everything earlier runs added. To start over, after `down`:
  `docker compose -f infra/docker-compose.dev.yml exec -T postgres psql -U kame_apply -d postgres -c "drop database <db from up> with (force)"`,
  then `up`.
- Nothing calls a hosted service: no `.env` is read, all URLs are loopback, and `up` refuses a web app that calls
  any API but its own. AI, job discovery and Google sign-in need keys or the internet, so they are not driven.
  One exception: `nuxt dev` fetches icons missing from its local bundle from `api.iconify.design` (icon names
  only). A slow fetch shows up as `"settled": false` with that URL in `pending`; run `wait-settle`, then
  `snapshot`. Never repeat a command that changes state (click, fill, press): its action already ran.
