# G6 Step 5.1 — Database Architecture & Readiness Audit

**Audit Mode:** Strictly Read-Only  
**Database Architecture Classification:** **Hybrid (Unpopulated SQLite/PostgreSQL SQLAlchemy ORM + CSV/JSON File-Backed Scientific Data Adapter)**

---

## 1. Database Engine & Configuration (`app/database/database.py`)
- **ORM / Query Layer:** `SQLAlchemy==2.0.51` (`declarative_base()`, `sessionmaker(autocommit=False, autoflush=False, bind=engine)`), `psycopg2-binary==2.9.12` for PostgreSQL, built-in `sqlite3` for SQLite.
- **Dual-Mode Connection Logic:**
  - **PostgreSQL (`postgresql+psycopg2://...`):** Activated when all 5 environment variables (`DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`) are set, or a non-SQLite `DATABASE_URL` is provided.
  - **SQLite Fallback (`sqlite:///./aquasense_dev.db`):** Active in `development` mode (`connect_args={"check_same_thread": False}`). In `production` mode (`ENVIRONMENT=production`), SQLite fallback raises `RuntimeError`.
- **Connection Pooling & Lifecycle:** Default SQLAlchemy `create_engine` pool; FastAPI dependency `get_db()` yields a `SessionLocal()` per request and closes it in `finally`.
- **Migrations & Initialization:** No Alembic (`alembic.ini` or migration directory absent). Tables are created via `Base.metadata.create_all(bind=engine)` in `app/main.py:15`.

## 2. Operational Readiness Findings
- **Active Local Database:** `aquasense_dev.db` (`65,536` bytes, SQLite `3.50.4`) exists and is readable, **but all 7 tables contain `0` rows**.
- **Analytical Dashboard Data Access:** All `/api/v1/*` endpoints bypass the relational database completely and read CSV/JSON artifacts via `app/services/data_adapter.py`.
- **Backup / Recovery:** No automated database backup/recovery configuration is present in the repository.
