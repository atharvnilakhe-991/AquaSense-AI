# G6 Step 5.2 — Database Schema & Data Integrity Audit

**Audit Mode:** Strictly Read-Only (`sqlite3` URI `mode=ro` on `aquasense_dev.db` + `pandas` read-only inspection of CSV sources)

---

## 1. Relational Database Schema (`aquasense_dev.db`, SQLite `3.50.4`, `65,536` B)

| Table | Columns | Primary Key | Foreign Keys | Indexes / Unique | Row Count |
| --- | --- | --- | --- | --- | --- |
| `users` | `id`, `name`, `email`, `password`, `role` | `id` | None (`[]`) | `ix_users_id`, `ix_users_email` (UNIQUE) | `0` |
| `wells` | `id`, `well_id` (`VARCHAR(50)`, nullable), `latitude`, `longitude` | `id` | None (`[]`) | `ix_wells_id` | `0` |
| `groundwater_data` | `id`, `well_id` (`INTEGER`), `observation_date` (`DATE`), `groundwater_level`, `latitude`, `longitude` | `id` | None (`[]`) | `ix_groundwater_data_id` | `0` |
| `weather_data` | `id`, `observation_date`, `latitude`, `longitude`, `temperature`, `precipitation`, `humidity`, `solar_radiation` | `id` | None (`[]`) | `ix_weather_data_id` | `0` |
| `predictions` | `id`, `well_id` (`INTEGER`), `prediction_date`, `predicted_groundwater`, `recharge_estimate`, `risk_level`, `model_name` | `id` | None (`[]`) | `ix_predictions_id` | `0` |
| `spatial_data` | `id`, `dataset_name`, `dataset_type`, `acquisition_date`, `file_path`, `latitude`, `longitude`, `description` | `id` | None (`[]`) | `ix_spatial_data_id` | `0` |
| `alerts` | `id`, `well_id` (`INTEGER`), `alert_type`, `message`, `severity`, `status`, `created_at` | `id` | None (`[]`) | `ix_alerts_id` | `0` |

- **Schema Integrity Gaps:** Zero foreign-key constraints (`well_id` in `groundwater_data`, `predictions`, and `alerts` is unlinked `INTEGER`); `wells.well_id` is nullable and lacks a `UNIQUE` constraint.

---

## 2. File-Based Scientific Data Sources (`data/processed/advanced_ml/`)

| Source CSV | Exists | Size (Bytes) | Rows | SHA-256 |
| --- | --- | --- | --- | --- |
| `groundwater_irregular_observation_features.csv` | Yes | `1,345,323` | `3,844` | `28bc536231feb385a9921cf074981d1909542d612a961757e55807261d8d7e20` |
| `task20_full_rankings.csv` | Yes | `288,438` | `2,907` | `03f96bdc6f0e23c0a1f37763c3a0b89da424a531a2539d2439eed764cf8435a4` |
| `task20_priority_selections.csv` | Yes | `128,346` | `1,728` | `3b58c29cb0e1f023158460d7b0b5a3d4cf3d3e2e5964c1b4a63cf4a31af3de77` |
| `task22_overall_budget_summary.csv` | Yes | `1,274` | `9` | `617d5c393ec9d01a64e1488d6044a3d132b4539709836e5b10b519381debdad4` |
| `task22_regimewise_budget_summary.csv` | Yes | `3,926` | `27` | `a4b9b067c4157124d634214a69fd31e5d91a93ec821f51080147be779c643324` |
| `task19_interval_feasibility_audit.csv` | Yes | `8,502` | `18` | `31be31cef313dd096645c2585f1b6dab7f624c7a12347d861050cd6ca921017b` |
