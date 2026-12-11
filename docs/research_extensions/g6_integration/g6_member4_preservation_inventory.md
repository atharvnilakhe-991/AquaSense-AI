# G6 Member 4 Preservation Inventory

1. **AI/ML, Irregular Observations, XAI & Recharge Scripts (Tracked)**: `src/01_dataset_inspection.py` through `src/08_10_stage3_decision_support.py`, including `src/08_8_explainable_ai_shap.py` (TreeSHAP) and `src/08_9_uncertainty_quantification.py`.
2. **Backend Data Adapter (Tracked)**: `app/services/data_adapter.py` (`849` lines), connecting Stage 08.9/XAI/AMDFE CSVs/JSONs into `app/routers/dashboard_api.py`.
3. **Module A Reliability Extension (Untracked, Immutable)**:
   - Scripts: `src/extensions/module_a_reliability/task05_*.py` .. `task12_*.py`, `stage08_9_recovery/recover_stage08_9.py`
   - Outputs: `data/processed/advanced_ml/extensions/module_a_reliability/`
   - Models: `models/extensions/stage08_9_recovery/`
4. **Module B Monitoring Triage Extension (Untracked, Immutable)**:
   - Scripts: `src/extensions/module_b_monitoring/task17_random_baseline.py` .. `task23_robustness_lab.py`
   - Outputs: `data/processed/advanced_ml/extensions/module_b_monitoring/task14_*` .. `task23_robustness_lab/`
5. **Documentation & Reports**: `docs/research_extensions/module_a_*.md`, `docs/research_extensions/module_b_*.md`, `PROJECT_REPORT.md`.
