# Source coverage and free applications

**Status:** Done · **Owner:** discovery · **Scope:** Phase 5 follow-up

## Goal

Find materially more relevant jobs across roles and countries without depending on one aggregator, charging the candidate to apply, or bypassing a platform's access controls.

The target is not literal whole-internet scraping. The target is broad, measurable coverage of direct-employer postings plus compliant paths into gated and regional boards.

## Starting gap

- The shipped automatic catalog has six ATS adapters and six general boards.
- Non-tech packs mainly rely on Jooble and Adzuna for keyword and location search.
- The company directory is weighted toward technology employers, so hospitality and other local roles receive little benefit from direct ATS polling.
- Personio, Workday, BambooHR, and Breezy URLs can be detected, but their dedicated adapters are not shipped.
- LinkedIn, Indeed, JobStreet, JobsDB, and SEEK cannot be treated as unrestricted server-side search APIs. Their compliant paths are alerts, extension clips, public user-opened searches, or an approved partnership.
- Source health counts jobs and errors, but does not yet show candidate cost, direct-apply share, or source concentration.

## Decisions

1. Automatic sources must be free for the candidate to view and start an application.
2. Prefer direct employer and ATS URLs over aggregator landing pages.
3. Unknown candidate-cost status fails closed. Research it before enabling the source.
4. A source that dominates a run is a coverage warning, not proof of broad coverage.
5. LinkedIn, Indeed, JobStreet, JobsDB, and SEEK stay out of server-side logged-in scraping.
6. No CAPTCHA solving, proxy rotation, stealth browsing, or retries through another identity.

## Coverage stack

### A. Direct employer sources

Highest priority because they are fresher, easier to deduplicate, and normally free to apply.

1. Ship Personio XML using its documented public career-site feed.
2. Add Workday public career-site support with conservative pagination and a terms note. Prefer public sitemaps and structured pages where possible because Workday does not document the CXS endpoint as a general public API.
3. Validate and add BambooHR and Breezy only after public-endpoint and terms review.
4. Evaluate Teamtailor, Pinpoint, Jobvite, iCIMS, Taleo, SuccessFactors, Rippling, Dover, and Gem by volume. Use generic JSON-LD and sitemaps where a dedicated endpoint is not documented.
5. Expand the company directory by:
   - monthly Common Crawl URL-pattern discovery;
   - links found in alerts, clips, and aggregator results;
   - user-added career pages;
   - curated employer lists by field and country;
   - validated hotel, restaurant, hospital, BPO, logistics, manufacturing, and government employers in the Philippines and target Asian markets.

### B. Free public feeds and approved APIs

Add only when commercial use, attribution, quotas, and candidate access have been reviewed.

- We Work Remotely RSS and Working Nomads for additional remote coverage.
- HN Who Is Hiring through the public Algolia API.
- USAJobs and other official government feeds where relevant.
- Reed for the UK.
- Careerjet only if its affiliate terms and required user-IP handling fit the hosted product.
- Adzuna only with a commercial licence after its evaluation period. Do not present its free developer quota as permission for ongoing commercial use.
- Jooble remains supplemental. It must not be the sole source for a field or country.

### C. Philippines and Asia

- **PhilJobNet:** first regional adapter candidate. It is the official DOLE/BLE portal, public listings are visible, accounts are free, and employers are accredited. Review robots and page terms before automated polling.
- **DMW / PEGPB:** add public links and verification for government-to-government openings, licensed agencies, and job orders. This is also a safety input for overseas roles.
- **Kalibrr and Glints:** user-opened search, alerts where supported, and extension clips. Review public endpoints before considering any adapter.
- **JobStreet, JobsDB, SEEK:** saved-search alerts, extension clips, and user-opened searches. Revisit automation only through approved SEEK partner access.
- **LinkedIn and Indeed:** saved-search alerts, extension clips, and user-opened searches. Their current partner APIs do not provide an unrestricted general job-search feed.
- Evaluate FastJobs, Bossjob, Mynavi, Daijob, Wantedly, JobKorea, Saramin, Jobs in Japan, and country government portals one at a time. Do not enable them from name recognition alone.

### D. User-owned discovery

- Parse forwarded alerts from every supported board and follow links to the employer ATS when present.
- Let the extension save any listing the user is already viewing, including logged-in pages.
- Add target-company watchlists so users can follow employers even when no board API exists.
- Mine ATS and company links from every clip or alert to improve future automatic coverage.
- Provide public search links for regional boards that cannot be automated.

## Candidate-paywall gate

### Source contract

Add these reviewed fields to adapter metadata and the source catalog:

- `candidate_access`: `free`, `free_account`, `paid`, or `unknown`
- `application_route`: `direct`, `aggregator_redirect`, or `platform_apply`
- `commercial_use`: `approved`, `evaluation`, `restricted`, or `unknown`
- `reviewed_at` and `evidence_url`

Only `free` and `free_account` sources with approved commercial use may run automatically. `evaluation` sources stay off in production after the evaluation window.

### Result validation

