# Computational Supplement for Master Dissertation — Work Centre LR3

This repository contains the deterministic analytical pipeline, temporal reconstruction routines, concurrency audits, and closed-lot scheduling benchmarks developed for manufacturing asset LR3.

---

## 1. Directory Structure and Repository Layout

```text
├── config/
│   └── study.json                    # Operational parameters and sensitivity grids
├── input/                            # Place the company spreadsheets here (not distributed, see Section 4)
│   ├── production_order.xlsx         # Raw transactional order records (2,751 dispatches)
│   ├── ProductDetail.xlsx            # Auxiliary catalogue (144,185 product-attribute records; 50.22% empty values)
│   └── operational_domain_note.md    # Preserved operational note (original: 1. Ponto 8.docx)
├── results/                          # Canonical reference benchmarks and audit ledgers
├── src/
│   ├── __init__.py
│   ├── data_io.py                    # Standard-library OpenXML parsing and I/O
│   ├── temporal.py                   # Half-open interval algebra and timeline partitioning
│   ├── model.py                      # Deterministic sequencing engine and robustness box
│   ├── analysis.py                   # Cohort segregation, audit, and scenario runner
│   ├── figures.py                    # Publication vector graphic generator
│   └── report.py                     # LaTeX macro, table, and narrative generator
├── tests/
│   ├── __init__.py
│   ├── test_core.py                  # 54 unit tests for interval operations and algebra
│   └── test_integration.py           # 14 integration tests for pipeline invariants and ledgers
├── docs/
│   ├── protocol_and_definitions.md   # Methodological rules, definitions, and protocol (v1.0.0)
│   └── independent_reader_check.json # Dual-engine cell verification audit log
├── requirements.txt                  # Runtime dependencies (numpy, matplotlib)
├── run_analysis.py                   # Standalone tabular analysis runner
├── run_pipeline.py                   # Master orchestrator (recomputation, tests, figures, LaTeX)
├── verify_reader.py                  # Independent streaming SAX cell audit verifier
├── classify_hours.py                 # Reproduces the derived whole-hour classification (Table 19) from results/resource_hourly.csv.gz
└── README.md
```

---

## 2. Temporal Precision and Computational Invariants

- **Normalization tolerance:** temporal normalization across discontinuous boundary timestamps applies a strict tolerance of 0.001 seconds (1 millisecond).
- **Internal data representation:** timestamps and elapsed durations are kept in 64-bit integer microseconds to prevent cumulative floating-point drift.
- **Recorded-quantity allocation:** recorded quantities are distributed across clock hours in proportion to the recorded productive-window duration in each hour. Hourly parcels are quantised to 12 decimal places and the cumulative decimal residual is assigned to the final hourly parcel of each order, so the recorded order total is preserved exactly. No integer floor truncation is applied.
- **Input data auditing:** `verify_reader.py` checks all 30,261 worksheet cells of `input/production_order.xlsx` against an independent SAX streaming parser and records the verification timestamp and digest in `docs/independent_reader_check.json`.

---

## 3. Environment Installation

Tabular processing and the automated tests rely on the Python standard library (unittest). Figure rendering requires numpy and matplotlib (both free).

From the project root, with Python 3.11 or later (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the same window and activate again.

---

## 4. How to Run

The raw company spreadsheets are not distributed in the public repository (non-disclosure agreement). To run the full pipeline, place `production_order.xlsx` and `ProductDetail.xlsx` in `input/`.

Run the whole pipeline from the project root:

```powershell
python run_pipeline.py
```

It takes under a minute and prints four stages:

1. Recalculating tabular results from the original Excel workbooks.
2. Executing the automated test suite (68 tests) against the generated results.
3. Rendering the publication figures.
4. Compiling LaTeX macros, tables and the technical narrative.

Everything is written to a new folder (`reexecution/` by default), with four subfolders: `results/` (audit ledgers and tables), `figures/` (PNG and SVG), `latex/` (macros, tables, narrative) and `logs/` (runtime and test report).

The pipeline refuses to write into a folder that already exists, to protect earlier outputs. Use `--output` to choose a new folder for each run:

```powershell
python run_pipeline.py --output reexecution_2026-12-21
```

Other entry points:

- `python run_analysis.py`: tabular analysis only.
- `python verify_reader.py`: independent cell-by-cell check of the raw workbook.
- `python classify_hours.py`: reproduces the derived whole-hour classification from `results/resource_hourly.csv.gz`.
- `python -m unittest discover -s tests`: runs the 68 tests on their own. Set the environment variable `LR3_RESULTS` to the results folder to be checked, so that the integration tests do not skip (PowerShell: `$env:LR3_RESULTS = "reexecution\results"`).

---

## 5. Reproducibility

Re-execution with `python run_pipeline.py` reproduces every file in `results/` byte for byte, except `input_manifest.json`, whose entry for `operational_domain_note.md` records the hash of an earlier revision of that note. No numerical result depends on it.

To check this yourself after a run, compare the SHA-256 hashes (PowerShell, from the project root):

```powershell
$out = "reexecution"   # change to the folder used with --output
Get-ChildItem results -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring((Resolve-Path results).Path.Length + 1)
  $new = Join-Path "$out\results" $rel
  if (Test-Path $new) {
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash $new).Hash) { "DIFF     $rel" }
  } else { "MISSING  $rel" }
}
```

No output means the files are identical.
On Windows, Git may convert line endings to CRLF when cloning (`core.autocrlf=true`), which changes the hashes of text files without changing their content. Clone with `git clone -c core.autocrlf=false <repository-url>` to obtain byte-identical files.

---

## 6. Versions

- `v1.0.0`: state of the analytical engine at thesis submission (commit `ca8c513`).
- Later commits add `classify_hours.py`, which reproduces the corrected whole-hour classification (Table 19), and this README update. The code that produces the thesis results is unchanged.