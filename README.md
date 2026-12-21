# SolidWorks Automation & Macro Toolkit

Python command-line tools and five independent VBA modules for desktop engineering workflows.

This repository contains open-source MIT software tooling designed to run inside a user's own licensed SolidWorks desktop installation. No proprietary SolidWorks files or CAD binaries are included. The MIT license covers this code only. Use a desktop license appropriate for your intended use, including commercial work.

## Quickstart

Use Windows, Python 3.12 and a running SOLIDWORKS desktop session at the same privilege level. Start in the repository root. Use a dedicated session with saved, resolved models and a fresh output directory. Close the target before property import.

```powershell
python -m pip install -r requirements.txt
python -m sw_toolkit.batch_export models release --formats STEP PDF --dry-run
python -m sw_toolkit.batch_export models/frame.sldasm release --template "{PART_NO}_{REV}_{CONFIG}" --skip-unchanged
python -m sw_toolkit.sheetmetal_dxf models/plate.sldprt release/plate.dxf --options geometry bend_lines
python -m sw_toolkit.bom_extractor models/frame.sldasm release
python -m sw_toolkit.prop_sync export models/plate.sldprt properties.csv
python -m sw_toolkit.prop_sync import models/plate.sldprt examples/sample_props.csv --dry-run
python -m sw_toolkit.prop_sync import models/plate.sldprt examples/sample_props.csv
python -m sw_toolkit.dfm_audit models/plate.sldprt release --allowance 3 --max-kg 1000
```

## Architecture and API map

| Module | Desktop API | Behavior |
|---|---|---|
| sw_connect | GetActiveObject, RevisionNumber, OpenDoc6 | Attach only, generate pywin32 type wrappers, close owned documents. Types 1/2/3 mean part/assembly/drawing. |
| naming | Python format fields | PART_NO falls back to STEM, REV to NA. CONFIG uses Drawing for drawings. Unsafe characters become underscores. |
| batch_export | GetComponents(False), ActivateDoc3, Extension.SaveAs | Parts and assemblies to AP214 STEP, IGES, STL. Drawings to PDF, DWG, DXF. STEP preference restored in finally. |
| sheetmetal_dxf | [IPartDoc.ExportToDWG2](https://help.solidworks.com/2026/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IPartDoc~ExportToDWG2.html) | Single-body flat DXF and adjacent manifest CSV. Blank dimensions mean unknown. |
| bom_extractor | GetModelDoc2, CustomPropertyManager, CreateMassProperty | Parts-only CSV, Excel UTF-8-SIG CSV and Markdown. Groups occurrences by path and referenced configuration. |
| prop_sync | CustomPropertyManager.Get/Add3, Save3 | Raw text values. Empty Config selects document scope. An empty Value writes empty text. Omitted keys remain untouched. |
| dfm_audit | GetPartBox, NeedsRebuild2, GetErrorCode2 | Approximate axis-aligned stock, mm per face, kg mass threshold, top-level feature flags and suppression count. |

Folder mode visits native files recursively in their current configuration. A single assembly input also visits unsuppressed referenced configurations at all levels. Batch dry runs open models and write run.csv and run.json. Existing exports can be overwritten. Within-run name collisions fail the later job. Exit code 1 indicates errors or no applicable jobs. Timestamp skipping compares only the source file with its output. Re-export after dependency or preference changes. Activation, selections and configuration switches can affect session state.

DXF options combine geometry (1), hidden_edges (2), bend_lines (4), sketches (8), merge_coplanar (16), library_features (32), forming_tools (64) and bounding_box (2048). Start with geometry alone for cutting. Check scale, contours, bend settings and layer mapping before release. The first sheet metal feature supplies nominal values where exposed. A reported K-factor may be inactive under another allowance method.

BOM checks PartNo, Revision, Material and Description with configuration overrides. It skips directly excluded and suppressed occurrences. Resolve lightweight components first. Assembly-level cuts, exclusion inheritance and drawing BOM promotion rules can change actual totals. Treat audit results as review prompts. Verify stock against exact geometry.

Import writes a unique adjacent backup CSV before changing text properties. Review the diff first. Keep a model copy for full rollback since the CSV cannot restore property types or remove new keys. Open untrusted CSVs as plain text to avoid spreadsheet formula evaluation.

## VBA setup

In Tools > Macro > New create a separate macro for each module. In the VBA editor remove the empty module, then use File > Import File on one .bas file. For paste, omit the Attribute line. Enable the installed SOLIDWORKS type library under Tools > References. Compile, save and run main with a saved document active.

BatchExport writes all applicable STEP or PDF/DXF formats for the active file using desktop defaults. Drawing release creates PDF and DWG. Flat pattern uses geometry only. Filename autofill expects PartNo_Revision. Stock writes active configuration properties. Review property edits and save manually. Exports use sibling paths and may replace previous outputs.

## Verification scope

```powershell
python -m pytest -v
```

Offline tests use in-memory COM doubles and temporary files. VBA checks are static. Desktop versions 2020–2026 are intended targets. Live COM dispatch, installed type libraries, VBA compilation, export fidelity and version compatibility remain unverified. Validate on copies before production use.

