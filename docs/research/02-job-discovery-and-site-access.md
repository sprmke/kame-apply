# Research 02: Job discovery, global coverage, and site access

**Researched:** 2026-10-28 · Feeds into Phases 4, 5, 12, 16.

The question asked was how to crawl the internet for open roles, including sites that need a login (LinkedIn, JobStreet, Indeed), and how to get past bot checks. Short answer: **most of the world's jobs are published through a small number of company ATS platforms with public JSON endpoints.** Covering those, plus official board APIs, email alerts, and a browser extension in the user's own session, gets more jobs, with better data, than scraping gated boards. It also doesn't get the user's accounts banned. Section 5 explains why we don't build bot evasion.

## 1. Coverage strategy (layers, cheapest and safest first)

```
Layer 1  Company ATS APIs ─────────── largest share of direct-employer jobs; full JD, structured fields; zero auth
Layer 2  Job-board / aggregator APIs ─ broad + country coverage via official free keys
Layer 3  Company career pages ─────── schema.org JobPosting JSON-LD + sitemaps (what Google for Jobs reads)
Layer 4  Email job alerts ─────────── LinkedIn / JobStreet / Indeed / Glassdoor alerts forwarded to the workspace inbox
Layer 5  Browser-extension clips ──── user saves any job page they are viewing (incl. logged-in sites)
Layer 6  Personal-mode adapters ───── logged-out public search pages (LinkedIn guest, JobStreet public), opt-in, low volume
```

Every job keeps links to **all** places it was seen; the canonical apply URL prefers the company ATS (better for the user, no platform ToS issues for assisted applying).

## 2. Source catalog

### Layer 1: ATS platforms (public endpoints, per company "board")

| ATS | Public endpoint (per company slug) | Notes |
| --- | --- | --- |
| Greenhouse | `GET boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true` | Proven in kame-hunt. Questions per job: `/jobs/{id}?questions=true` (useful for pre-drafting answers). |
| Lever | `GET api.lever.co/v0/postings/{slug}?mode=json` (EU: `api.eu.lever.co`) | `workplaceType`, `country`. Proven in kame-hunt. |
| Ashby | `GET api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true` | Many AI startups; structured compensation. Proven. |
| Workable | `GET apply.workable.com/api/v1/widget/accounts/{slug}` | Proven. |
| SmartRecruiters | `GET api.smartrecruiters.com/v1/companies/{id}/postings` | Official public Posting API. |
| Recruitee | `GET {slug}.recruitee.com/api/offers/` | Public careers API. |
| Personio | `GET {slug}.jobs.personio.de/xml` (also `.com`) | Documented public XML career-site feed; shipped. |
| Workday | Public career pages | URL detection and user clips only. The CXS endpoint is not documented as a general public API, so no dedicated automatic adapter ships. |
| BambooHR | Public career pages | The documented ATS API requires employer authentication. URL detection and user clips only. |
| Breezy HR | Public career pages | No documented unrestricted public feed found. URL detection and user clips only. |
| Teamtailor, JazzHR, Rippling, Pinpoint, Dover, Gem, Jobvite, iCIMS, Taleo, SuccessFactors | Career pages | Use Layer 3 (JSON-LD/sitemap) via a generic adapter; add dedicated adapters only when volume justifies it. |

#### The company directory (how coverage grows by itself)

ATS endpoints need company slugs. We build and maintain a `company_boards` directory automatically:

1. **Common Crawl index** (free, public): query the CDX index for URL patterns like `job-boards.greenhouse.io/*`, `boards.greenhouse.io/*`, `jobs.lever.co/*`, `jobs.ashbyhq.com/*`, `apply.workable.com/*`, `*.myworkdayjobs.com/*`, `jobs.smartrecruiters.com/*`, `*.recruitee.com/*`, `*.jobs.personio.*`. Extract slugs, then validate each one against its API. This alone yields tens of thousands of boards. Refresh monthly per new crawl.
2. **Link mining:** every job we ingest from boards, emails, or clips whose apply URL points to an ATS adds that board to the directory.
3. **User adds:** paste a careers URL; we detect the ATS and slug.
4. **Health checks:** boards that 404 or stay empty for 60 days are deactivated (kame-hunt `companies:check`, automated).
5. **Smart polling:** boards are polled by tier. Boards that matched any Track recently get frequent polls; cold boards get weekly polls. Use `ETag`/`If-Modified-Since` where supported.

