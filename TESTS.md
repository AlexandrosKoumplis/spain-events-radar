# Verification record — 2026-12-13

PASS: 11 Python unittest fixture tests (no external network; test records only in memory and never exported to production).
PASS: node --check site/app.js and site/sw.js.
PASS: seed SQLite creation and JSON export, 51 rows, 33 Confirmed and 18 Expected, last_success null. 55 source registry rows.
BLOCKED: live Catalunya API request, DNS resolution failure in sandbox. Other source adapters not live tested. All are unverified until deployed.
BLOCKED: Chromium UI smoke test, ERR_BLOCKED_BY_ADMINISTRATOR when navigating to local HTTP, file URI or routed test origin. Cannot claim actual browser visual or interaction verification. Browser smoke test included for unrestricted machine. No screenshot claimed.
NOT TESTED: GitHub workflow, PWA installation, map tiles/clusters online, Telegram delivery, real Ticketmaster key, multi-device sync (not implemented).
