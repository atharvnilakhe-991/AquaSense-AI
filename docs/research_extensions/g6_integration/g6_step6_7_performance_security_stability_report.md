# G6 Step 6.7 — Performance, Security & Stability Report

- **Performance (Measured `TestClient` + Chrome CDP):**
  - Initial frontend load + auth reload: `1,791 ms`.
  - `/api/v1/health`: `75.54 ms`; `/api/v1/wells`: `372.76 ms`; `/api/v1/groundwater`: `5.29 ms`; `/api/v1/predictions`: `4.77 ms`; `/api/v1/reliability`: `80.23 ms`; `/api/v1/monitoring-priority`: `245.58 ms`.
- **Security:**
  - `/wells/` enforces JWT auth (`401` unauthenticated).
  - SQLi-like `well_id=' OR 1=1--` safely returns `404` (no SQL execution).
  - Invalid `regime` (`400`) and `budget_k=99` (`400`) rejected cleanly without stack trace leakage.
- **Stability:** `0` uncaught JS runtime exceptions across all `11` views; `169/169` unique DOM IDs; `26/26` pytest passing.
