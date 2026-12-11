# G6 Step 6.3 — Database Regression Report

- **Production/Dev DB Preservation:** `aquasense_dev.db` (`65,536` B, SHA-256 `2c93bb292171c4b4ec64c74fcf9eac75a922ea9df196701ee2b1334ad83899aa`) remains untouched (`0` rows).
- **Disposable DB Verification (`5/5` tests in `test_database_integration_g6.py`):** Alembic `upgrade head` (`8` tables), non-destructive `downgrade()` (`NotImplementedError`), `wells.well_id` uniqueness (`IntegrityError`), `PRAGMA foreign_keys=ON` orphan rejection (`IntegrityError`), duplicate `(well_id, observation_date)` preservation, `get_db()` rollback on exception, and HTTP `POST`/`GET` CRUD roundtrips.
- **PostgreSQL:** Statically verified; live PostgreSQL server not available locally.
