# Instructions for the CNS integration agent

## Mission and non-negotiable boundaries
Integrate the supplied job calendar into CNS and serve it as part of CNS. Preserve the existing calendar functions, use CNS conventions, and avoid creating a separate application or deployment unless the owner explicitly requests one.

The live calendar on Render must remain available throughout. Do not push to its repositories, replace remotes, change its deployment bindings, rotate shared credentials, redirect webhooks, alter its embedded URL, or enable duplicate production jobs. Customer acceptance and explicit approval are required before any production switch.

The receiving CNS repository was not available during packaging. Paths below are recommendations, not claims about its structure. Do not assume a framework, database engine, authentication provider, tenant model or deployment platform.

## 1. Inspect CNS before editing
Read CNS project instructions, package manager/lockfile, frontend routes, API patterns, session/permissions model, tenant scoping, database/migrations, scheduled jobs, secret storage, logging and deployment setup.

Confirm the desired navigation location, calendar audience, Zoho organisation/account, credential owner, write permissions and whether CNS must still embed within Zoho. Identify the authoritative data store and how CNS applies migrations. Surface conflicts or missing decisions before implementing.

Work on an isolated integration branch and submit a reviewed pull request. Do not overwrite CNS's package manifest, root application, router, CSS or database configuration with the standalone reference.

## 2. Frontend integration
Start with `src/App.jsx`, `src/components/Calendar.jsx`, `src/views/`, `src/filters/`, `src/app/ui/` and `src/app/utils/`. Mount a calendar feature page within the CNS layout, for example `/calendar/jobs`, after checking for conflicts.

- Reuse CNS navigation, session and error boundaries.
- Remove the current top-level-window rejection only as part of replacing it with CNS access controls. That iframe check is not authentication.
- Mount Calendar with its toast provider and renderer, or adapt them to CNS notifications.
- Replace the three duplicated API-base selections in Calendar with CNS's shared API client. Update `src/hooks/useCases.ts` too if used; it defaults to a localhost URL.
- Prefer same-origin requests. Route the calendar API under a dedicated namespace, such as `/api/job-calendar`, and update every request consistently.
- Preserve date-only values and existing start/end semantics. Test single-day and multi-day jobs and the customer's business timezone; do not infer it from the developer's timezone.
- Scope global calendar CSS to avoid leaking into CNS. Check existing CSS variables, overlays and stacking behaviour.
- Reconcile hard-coded organisation IDs/CRM deep links in the link configuration, editors, day view and server using approved runtime configuration.
- The standalone HTML loads a Zoho SDK. Establish whether CNS needs it; do not copy third-party scripts or the standalone HTML entry blindly.
- Preserve full re-sync progress, disabled state, count reporting, history exclusions, warnings and retention of displayed data on failure.

## 3. Backend integration
Refactor `server/index.js` into CNS services and a router. Importing the current file is unsafe because it calls `listen`, starts cron jobs and performs an initial source refresh.

- Use CNS's existing HTTP server and middleware. Do not start a second port, duplicate body parsers globally, mount a root SPA fallback, or replace the CNS health endpoint.
- Separate Zoho client/token management, mapping, persistence, sync coordinator, routes and lifecycle hooks.
- Keep credentials server-side. Use CNS secret management; the example file lists keys, not values.
- Protect reads and mutations through CNS authentication and explicit permissions. Isolate organisations/tenants where applicable and prevent cross-tenant credential or cache reuse.
- Add the appropriate CSRF protection for cookie-based sessions, input validation, rate limits and safe error responses.
- Treat webhook authentication separately: validate the configured secret, reject malformed payloads and avoid logging raw payloads or tokens.
- `/oauth/callback` is only a placeholder response, not a working onboarding flow. Do not claim it implements OAuth authorisation.
- `updateProjectsTask` is a logging stub, not working Zoho Projects synchronisation. Do not advertise Projects write-back or expand it without separate scope.

