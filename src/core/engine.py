import numpy as np
import pandas as pd


class BackendEngine:
    @staticmethod
    def create_table(rows: int, col_names: list[str]) -> pd.DataFrame:
        data = {col: [None] * rows for col in col_names}
        return pd.DataFrame(data)

    def inject_array(self, col: str, arr_data: np.ndarray, df: pd.DataFrame, tag: str) -> pd.DataFrame:
        if df is None or not isinstance(df, pd.DataFrame):
            raise ValueError("No dataset was found!")
        updated_df = df.copy()
        num_rows = len(updated_df)
        arr_len = len(arr_data)

        if tag is not None and str(tag).strip() != "":
            arr_data = np.char.add(str(tag), arr_data.astype(str))

        if arr_len == num_rows:
            updated_df[col] = arr_data
        elif arr_len < num_rows:
            padded = np.full(num_rows, "", dtype=object)
            padded[:arr_len] = arr_data
            updated_df[col] = padded
        else:
            updated_df[col] = arr_data[:num_rows]
        return updated_df

    def add_column(self, df: pd.DataFrame, col: str) -> pd.DataFrame:
        if df is None:
            raise ValueError("No Data Frame was found!")
        cols = [name.strip() for name in col.split(",") if name.strip()]
        updated_df = df.copy()
        for c in cols:
            if c in updated_df.columns:
                raise ValueError(f"The column '{c}' is already present")
            updated_df[c] = None
        return updated_df

    def remove_column(self, df: pd.DataFrame, col: str) -> pd.DataFrame:
        if df is None:
            raise ValueError("No dataset was found!")
        if col not in df.columns:
            raise ValueError(f"{col} was not found")
        return df.drop(columns=col)

    def clear_column(self, df: pd.DataFrame, col: str) -> pd.DataFrame:
        if df is None:
            raise ValueError("No dataset was found!")
        updated_df = df.copy()
        updated_df[col] = None
        return updated_df

    def rename_column(self, df: pd.DataFrame, old_col: str, new_col: str) -> pd.DataFrame:
        if df is None:
            raise ValueError("No dataset was found!")
        if old_col not in df.columns:
            raise ValueError(f"{old_col} was not found")
        if new_col in df.columns:
            raise ValueError(f"{new_col} is already present in the data frame")
        return df.rename(columns={old_col: new_col})

    def add_row(self, df: pd.DataFrame, rows: int) -> pd.DataFrame:
        if df is None:
            raise ValueError("No dataset was found!")
        new_rows = pd.DataFrame(None, index=range(rows), columns=df.columns)
        return pd.concat([df, new_rows], ignore_index=True)