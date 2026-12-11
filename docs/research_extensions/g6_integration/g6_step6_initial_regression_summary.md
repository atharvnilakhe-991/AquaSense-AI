# G6 Step 6 — Initial Regression Summary

**Verdict:** **PASS WITH LIMITATIONS** *(Read-only Step 6.1–6.7 audit complete; `0` new regressions found; awaiting reviewer approval before Step 6.8 or Step 7).*

- **Backend & Database:** `26/26` pytest passed (`8.30s`), `14/14` GET endpoints verified, `aquasense_dev.db` (`65,536` B) preserved untouched.
- **Frontend & E2E:** All `11` views/features (`Home`, `Dashboard`, `Groundwater Map`, `Prediction Analysis`, `Recharge Analysis`, `Risk Assessment`, `AMDFE`, `XAI`, `Data Explorer`, `Reliability`, `Monitoring Priority`, `GIS Priority Overlay`) passed in live Chrome (`1,791 ms` initial load, `0` JS errors, `169/169` unique DOM IDs, `overflowX: false` at `1536×900`, `1280×800`, `375×812`).
- **Remaining Limitations:** Live PostgreSQL runtime not tested (`NOT TESTED`); pre-existing CartoDB tile API-key watermark and `11` pytest deprecation warnings.
