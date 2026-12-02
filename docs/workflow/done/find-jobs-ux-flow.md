# Find Jobs UX flow

**Status:** Done · **Owner:** web · **Source plan:** Cursor Find Jobs UX Flow

## Goal

Make Find jobs end-to-end clear: live progress, completion CTA into new matches, and aligned entry points.

## Slice 1 checklist

- [x] Critique doc `docs/design/previews/_reviews/app-flow-clarity.md`
- [x] `useDiscoveryRun` + discovery modal (was sheet)
- [x] Matches tab wires modal; server-synced running state
- [x] `/jobs?status=` URL sync, Not-reviewed markers, banner, scoped empty
- [x] View matches / Today / Jobs empty deep links
- [x] i18n, route guides, jargon check, tests

## Slice 2 (polish)

- [x] All `FnDialog` sheets → centered modals
- [x] Persistent Still finding jobs bar (Open / Stop); search keeps running on navigate
- [x] Live found list in progress modal; Matches list refreshes while searching
- [x] `found_at` on board API; date grouping on Matches and Jobs
- [x] Rename New chip to Not reviewed with help copy
- [x] `POST /discovery-runs/{id}/cancel`

## Out of scope

Whole-app restyle, Tailor/Apply/Profile redesigns, SSE migration.
