#!/usr/bin/env bash
# Local validation only. Never push repositories or run database migrations here.
# AWS implementation and infrastructure remain subject to customer approval.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "Checking application syntax..."
node --check server/index.js
node --check server/case-pagination.js

echo "Running isolated calendar sync checks..."
node --test server/case-sync.test.js

echo "Post-merge checks complete. No deployments or database changes performed."