Directory data (company name, domain, ATS, slug, size/industry when known) is **global** (shared across tenants), so every new workspace benefits immediately.

### Layer 2: Job-board and aggregator APIs

| Source | Access | Coverage | Notes |
| --- | --- | --- | --- |
| Adzuna API | Evaluation key; commercial licence required after evaluation | ~20 countries (US, UK, AU, CA, DE, FR, IN, NZ, SG, ZA, BR, NL, PL, ...) | Implemented but disabled automatically while commercial use is evaluation-only. |
| Jooble API | Free key on request | ~70 countries incl. PH | Aggregator; dedupe heavily. |
| Careerjet API | Free affiliate key | ~90 countries incl. PH | Aggregator; requires user IP/agent params per their terms. |
| USAJobs | Free key | US federal | |
| Reed (UK) | Free key | UK | |
| The Muse | Public API | US-heavy | |
| Remotive, Remote OK, Himalayas, Arbeitnow, Jobicy, We Work Remotely (RSS) | Public JSON/RSS | Remote | Shipped with reviewed candidate access; WWR attribution and link back are preserved. Working Nomads remains a reviewed-source candidate. |
| HN "Who is hiring" | Algolia HN API | Startups | Monthly thread parsing (LLM-assisted extraction). |
| Regional boards with RSS/APIs | Varies | Per country | Added through the source-adapter skill as demand appears. |

Not available as free APIs: LinkedIn, Indeed (publisher API closed), Glassdoor, JobStreet/SEEK (partner-only), ZipRecruiter (partner). These are covered by Layers 4–6.

Candidate-subscription sources are not coverage: FlexJobs and JobLeads are rejected when they are the only application route. Their official membership documentation was reviewed on 2026-11-20. A duplicate may remain only when another free direct route exists.

#### Philippines and Asia additions reviewed 2026-11-20

| Source | Candidate access | Compliant Kame path | Notes |
| --- | --- | --- | --- |
| PhilJobNet | Free account; public browsing | Evaluate a polite public-page adapter; expose public search immediately | Official DOLE/BLE portal. Only accredited employers may post. Strong candidate for local and hospitality roles. |
| DMW government-to-government vacancies | Free public information | Public search link and targeted career-page monitoring | Use for legitimate overseas openings and agency verification, not as a generic scraper. |
| Kalibrr | Free for jobseekers | Alerts when available, extension clip, user-opened search | Philippines-focused. Do not automate a logged-in account. |
| Glints | Free account to apply | Alerts, extension clip, user-opened search | Useful across Southeast Asia, especially Indonesia and Singapore. Treat logged-in pages as user-session only. |
| JobStreet / JobsDB / SEEK | Free candidate path; partner API access is restricted | Email alerts, extension clip, user-opened public search | SEEK's API requires partner approval and is aimed at recruitment-software integrations. No server-side logged-in scraping. |
| LinkedIn | Free candidate path; job APIs are approved-partner products | Email alerts, extension clip, user-opened public search | The public Job Posting API is not a general job-search API and requires approval. |
| Indeed | Free candidate path; current APIs are partner/employer integrations | Email alerts, extension clip, user-opened public search | Do not treat employer posting APIs as a general search feed. |

