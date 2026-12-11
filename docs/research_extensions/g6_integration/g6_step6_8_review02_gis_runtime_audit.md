# G6 Step 6.8 — Review 02: GIS Runtime Verification

**Project:** AquaSense AI  
**Phase:** G6 Step 6.8 — Outstanding Evidence Check (Strictly Read-Only)  
**Status:** **NOT TESTED** (Chrome DevTools MCP unavailable)

---

## 1. Environment Blocker

The `browser` subagent could not connect to Chrome via `chrome_devtools` MCP server:

- **Error:** `Could not find DevToolsActivePort for chrome at C:\Users\athar\AppData\Local\Google\Chrome\User Data\DevToolsActivePort` (`ENOENT`).

---

## 2. Check Statuses

| Check | Expected | Observed | Status |
| :--- | :--- | :--- | :--- |
| Original groundwater risk markers | 170 | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| K16 priority pins | 16 | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| K32 priority pins | 32 | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| K48 priority pins | 48 | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| Priority-to-map well joins | Match `CSD_ID` | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| Priority popup contents | Rank, score, staleness, prior obs | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
| Budget switching & overlay toggle | Dynamic update & layer independence | Not observed (`DevToolsActivePort` ENOENT) | **NOT TESTED** |
