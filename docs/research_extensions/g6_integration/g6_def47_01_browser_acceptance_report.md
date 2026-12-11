# AquaSense AI — G6 DEF-47-01 Browser Acceptance Report

**Browser Engine:** Headless Google Chrome (`Chrome/158.0.8127.108`) via CDP  
**Target `index.html` SHA-256:** `301cd4bd4717445ca5948ef2eaf4836967a7e7ccf7634191896890e5be3ab73e`  
**Verdict:** **PASS**

---

## 1. Functional & Responsive Test Matrix

| Test | Expected Result | Observed Result | Verdict |
| --- | --- | --- | --- |
| Open Data Explorer (`1536×900` Dark) | Modal opens, renders records | `modalVisible: true`, `20` rows rendered (`Showing 20 of 3,844 Records (Page 1)`), `overflowX: false` | **PASS** |
| Search/Filter (`08N 20W 06 AAA`) | Matching record displayed | `1` row rendered (`OBS-001`, `Showing 1 of 3,844 Records (Page 1)`) | **PASS** |
| Empty Search (`NONEXISTENT_99999`) | Empty state displayed | `0` rows rendered (`Showing 0 of 3,844 Records (Page 1)`) | **PASS** |
| Export CSV (`handleExplorerExport`) | CSV download triggered | `triggered: true`, `download: aquasense_phelps_groundwater_observations.csv` | **PASS** |
| Light Theme (`1280×800`) | Readable modal, `0` overflow | `theme: light`, `modalBox: 1152×720`, `overflowX: false` | **PASS** |
| Mobile Layout (`375×812`) | Fits viewport, usable controls/table | `modalFitsViewport: true`, `overflowX: false` | **PASS** |
| Close & Reopen | Closes cleanly, no duplicate rows | `closedOk: true`, `reopenRows: 20` | **PASS** |
| DOM IDs & JS Errors | `0` duplicate IDs, `0` JS errors | `169/169` unique IDs, `runtimeExceptions: []`, `node --check` exit `0` | **PASS** |

---

## 2. Evidence Files & Checksums (`evidence_def47_01/`)

| Artifact | Size (Bytes) | SHA-256 |
| --- | --- | --- |
| `def47_01_cdp_results.json` | `2,153` | `3cc67312cbeaf58eb3406e31b847b90f5f7e81f35a2f92f0876a5d0675383bb` |
| `def47_01_explorer_dark_1536.png` | `223,648` | `3b7d969712cadb01ec4b802a81eb2f086b8d36d99fb78c06ae237a47a005365e` |
| `def47_01_explorer_light_1280.png` | `171,001` | `0b1b8404a2313c3e7135942580a930fc9eba123d500345a8a98541bee485a793` |
| `def47_01_explorer_filtered.png` | `138,676` | `d4dffd958c5d15e1e585c7a2b43b40f606ace8648453ab7c1dba9871a93b1730` |
| `def47_01_explorer_export.png` | `223,652` | `ab91b81398f89143981c8a1a682fd556d69f44bc45f27111a76973251ca890aa` |
| `def47_01_explorer_mobile_375.png` | `69,733` | `e7d3b1d458adcbd0f69c81aac4f927052ba7683fed2498f8efb991ba4e212bf` |