Official references: [PhilJobNet](https://philjobnet.gov.ph/), [PhilJobNet vacancies](https://philjobnet.gov.ph/job-vacancies/), [DMW PEGPB services](https://dmw.gov.ph/pegpb-services), [SEEK developer access](https://developer.seek.com/introduction), [LinkedIn Job Posting API](https://learn.microsoft.com/en-us/linkedin/talent/job-postings/api/overview), [Indeed partner docs](https://docs.indeed.com/), [Glints jobseeker help](https://help.glints.com/hc/en-us/articles/4409619380761-Apply-a-Job-on-the-Glints-Website).

### Layer 3: Company career pages (generic adapter)

- Read `sitemap.xml` + careers pages; extract `application/ld+json` objects of `@type: JobPosting` (title, description, datePosted, validThrough, employmentType, hiringOrganization, jobLocation, applicantLocationRequirements, jobLocationType=TELECOMMUTE, baseSalary). This is the same data Google for Jobs indexes, published by employers so that crawlers read it.
- Respect `robots.txt` and crawl-delay; descriptive User-Agent with contact URL; cache; conditional requests.
- Tooling: `httpx` + `selectolax` for static pages; `extruct` for JSON-LD; Playwright only for JS-only pages, rate limited; optional Crawl4AI for markdown extraction of non-structured pages, with an LLM to extract fields.

### Layer 4: Email job alerts (covers gated platforms without scraping)

- Each workspace gets a private inbound address (e.g. `alerts+{token}@in.kameapply.app`) via **Cloudflare Email Routing → Email Worker → API webhook** (free).
- The user sets up saved searches on LinkedIn/JobStreet/Indeed/Glassdoor/Kalibrr and forwards or auto-forwards the alert emails. Parsers per sender (template-based, LLM fallback) turn them into jobs, then follow links to the employer ATS when present.
- Why not Gmail API by default: reading Gmail is a restricted OAuth scope. A public multi-tenant app then needs Google's verification plus a paid annual security assessment. Forwarding avoids that cost entirely. Gmail OAuth stays optional for personal/self-hosted mode (reuse kame-homes `gmail-listener`).

### Layer 5: Browser extension clips

When the user is on any job page (LinkedIn, JobStreet, Indeed, a company site), the extension's **Save to Track** reads the page the user is viewing and sends it to the app. It also detects when the user has applied (submit button clicked / confirmation page) and logs the application. This is the Teal/Huntr/Simplify pattern. It's user-initiated, at human pace, in the user's own session; no background crawling of logged-in pages.

### Layer 6: Personal-mode adapters (opt-in, off by default)

Logged-out public search endpoints (LinkedIn `jobs-guest` search, JobStreet public search, optionally `python-jobspy`) as used by kame-hunt and AI Job Search.

Guardrails: workspace owner must opt in and acknowledge the site's terms; max frequency every 4 hours; small page caps; never logged in; **automatic disable on any block signal** (HTTP 429/999, auth wall, challenge page), with no retry through evasion. In hosted multi-tenant mode these run with global caps shared across all tenants. If the platform objects, we turn them off.

## 3. Normalization and dedupe

- Canonical schema (`jobs`): source ids, canonical URL, apply URL(s), company (resolved to `companies`), title, normalized title, occupation codes (ESCO/O*NET via classifier), seniority, employment type, work mode, locations (geocoded), remote eligibility (countries/regions/timezones, parsed from text with an LLM when not structured), salary (min/max/currency/period, normalized to USD/month for filtering), skills (extracted + mapped to ESCO skills), description (sanitized HTML + text), posted/expiry dates, language, content hash.
- **Dedupe:** exact (ATS id), then fuzzy: company + normalized title + location + description MinHash/SimHash. Duplicates merge into one job with multiple `job_sources` rows.
- **Repost detection:** same content hash reappearing with a new id → keep history (useful scam/ghost-job signal).
- **Expiry:** re-check apply URL / ATS listing; mark `closed` when gone.

## 4. "Every job on the planet": what that honestly means

- **Role coverage is unlimited.** Tracks accept any occupation: free text + ESCO (multilingual) + O*NET codes, so nurses, welders, chefs, lawyers, and engineers are all first-class. Criteria fields are role-agnostic.
- **Geographic coverage depends on sources.** We keep a `country_source_registry` showing, per country, which sources cover it and how well. The UI tells the user plainly when their country is thinly covered and suggests Layer 4/5 (alerts + clipper) for local boards. New regional adapters follow the `source-adapter` skill.
- **There is no safe or honest "scrape the entire internet" switch.** The practical equivalent is broad direct-employer coverage: more ATS families, public career-page sitemaps and JSON-LD, a growing company directory, approved APIs and feeds, forwarded alerts, and user-session clips. Search engines and Common Crawl help discover employer pages; they are not substitutes for source terms or robots rules.
- **Coverage must be diverse, not merely large.** Report unique employers, countries, direct-employer links, candidate-free links, freshness, and the share contributed by the largest source. A run dominated by one source remains partial coverage even if it returns many rows.

### 4.1 Candidate-free source rule

Discovery cost to Kame and application cost to the candidate are different. A source may require an operator API key and still be free for the candidate. The admission rule is about the candidate:

1. Before enabling an adapter, record whether listing access and application start are `free`, `free_account`, `paid`, or `unknown`, with an official reference and review date.
2. `paid` and `unknown` sources do not run automatically. No source is enabled merely because it returns many jobs.
3. Resolve aggregator redirects safely and prefer an employer domain or known ATS application URL. When a duplicate has both an aggregator route and a direct route, the direct route wins.
4. If the only route requires a paid candidate membership, do not put it in the ready-to-apply queue. Record a rejected-source metric so coverage reports remain honest.
5. Recruitment, placement, training, visa, equipment, or reservation fees inside a posting remain trust-and-safety signals. For overseas Filipino roles, also verify the agency and job order through DMW sources.

## 5. The bypass question

The request was for deep research into making sites believe we are a real human: bypassing security checks, stealth browsers, CAPTCHA solving. **Kame Apply will not build or plan that.** This is the same rule `kame-hunt` already follows (its `CLAUDE.md` rule 3).

What we will not do: fingerprint spoofing / stealth plugins, CAPTCHA-solving services (e.g. CapSolver, which ApplyPilot integrates), residential-proxy rotation, synthetic "human-like" mouse/typing patterns meant to fool detectors, or scraping logged-in pages of platforms whose terms forbid it.

Why, beyond the ethics:

1. **It burns the user's most valuable asset.** LinkedIn/Indeed/JobStreet restrict or ban accounts tied to automation. AIHawk's history shows this. A user's LinkedIn is worth more than any number of bot applications.
2. **It's an arms race that breaks weekly.** Detection vendors (Cloudflare, DataDome, Akamai, hCaptcha) update constantly; a product built on evasion is permanently broken.
3. **It costs money** (proxies, solvers), which conflicts with the free-to-run goal.
4. **Legal exposure** for a multi-tenant service accessing sites against their terms on behalf of many users.
5. **It isn't needed.** The layers above reach most direct-employer jobs, and the extension + live takeover handle the rest *with a real human present*, so there's nothing to bypass.

What we do instead when a site challenges us: the run pauses, the user gets a "Needs you" notification, solves it themselves in the live view or their own browser, and the run resumes from saved progress.

## 6. Politeness and compliance checklist (every adapter)

- [ ] Official API or public endpoint; terms reviewed and recorded in the adapter's docstring.
- [ ] Descriptive `User-Agent` with contact URL; no browser impersonation.
- [ ] Per-host rate limit and concurrency cap (DBOS queue limits); exponential backoff; circuit breaker on repeated errors.
- [ ] Conditional requests / caching; poll frequency proportional to value.
- [ ] `robots.txt` respected for HTML crawling.
- [ ] Attribution + link back to original posting; no republishing outside the workspace.
- [ ] Block signal ⇒ disable + alert, never evade.
