import pandas as pd
import numpy as np
from typing import Union, List, Dict

class MultipleTestingCorrector:
    def __init__(self, pvalues: Union[List, np.ndarray, pd.Series]):
        self.pvalues_raw = np.array(pvalues, dtype=float)
        self.n_tests = len(self.pvalues_raw)
        self._valid_mask = ~np.isnan(self.pvalues_raw)
        self._valid_pvalues = self.pvalues_raw[self._valid_mask]
        self._n_valid = len(self._valid_pvalues)
        self._results: Dict[str, np.ndarray] = {}

    def bonferroni(self, alpha: float = 0.05) -> np.ndarray:
        corrected = np.full(self.n_tests, np.nan)
        corrected[self._valid_mask] = np.minimum(self._valid_pvalues * self._n_valid, 1.0)
        self._results["bonferroni"] = corrected
        return corrected

    def benjamini_hochberg(self, alpha: float = 0.05) -> np.ndarray:
        corrected = np.full(self.n_tests, np.nan)
        sorted_idx = np.argsort(self._valid_pvalues)
        sorted_p = self._valid_pvalues[sorted_idx]
        m = self._n_valid
        bh_corrected = np.empty(m)
        for i in range(m - 1, -1, -1):
            bh_corrected[i] = min(sorted_p[i] * m / (i + 1), bh_corrected[i + 1] if i < m - 1 else 1.0)
        corrected[self._valid_mask] = bh_corrected[np.argsort(sorted_idx)]
        self._results["fdr_bh"] = corrected
        return corrected

    def apply_all(self, alpha: float = 0.05) -> pd.DataFrame:
        self.bonferroni(alpha)
        self.benjamini_hochberg(alpha)
        results = pd.DataFrame({
            "p_raw": self.pvalues_raw,
            "p_bonferroni": self._results["bonferroni"],
            "p_fdr_bh": self._results["fdr_bh"],
        })
        results["sig_bonferroni"] = results["p_bonferroni"] < alpha
        results["sig_fdr_bh"] = results["p_fdr_bh"] < alpha
        return results

    def merge_results(self, df: pd.DataFrame) -> pd.DataFrame:
        results = self.apply_all()
        return pd.concat([df.reset_index(drop=True), results], axis=1)
