# Excel & Dataset Generator (PyQt6)

A modular desktop application built with **PyQt6** and **Pandas** for creating, editing, populating, and exporting structured tabular datasets to **Excel (`.xlsx`)**, **CSV (`.csv`)**, and **PDF (`.pdf`)** formats.

---

## Features

- **Dynamic Table Creation:** Generate custom DataFrames with user-defined row counts and comma-separated column headers.
- **Automated Range & Sequence Injection:** Populate columns quickly using flexible range syntax (`5-15`, `0,10,2`, or single-value counts) with optional string prefixes/tags (e.g., `ID1`, `User1`).
- **Full Column & Row Manipulation:** Add multiple columns at once, rename headers, clear cell values, remove columns, or append extra rows on the fly.
- **Interactive Spreadsheet Preview:** Edit cells directly inside the live `QTableWidget` grid with toggleable row numbering and data-overwrite confirmation prompts.
- **Undo / Redo History:** Multi-step state management (`Ctrl+Z` / `Ctrl+Y` or toolbar buttons) powered by a dedicated history stack.
- **Multi-Format Import & Export:** Load existing `.xlsx`, `.csv`, or tabular `.pdf` files (via `pdfplumber`) and export formatted datasets to Excel, CSV, or landscape A4 PDFs.

---

## Project Structure

```text
excel-dataset-generator/
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── .gitignore               # Ignored cache, venv, and exported files
└── src/
    ├── config.py            # Window dimensions, history limits, and UI defaults
    ├── core/
    │   ├── engine.py        # Pandas DataFrame manipulation backend
    │   └── history.py       # Undo/Redo state stack manager
    ├── io/
    │   └── file_handler.py  # Excel, CSV, and PDF import/export handlers
    ├── ui/
    │   ├── dialogs.py       # Modal dialog for new table initialization
    │   └── main_window.py   # Main PyQt6 window, layout, and signal bindings
    └── utils/
        └── parsers.py       # NumPy range and sequence input parser
