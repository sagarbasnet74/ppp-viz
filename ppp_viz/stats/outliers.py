import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict

class OutlierDetector:
    def __init__(self, df: pd.DataFrame, value_col: str):
        self.df = df.copy()
        self.value_col = value_col
        self.values = pd.to_numeric(df[value_col], errors="coerce")
        self._valid_mask = ~self.values.isna()
        self._valid_values = self.values[self._valid_mask].values

    def zscore_outliers(self, threshold: float = 2.5, direction: str = "both") -> pd.DataFrame:
        zscores = np.full(len(self.df), np.nan)
        zscores[self._valid_mask] = stats.zscore(self._valid_values)
        self.df["zscore"] = zscores
        if direction == "both":
            outlier_mask = np.abs(zscores) > threshold
        elif direction == "positive":
            outlier_mask = zscores > threshold
        else:
            outlier_mask = zscores < -threshold
        self.df["is_outlier_zscore"] = outlier_mask
        return self.df.copy()

    def get_summary(self) -> Dict:
        return {
            "statistic": self.value_col,
            "total_loci": len(self.df),
            "valid_loci": self._valid_mask.sum(),
            "mean": float(np.mean(self._valid_values)),
        }
