# Route: `/settings/sources`

**Page:** `apps/web/app/pages/settings/sources.vue` · **Access:** managers (`activity.read`)

## Overview

Per-source health, candidate access, and the number of verified job boards checked. The lede frames the page as where searches look and whether each site is answering. Add a company career site link to grow the global board directory.

## Sections

- **Directory line.** "64 job boards checked."
- **Legend.** One sentence on what "Paused by us" means.
- **Add a company career site.** Labelled field plus Add. The site is detected and stored; success is a toast.
- **Health list.** One row per source: name, kind, candidate access, state, jobs found, errors, paid routes skipped, response time, blocks. Access is shown as free, free account needed, not used automatically, or under review.

## Save paths

| UI | API | Effect |
| --- | --- | --- |
| Add | `POST /api/v1/sources/careers` | Detect the company career system and insert `company_boards`. Supported reviewed adapters become active. Detected but unsupported systems stay unpolled candidates. A generic careers page uses the reviewed JSON-LD reader. |
| (read) | `GET /api/v1/sources/health` | Catalog metrics |
| (read) | `GET /api/v1/sources/directory/stats` | Active board count |

## Edge cases

- A known ATS URL (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, Recruitee) is read through that ATS API.
- Any other public careers URL becomes a `career_jsonld` board. The reader only picks up pages that publish `JobPosting` JSON-LD, so a marketing page adds a board with nothing to find.
- Search providers (Jooble, Adzuna) need platform keys in `apps/api/.env` and acknowledged terms. Without them a field that relies on search has no automatic source; the track page says so and offers job alerts.
- A source with unknown candidate access or unapproved commercial use is listed as under review and stays off automatically.
- Loading, empty, and request-error states each have a short status line.

## RBAC

Owners/admins only for health list. Add careers: `data.write`.
