import pandas as pd
from src.config import MAX_UNDO_HISTORY


class HistoryManager:
    def __init__(self, max_history: int = MAX_UNDO_HISTORY):
        self.undo_stack: list[pd.DataFrame] = []
        self.redo_stack: list[pd.DataFrame] = []
        self.max_history = max_history

    def save_state(self, df: pd.DataFrame | None):
        if df is not None:
            self.undo_stack.append(df.copy())
            if len(self.undo_stack) > self.max_history:
                self.undo_stack.pop(0)
            self.redo_stack.clear()

    def undo(self, current_df: pd.DataFrame | None) -> pd.DataFrame:
        if not self.undo_stack:
            raise ValueError("No Data found for operation!")
        if current_df is not None:
            self.redo_stack.append(current_df.copy())
        return self.undo_stack.pop()

    def redo(self, current_df: pd.DataFrame | None) -> pd.DataFrame:
        if not self.redo_stack:
            raise ValueError("No Data found for operation!")
        if current_df is not None:
            self.undo_stack.append(current_df.copy())
        return self.redo_stack.pop()