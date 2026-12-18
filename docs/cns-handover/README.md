# Calendar source handover for CNS

## Purpose
Port the supplied job calendar into the CNS application and serve it through CNS. This is a source handover, not a completed CNS integration or permission to change production.

Start with **AGENT_INSTRUCTIONS.md**, then **INTEGRATION_REFERENCE.md**.

## Contents
- `calendar-source/src/`: calendar components, views, styles, domain helpers and editors.
- `calendar-source/server/`: current Express integration, full case pagination and isolated tests.
- `calendar-source/script/build.ts`: existing standalone build reference.
- `calendar-source/`: HTML entry, build/style configuration and a curated dependency manifest.
- `configuration.env.example`: configuration names only, with no credentials.
- `MANIFEST.json`: file hashes, source revision and packaging transformations.
- `SHA256SUMS`: SHA-256 checksums for the delivered files.

## Delivery boundaries
No Git history, live cache, uploaded documents, internal notes, credentials, dependency directories, compiled builds or repository-push scripts are included. Demo-data JSON files have been replaced with empty arrays; retain their structure only as reference.

The source behaviour has not been changed to suit an unknown CNS architecture. The dependency manifest is a small porting reference, not the original application's full dependency tree. There is intentionally no lockfile: reconcile dependencies with CNS and generate its lockfile through its approved package manager. Do not overwrite CNS configuration with the reference configuration.

## Safe verification
From `calendar-source`, run:

```sh
node --test server/case-sync.test.js
node --check server/index.js
node --check server/case-pagination.js
```

These tests use synthetic data and do not start the API or access Zoho. They do not prove CNS integration, authentication, browser behaviour or complete Creator pagination.

**Do not run or import `server/index.js` with production credentials during inspection.** It immediately opens a listener, loads a local cache, starts a source refresh and schedules recurring refreshes. The service exposes upstream mutations.

## Current versus proposed
Implemented: calendar views, filtering, case retrieval, case date updates, manual-entry operations, full CRM pagination, background re-sync status, and file-backed cache protection on failed case imports.

Not implemented: CNS integration, CNS authentication/authorisation, relational persistence/migrations, AWS provisioning, multi-instance sync coordination, or a production cutover.

The existing live Render calendar must remain untouched. No new standalone AWS architecture is mandated by this package; use CNS's established hosting, database, secret management and release processes.
