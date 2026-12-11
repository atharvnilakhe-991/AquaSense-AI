# G6 Step 6 — Initial Defect Register

**Newly Discovered Regressions:** **0**

| ID | Classification | Severity | Summary |
| --- | --- | --- | --- |
| `LIM-PG-01` | Environment Limitation | Low | Live PostgreSQL runtime not tested (`psycopg2-binary` absent locally; no live PG server). |
| `LIM-CARTO-01` | Pre-existing Limitation | Informational | CartoDB Voyager external basemap tile URL returns upstream API-key watermark in headless Chrome. |
| `LIM-WARN-01` | Pre-existing Limitation | Informational | `11` pytest deprecation warnings (`9` Starlette/anyio/Pydantic + `2` Alembic `path_separator`). |
