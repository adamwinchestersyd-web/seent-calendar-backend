# Parallel AWS calendar deployment — proposal

## Approval status

**Proposal only. Implementation is not approved.** The customer approval
question was answered: “No — keep this at proposal stage”.

This document does not authorise source transfer, repository changes, AWS
spending or provisioning, production release, or traffic switching.
Render must remain operational and maintainable throughout any future work.

## Proposed design

Subject to customer approval, host the React frontend and Node/Express API
at one HTTPS origin on AWS Elastic Beanstalk's managed Node.js platform.
Use private RDS PostgreSQL for AWS persistence, with separate staging and
production databases, credentials and environments. Retain file-based
storage for Render through selectable storage adapters; AWS database
failures must never silently fall back to files.

Use restricted GitHub OIDC deployment roles, managed runtime secrets, TLS,
CloudWatch logs and alarms, pull-request checks, and explicit production
approval. Sydney is a proposal, not an approved region. Customer AWS
standards take precedence. Runtime support, networking, availability,
backup retention and an operating-cost estimate require confirmation.

## Findings and limits

- Local development and production delivery wrappers target separate
  repositories. Neither wrapper has been changed or executed.
- The local build emits `dist/index.mjs`; the startup script refers to
  `dist/index.cjs`. Correct this in an isolated AWS release configuration,
  not by changing the live Render release.
- The current server uses a JSON calendar cache and process-local sync
  coordination. Dependencies alone do not establish a working database.
- The live Render release baseline has not been verified.
- Invitation acceptance, effective access and contents of
  `https://github.com/seen-by-dashing/zoho-job-calendar.git` remain unverified.
- No AWS resources, access-control design or costs have been approved.

## Delivery plan after approval

1. Verify customer repository access and contents, the live release
   baseline, AWS standards and the approved scope.
2. Prepare isolated `aws-deploy` delivery from the reviewed baseline.
   Preserve existing remotes and both Render delivery routes. Review newer
   development features separately. Add a customer remote only after
   verification; never overwrite customer commits or force-push.
3. Prepare a curated initial import with clean delivery history and an
   explicit file allow-list. Exclude credentials, cached customer data,
   workspace metadata, internal notes, reports and unrelated deployment
   tooling. Audit source, dependencies, lockfiles, assets, documentation
   and reachable history against agreed naming/content rules; preserve
   required licences and attribution. Obtain initial-import approval before
   pushing. Do not rewrite Render history.
4. Propose `aws-staging` and protected `main` for customer delivery, subject
   to customer conventions. Record source-to-customer release relationships.
   Forward approved Render hotfixes through reviewed AWS pull requests,
   never automatic whole-branch mirroring.
5. Implement reproducible AWS build/startup, file and PostgreSQL adapters,
   and versioned startup migrations. Store records, cache metadata, shared
   sync coordination and migration history durably. Preserve identifiers,
   manual flags, dates and the existing history policy.
6. Serialize migrations with database locks and bounded timeouts; complete
   them before readiness, jobs or customer requests. Fail startup clearly
   with redacted errors. Separate runtime and migration permissions where
   required. Use additive changes for rolling releases; destructive changes
   require separate approval and a verified backup.
7. Reconstruct data through controlled full Zoho imports, reconciling CRM
   and Creator/manual pagination, dates and counts. Incomplete imports must
   retain valid data. Protected snapshot import is a documented fallback
   only when reconstruction is impossible. Separate liveness, readiness and
   initial-loading status.
8. Implement the approved identity/session or customer gateway boundary
   before exposure. Iframe checks and CORS are not authentication. Protect
   webhooks, restrict origins and embedding, and redact sensitive logging.
9. Provision staging and delivery automation only after access and spending
   approval. Use a Zoho sandbox where possible. Otherwise require explicit
   limited-read approval and API allowance, with upstream writes and webhook
   side effects disabled server-side. Do not double production polling.
10. Obtain written staging acceptance before production preparation.
    Deliver customer-owned README, configuration reference, architecture,
    release instructions, migration and backup/restore runbooks, and
    cutover/rollback checklists.

## Acceptance evidence required

No implementation or acceptance evidence is claimed by this proposal.
Future acceptance must cover:

- Both storage modes; first/repeat startup, upgrades, simultaneous starts,
  interrupted migrations, outages, restart persistence and backup restore.
- Shared import coordination, failed imports, retries and complete source
  reconciliation within the agreed date window.
- Calendar views, filters, time zones, deep links and authorised editing
  against the accepted baseline; write tests only in sandbox or on
  explicitly authorised controlled records.
- Access controls, read-only staging, protected webhooks, safe logs and
  continued Render operation.
- Rollback compatibility and an approved immutable release.

## Separate cutover and rollback gate

Leave Render DNS, embedded URL, OAuth callbacks, webhook destination,
credentials and deployment bindings unchanged during preparation.

Only an approved change window may switch the embedded URL and applicable
webhook routing. Beforehand, back up AWS data, finish a controlled refresh
and reconciliation, check monitoring and record integration settings.
Coordinate polling and side effects; verify reads and authorised writes.

If checks fail, restore Render routing, disable AWS writes and side-effecting
jobs, and reconcile Zoho changes from the trial. Prefer application rollback
against compatible schemas. A database restore that could lose newer data
requires explicit approval and tested recovery. Keep Render available for an
agreed observation period; retirement requires separate approval.

## Customer decisions required

- Repository invitation, permissions, contents, visibility, branch names
  and approval/automation capabilities.
- AWS account, region, supported runtime, networking, availability,
  backup retention and budget.
- Hostnames, DNS ownership, Zoho administrator and access-control approach.
- PostgreSQL persistence and startup migrations.
- Sandbox availability or limited-read and controlled-write permissions.
- Source baseline, inclusion of newer features, acceptance owner, change
  window, observation period and rollback authority.

Implementation remains deferred until these approval prerequisites are met.
