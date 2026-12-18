# Calendar integration reference

## Entry points
| Source | Purpose |
|---|---|
| `src/App.jsx` | Calendar plus toast context |
| `src/components/Calendar.jsx` | Fetching, sync polling, filters, navigation and editor integration |
| `src/views/` | Day, week and month layouts |
| `src/app/utils/` | Dates, segmentation, editors and toast helpers |
| `src/domain/` | Event types, filters, colours and link helpers |
| `server/index.js` | Existing standalone API, Zoho clients, cache and scheduler |
| `server/case-pagination.js` | CRM v8 complete pagination helper |
| `server/case-sync.test.js` | Ten synthetic pagination and cache-protection checks |

## Current routes
These are existing root paths. Mount an equivalent feature router under CNS's chosen namespace and update the client rather than copying the root namespace unreviewed.

| Method | Current path | Behaviour |
|---|---|---|
| GET | `/api/cases` | Cached events; default 90-day history plus future events |
| GET | `/api/cases?from=YYYY-MM-DD` | Older history from the requested date |
| GET | `/api/cases?from=all` | Entire retained cache; not unlimited historical retrieval |
| POST | `/api/cases/refresh?async=1` | Start/join an import and return status with HTTP 202 |
| POST | `/api/cases/refresh` | Legacy blocking import response |
| GET | `/api/cases/refresh/status` | Current shared-in-process status; currently not durable or per-user |
| PATCH | `/api/cases/:id` | Update CRM case install dates |
| POST | `/api/manual-entry` | Create a Creator manual entry |
| PATCH | `/api/manual-entry/:id` | Update a Creator manual entry |
| DELETE | `/api/manual-entry/:id` | Delete a Creator manual entry |
| GET | `/api/lists/users` | CRM users for editor options |
| GET | `/api/lists/service-agents` | Installer options |
| POST | `/api/webhook/crm-case-updated` | Secret-protected webhook and refresh trigger |
| GET | `/healthz` | Standalone liveness only, not dependency readiness |
| GET | `/oauth/callback` | Placeholder, not an operational OAuth flow |

Inspect the actual handler and caller together for request/response shapes. Do not derive a new contract solely from this summary.

## Event fields
Current events use `id`, `title`, `start`, `end`, `startTime`, `state`, `wipManager`, `installer`, `caseOwner`, `pmNotes`, `caseUrl`, `created_time`, `modified_time` and `isManual`.

CRM cases use source IDs; manual entries use `creator_<ID>`. Dates are mapped from install date/end date with due/created-date fallbacks; verify current code before changing inclusive/exclusive day handling.

Sync completion reports `ok`, `count`, `casesFetched`, `casesIncluded`, `excludedByHistory`, `lastUpdated` and `warnings`. Status also exposes `state`, `fetched`, `pages` and `startedAt`; states are `idle`, `running`, `complete` and `failed`.

The importer reads all accessible CRM cases before applying the 365-day calendar history filter. It cannot retrieve records the configured Zoho identity lacks permission to read.

## Configuration
Set values through CNS secret/configuration tooling; none are included.

| Key | Purpose |
|---|---|
| `ZOHO_CLIENT_ID`, `ZOHO_CLIENT_SECRET`, `ZOHO_REFRESH_TOKEN` | Server-side OAuth access |
| `ZOHO_ACCOUNTS_HOST`, `ZOHO_DOMAIN` | Approved Zoho data-centre endpoints; confirm Creator endpoint separately |
| `ZOHO_ORG_ID` | CRM organisation and deep links |
| `ZOHO_WEBHOOK_SECRET` | Webhook verification |
| `CREATOR_APP_OWNER`, `CREATOR_APP_NAME`, `CREATOR_FORM_NAME`, `CREATOR_REPORT_NAME` | Creator source configuration |
| `TZ` | Agreed server business timezone |
| `FRONTEND_ORIGIN` | Standalone CORS configuration; replace with CNS policy |
| `VITE_API_URL` | Existing public API base; replace with shared CNS client configuration |
| `PORT`, `NODE_ENV` | Standalone runtime controls; CNS should own these |
| `ZOHO_REDIRECT_URI` | Currently read; placeholder callback does not implement onboarding |
| `ZOHO_PORTAL_ID`, `ZOHO_DEFAULT_PROJECT_ID` | Currently declared; Projects sync remains a stub |

Never expose server credentials through frontend-prefixed variables. A host database connection should follow CNS naming and secret conventions; this source has no working database migration setup.

## Dependency/build notes
The delivered manifest retains only packages used by the source or its standalone build tooling. CNS should reuse compatible existing versions, not blindly install a second React or Express stack.

Standalone build output is `dist-v2/` for frontend assets and `dist/index.mjs` for the server. The original project package commands and TypeScript include paths contain stale standalone references. The export supplies corrected reference scripts and source include paths; these are not a substitute for CNS's build.

The source build helper invokes version-pinned tools via npx. For CNS, use its locked local tools and CI commands. Do not copy root Vite proxy settings, SPA catch-all routing or static-serving configuration over the host application.

## Known operational limitations
Current storage and import status are process-local/file-backed. Startup opens a listener before cache readiness. There is no application-level user authentication. CORS is broad, the iframe guard is not an authorisation mechanism, and live-data logs need review. These must be handled during integration rather than treating the standalone server as a safe mountable module.