## 4. Storage and migrations
Zoho CRM and Creator are the current source systems. `data/cases.json` is a local cache, not a supplied production database, and it is deliberately absent.

Use CNS's established persistence layer rather than imposing the earlier standalone-hosting proposal. Define calendar-record, sync-state and coordination storage as needed, preserving source IDs and the `creator_` manual-entry prefix.

If CNS needs schema changes, provide versioned migrations integrated into its existing startup/release procedure before calendar readiness. If startup migrations are required, serialize them, record applied versions and fail safely before serving calendar requests. Do not introduce destructive migrations or automatic schema push commands.

Preserve complete-snapshot publication: failed imports and failed writes must not replace a valid previous cache. Use transactions and shared locking/status for multiple processes. The existing in-memory status and locks are only suitable for one process.

Do not use ephemeral instance files as durable multi-instance storage. Preserve the current 365-day history retention and 90-day initial response window unless explicitly changed.

## 5. Zoho import and write behaviour
Keep CRM continuation-token pagination, record deduplication, explicit errors for incomplete imports and the 100,000-record API ceiling. Keep warnings and cached manual entries if Creator cannot be read.

Known integration gaps to resolve or flag before claiming a complete import:
- Creator currently reads one report response without paginating. The CRM pagination test suite does not cover complete manual-entry retrieval.
- Creator updates conditionally send truthy fields, so clearing an existing field is not represented correctly.
- Some browser write paths do not check HTTP success before continuing. Validate the response before showing success or updating state.
- The webhook Projects operation is a stub and raw request logging must be removed/redacted before exposure.

Preserve the existing CRM field mappings and confirm customer-specific API names against the target organisation. Do not change business semantics while porting.

## 6. Background processing and safe coexistence
Move the ten-minute refresh into CNS's worker/scheduler lifecycle. Ensure only one worker imports each organisation at a time, including during rolling deployments, and that all API instances share sync progress.

Default integration testing to synthetic data or a Zoho sandbox. If production reads are necessary, obtain explicit approval and impose a reasonable API budget. Disable all upstream writes and webhook side effects server-side until controlled tests are approved.

Do not assume UI hiding is enough to disable mutations. Do not register or redirect production webhooks or turn on duplicate recurring production syncs during staging.

## 7. Verification and acceptance
Run the included isolated tests, then CNS's build/type/lint/test checks. Add integration coverage for:

1. CNS navigation, direct route loads and authorised versus unauthorised access.
2. Tenant/organisation isolation where applicable.
3. Day/week/month views, filters, date navigation, long jobs and timezones.
4. Full CRM and manual-entry pagination and reconciliation against approved sources.
5. Re-sync start/status/completion, duplicate requests, failures and preserved data.
6. Manual create/edit/delete and CRM date edits, including upstream failures and clearing values.
7. Webhook validation and disabled staging side effects.
8. Restart persistence, multi-instance coordination, migrations and rollback compatibility.
9. No changes to the live Render calendar or its integration routing.

Use controlled browser tests for the changed authenticated and data-mutating flows. Never use arbitrary live customer records for testing.

## 8. Delivery and handover
Deliver a CNS pull request containing the feature, migrations if needed, tests, configuration documentation and rollback instructions. Document remaining limitations rather than silently skipping them.

Include source reconciliation evidence, permission mapping, job ownership, deployment steps, required configuration names, and a list of changes needed at cutover. Do not include credentials in documentation.

Stop before production cutover. On later explicit approval, coordinate the embedded URL, webhook routing and background jobs, retain Render as a fallback, and reconcile any upstream writes before rolling back. Do not decommission the existing service without separate approval.

## Suggested first agent message
"I will inspect CNS and integrate the supplied calendar as a CNS feature, preserving the existing production calendar. I will first confirm routing, permissions, persistence and worker ownership, then implement on an isolated branch and provide a tested pull request. I will not change live integration routing or deploy to production without explicit approval."
