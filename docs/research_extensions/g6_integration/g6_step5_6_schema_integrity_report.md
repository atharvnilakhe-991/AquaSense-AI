# G6 Step 5.6 — Schema & Relational Integrity Report

| Parent Entity | Child Entity | Referenced Column | On Delete | Application Alignment |
| --- | --- | --- | --- | --- |
| `wells` | `groundwater_data` | `wells.id` | `RESTRICT` | Matches `GroundwaterData.well_id` |
| `wells` | `predictions` | `wells.id` | `RESTRICT` | Matches `Prediction.well_id` |
| `wells` | `alerts` | `wells.id` | `RESTRICT` | Matches `Alert.well_id` |

- **Unique Constraint:** `wells.well_id` (`ix_wells_well_id`, `unique=True`) prevents duplicate well identifiers while remaining nullable for legacy compatibility.
- **Duplicate Scientific Observations Preserved:** No unique constraint was placed on `(well_id, observation_date)` in `groundwater_data`, preserving legitimate duplicate `(CSD_ID, DateMsr)` observations.
