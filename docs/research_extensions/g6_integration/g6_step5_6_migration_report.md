# G6 Step 5.6 — Alembic Migration Report

- **Tooling:** `alembic==1.20.1` (`alembic.ini`, `migrations/env.py`, `migrations/script.py.mako`, `migrations/versions/0001_initial_schema.py`).
- **SQLite Compatibility:** `render_as_batch=True` enabled when URL starts with `sqlite`.
- **Disposable DB Verification:** `command.upgrade(cfg, "head")` created all 7 application tables + `alembic_version`, `ix_wells_well_id` (`unique=1`), and all 3 foreign keys (`groundwater_data`, `predictions`, `alerts` -> `wells.id`).
- **Non-Destructive Downgrade:** `downgrade()` raises `NotImplementedError` to prevent accidental table/data loss.
- **Original `aquasense_dev.db`:** Untouched (`65,536` B, SHA-256 `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa`).
