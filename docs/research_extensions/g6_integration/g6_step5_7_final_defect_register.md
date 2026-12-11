# G6 Step 5.7 — Final Defect Register

| ID | Severity | Status | Summary |
| --- | --- | --- | --- |
| `DB-01` | High | Resolved (Accepted Architecture) | `aquasense_dev.db` intentionally empty (`0` rows); persistence verified on disposable DBs. |
| `DB-02` | Medium | Resolved (Step 5.6) | Added `ix_wells_well_id` (`unique=True`), 3 FKs (`ondelete="RESTRICT"`), and `PRAGMA foreign_keys=ON`. |
| `DB-03` | Medium | Resolved (Step 5.6) | Added `alembic==1.20.1`, `alembic.ini`, `migrations/env.py`, and `0001_initial_schema.py`. |
| `LIM-PG-01` | Low / Limitation | Open (Environment) | Live PostgreSQL runtime not tested (`psycopg2-binary` not installed locally; no live PG server). |
| `INFO-01` | Informational | Open (Pre-existing) | `11` pytest deprecation warnings (`9` Starlette/anyio/Pydantic + `2` Alembic `path_separator`). |
