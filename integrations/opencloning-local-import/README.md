# OpenCloning local import API (portable integration patch)

Generic `/local_import/*` API plus frontend inbox polling, developed for the
UGENE "Send to OpenCloning" plugin ([`../ugene-plugin`](../ugene-plugin)) and
the `oc-bridge send-web` command. Submitted upstream as
https://github.com/OpenCloning/OpenCloning/pull/359 (branch
`feat/local-import-api` of https://github.com/firewelly/OpenCloning).

`0001-local-import-api.patch` holds the four commits on top of OpenCloning
`master` commit `c9044a7` (the base of the OpenCloning 3.5.0 package bundled in
the portable build):

1. `feat: add opt-in local import API for local tool integrations` — router
   prefix `/local_import` (`ping`, `import`, `inbox`, `job/{token}.json`,
   `ack/{token}`, `status`), `ENABLE_LOCAL_IMPORT` setting, frontend inbox hook
   and `/?local_import=<token>` seed URL.
2. `fix: preserve per-record topology when parsing multi-record GenBank` —
   `dna_functions.custom_file_parser` no longer forces records after a circular
   record to be circular.
3. `fix: harden local import API and frontend import flow` (review round 1) —
   loopback `Origin` check in an early middleware, read-only job `GET` + explicit
   `ack`, backend HTTP client for all local import requests, inbox paused during
   initial URL loads, bounded retries with alerts, description/primer preserving
   merge, single-worker gunicorn enforcement.
4. `fix: harden local import host checks and retry failed seed imports`
   (review round 2) — loopback `Host` header validation (DNS-rebinding
   protection), `LOCAL_IMPORT_FRONTEND_URL`, seed exclusion cleared when the seed
   import fails.

## Applying and rebuilding the portable runtime

```bash
git clone https://github.com/OpenCloning/OpenCloning.git && cd OpenCloning
git checkout c9044a7
git apply 0001-local-import-api.patch

# Backend: replace the bundled package python files with the patched sources
#   (runtime/python/Lib/site-packages/opencloning) or pip install python/packages/opencloning

# Frontend: production build, then replace UGENE/opencloning/web/frontend
#   (= config/web/frontend in this repository) with build/.
#   The portable build adds the Geneious theme overlay: public/geneious-theme.js
#   plus its <script> tag in index.html (fork branch portable-geneious-theme).
cd js && yarn install
cd apps/opencloning && npx vite build
```

Upstream documentation of the API: `docs/docs/local_import.md` inside the patch.