1. Resolve redirects with SSRF checks, a small hop limit, and no browser impersonation.
2. Detect a known ATS or employer-owned final URL and promote it to the canonical application route.
3. Classify paid-membership and subscription walls from reviewed domains plus page evidence. A domain list alone is not enough.
4. Reject the route when payment is required merely to see or start the application.
5. Preserve the job only if another free source or direct employer route exists.
6. Show rejected-paywall counts in source health. Never silently count them as usable jobs.

Placement or recruitment fees in the posting are handled separately by trust and safety. They should raise a risk reason even when the website itself is free.

## Diversity and quality measurements

Add per run, field, and country:

- usable jobs and unique employers;
- direct employer or ATS apply percentage;
- candidate-free percentage;
- largest-source share and source concentration;
- new-to-Kame versus duplicates;
- freshness and closed-link rate;
- location and eligibility completeness;
- jobs rejected for paywall, block, stale link, or missing application route.

Use a warning when one source supplies more than half of usable results. Do not impose a quota that hides relevant jobs. The warning should trigger source expansion for that field and country.

## Delivery slices

### Slice 1: enforce quality

- [x] Add source contract fields and fail-closed registration tests.
- [x] Add safe redirect resolution and direct-URL promotion for aggregator results.
- [x] Add candidate-paywall rejection and metrics.
- [x] Update Sources UI with `Free`, `Free account`, `Restricted`, and `Review needed` states.
- [x] Tests: direct URL wins, paid-only route rejected, free-account route allowed, unknown source disabled, redirect SSRF blocked.
- [x] DNS pin on outbound source and redirect fetches; robots redirect/error fail closed.

### Slice 2: widen direct coverage

- [x] Personio adapter, fixture, directory detection, terms note, closed-job behavior, and tests.
- [x] Workday, BambooHR, and Breezy: no unrestricted public feed found; keep detection, career JSON-LD, alerts, and clips only.
- [x] Common Crawl import stays candidate-only; active counts stay separate from unverified slugs.

### Slice 3: Philippines and Asia

- [x] PhilJobNet robots/terms reviewed; no unrestricted public adapter yet. Exposed as official search/alert guidance.
- [x] PhilJobNet, DMW, Kalibrr, Glints, JobStreet, JobsDB, and SEEK guidance by country.
- [x] User-added employer career pages and learned ATS boards provide the watchlist path across industries; unverified directory discoveries remain candidates until reviewed.

### Slice 4: more feeds and alerts

- [x] We Work Remotely RSS.
- [x] Expand sender parsers for regional alert emails (Glints, JobsDB).
- [x] Learn company ATS boards from every alert and extension clip; poll `user_supported` and `observed_job_link`.

## Closure result

- The automatic catalog now includes reviewed source-access metadata and disables unknown, paid, restricted, or evaluation-only sources by default.
- Personio and We Work Remotely expand direct-employer and independent-feed coverage. The curated directory has 64 active boards; Common Crawl discoveries remain separate candidate records rather than inflating that number.
- Alerts, extension clips, user-added career pages, and public search guides cover LinkedIn, Indeed, JobStreet, JobsDB, SEEK, Glints, and other sites that cannot be polled as unrestricted server-side feeds.
- Direct ATS routes replace aggregator routes when available. FlexJobs and JobLeads paid-only routes are rejected before persistence, including after redirects and extension clips.
- Source fetches pin validated DNS addresses, do not follow redirects automatically, fail closed on robots errors, and open the source circuit on block signals.
- Run summaries report candidate-free share, direct-apply share, employer count, largest-source share, concentration warnings, and paywall rejections.

Further adapters such as Working Nomads, HN, USAJobs, and Reed are ongoing catalog expansion, not unfinished acceptance work. Each needs its own commercial-use, candidate-access, quota, and regional-value review before enablement. DMW agency and job-order verification belongs to the overseas-role safety module rather than source discovery.

## Acceptance criteria

- No automatically enabled source has `paid` or `unknown` candidate access.
- A job available through an aggregator and an ATS opens the ATS application.
- A paid-only application route never enters the ready-to-apply queue.
- Philippines hospitality discovery includes at least three independent channels, with at least one direct-employer or official-government channel.
- LinkedIn, Indeed, and JobStreet jobs can enter through alerts or extension clips without Kame signing in or scraping a logged-in account.
- The run summary reports source concentration and direct-apply share.
- A block signal disables the source and does not trigger evasion or identity rotation.

## Activity log

Discovery runs continue to emit their existing run audit event. User-added career pages and source-setting changes use the existing company/source mutation audit paths. The source catalog refresh and adapter metadata are operator configuration, not workspace mutations.

## References reviewed 2026-11-20

- [Personio public XML feed](https://developer.personio.de/v1.0/reference/get_xml)
- [PhilJobNet](https://philjobnet.gov.ph/)
- [PhilJobNet vacancies](https://philjobnet.gov.ph/job-vacancies/)
- [DMW PEGPB services](https://dmw.gov.ph/pegpb-services)
- [SEEK developer introduction](https://developer.seek.com/introduction)
- [LinkedIn Job Posting API](https://learn.microsoft.com/en-us/linkedin/talent/job-postings/api/overview)
- [Indeed partner documentation](https://docs.indeed.com/)
- [Glints jobseeker application guide](https://help.glints.com/hc/en-us/articles/4409619380761-Apply-a-Job-on-the-Glints-Website)
