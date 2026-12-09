import numpy as np
import pandas as pd
import pdfplumber
from PyQt6.QtCore import QMarginsF
from PyQt6.QtGui import QPdfWriter, QPageLayout, QPageSize, QTextDocument


def export_to_pdf(df: pd.DataFrame, file_path: str):
    writer = QPdfWriter(file_path)
    page_layout = QPageLayout(
        QPageSize(QPageSize.PageSizeId.A4),
        QPageLayout.Orientation.Landscape,
        QMarginsF(10, 10, 10, 10)
    )
    writer.setPageLayout(page_layout)
    cleaned_df = df.replace(r"^\s*$", np.nan, regex=True)
    pdf_df = cleaned_df.dropna(how="all").reset_index(drop=True)

    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 10px; }}
            h2 {{ text-align: center; color: #333; }}
            table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
            th, td {{ border: 1px solid #666; text-align: left; padding: 6px; font-size: 10pt; }}
            th {{ background-color: #e0e0e0; font-weight: bold; }}
        </style>
    </head>
    <body>
        <h2>Dataset Export</h2>
        {pdf_df.fillna("").to_html(index=False)}
    </body>
    </html>
    """
    doc = QTextDocument()
    doc.setHtml(html_content)
    doc.print(writer)


def save_dataset(df: pd.DataFrame, file_path: str) -> str:
    if file_path.endswith(".xlsx"):
        df.to_excel(file_path, index=False)
    elif file_path.endswith(".csv"):
        df.to_csv(file_path, index=False)
    elif file_path.endswith(".pdf"):
        export_to_pdf(df, file_path)
    else:
        file_path += ".csv"
        df.to_csv(file_path, index=False)
    return file_path


def load_dataset(file_path: str) -> pd.DataFrame:
    if file_path.endswith(".xlsx"):
        return pd.read_excel(file_path)
    elif file_path.endswith(".csv"):
        return pd.read_csv(file_path)
    elif file_path.endswith(".pdf"):
        with pdfplumber.open(file_path) as pdf:
            first_page = pdf.pages[0]
            table = first_page.extract_tables()
        if table and len(table[0]) > 0:
            raw_table = table[0]
            header = raw_table[0]
            data = raw_table[1:]
            if isinstance(header, str):
                header = [header]
            elif not isinstance(header, (list, tuple)):
                header = list(header)
            return pd.DataFrame(data, columns=header)
        else:
            raise ValueError("No tabular data can be found in the PDF!")
    raise ValueError("Unsupported file format!")