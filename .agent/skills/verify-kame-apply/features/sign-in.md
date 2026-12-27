# Sign in and create an account

`/login` signs in with email and password and lands on Today (`/`). `/register` creates an account, sends a
"Verify your email" message, and lands on `/start` (set up from your resume). Signed-out visits to app pages go to
`/login?next=<path>`.

## Sub-features

- Sign in; `next` redirect after sign-in; Forgot password link; Create account; verify-email banner ("Confirm
  <email> to secure your account." with Resend link); Sign out from the Account menu

## How to get to it (user POV)

Open any app page signed out: it sends you to Sign in. "Create account" on that page opens the sign-up form. Sign
out from the Account menu (top right, the initial of your name).

## Driving it with control.mjs

Preconditions: `doctor` ok.

| Action            | Command                                                                     | Proof                                                                    |
| ----------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Sign in           | `node $C login`                                                             | `"user": "verify@example.com"`, `"url"` ends `/`                         |
| Who is signed in  | `node $C snapshot`                                                          | `heading "Welcome, Verify"`, `button "Account menu": V`                  |
| Sign out          | `node $C click button "Account menu"`, then `node $C click menuitem "Sign out"` | `"url"` ends `/login`                                                    |
| Signed-out guard  | `node $C open /tracks`                                                      | `"url"` ends `/login?next=/tracks`                                       |
| Open sign-up      | `node $C open /register`                                                    | snapshot has `heading "Create your account"`                             |
| Fill the form     | `node $C fill Name "New Tester"`, `node $C fill Email verify-new-<n>@example.com`, `node $C fill Password "local only 2026"` | each `ok`, `errors` empty                    |
| Create account    | `node $C click button "Create account"`                                     | `"url"` ends `/start`; snapshot has `Confirm verify-new-<n>@example.com` |
| Verification mail | `curl -s 'http://127.0.0.1:8125/api/v1/search?query=to:verify-new-<n>@example.com'` | `messages_count` 1, subject "Verify your email"                 |
| Back to test user | `node $C login`                                                             | `"user": "verify@example.com"`                                           |

## Gotchas

- Use a new `verify-new-<n>@example.com` each time (`date +%s` works for `<n>`); registering an email that exists
  fails. Passwords need at least 10 characters.
- `open /register` or `/login` while signed in redirects to `/`: sign out first. `login` itself clears the session
  first, so it works from any state.
- Loading a page signed out logs one `401` from `/api/v1/auth/refresh`: expected, not a finding.
- Google sign-in has no local client: never use it.
- Mailpit is shared by every worktree; search by the exact address.
