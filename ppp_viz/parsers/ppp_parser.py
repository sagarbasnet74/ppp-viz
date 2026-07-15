import pandas as pd
import numpy as np
from pathlib import Path
from typing import Union, List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class PPPOutputParser:
    def __init__(self, output_dir: Union[str, Path]):
        self.output_dir = Path(output_dir)
        if not self.output_dir.exists():
            raise FileNotFoundError(f"Output directory not found: {self.output_dir}")
        self._cache: Dict[str, pd.DataFrame] = {}

    def parse_het(self, filename: Optional[str] = None) -> pd.DataFrame:
        if "het" in self._cache:
            return self._cache["het"].copy()
        filepath = self._resolve_file(filename, ".het")
        df = pd.read_csv(filepath, sep="	")
        df.columns = [c.strip() for c in df.columns]
        o_hom_col = "O(HOM)" if "O(HOM)" in df.columns else "O.HOM."
        e_hom_col = "E(HOM)" if "E(HOM)" in df.columns else "E.HOM."
        df["genome_wide_het"] = 1 - (df[o_hom_col] / df["N_SITES"])
        df["expected_het"] = 1 - (df[e_hom_col] / df["N_SITES"])
        df = df.sort_values("F", ascending=False).reset_index(drop=True)
        self._cache["het"] = df
        return df.copy()

    def parse_hwe(self, filename: Optional[str] = None) -> pd.DataFrame:
        if "hwe" in self._cache:
            return self._cache["hwe"].copy()
        filepath = self._resolve_file(filename, ".hwe")
        df = pd.read_csv(filepath, sep="	")
        df.columns = [c.strip() for c in df.columns]
        df["POS"] = df["POS"].astype(int)
        df["P_HWE"] = pd.to_numeric(df["P_HWE"], errors="coerce")
        df["neg_log10_p"] = -np.log10(df["P_HWE"].replace(0, np.nan))
        self._cache["hwe"] = df
        return df.copy()

    def parse_tajima_d(self, filename: Optional[str] = None) -> pd.DataFrame:
        if "tajima_d" in self._cache:
            return self._cache["tajima_d"].copy()
        filepath = self._resolve_file(filename, ".Tajima.D")
        df = pd.read_csv(filepath, sep="	")
        df.columns = [c.strip() for c in df.columns]
        df["TajimaD"] = pd.to_numeric(df["TajimaD"], errors="coerce")
        df = df.dropna(subset=["TajimaD"]).copy()
        df["BIN_MID"] = (df["BIN_START"] + df["BIN_END"]) // 2
        self._cache["tajima_d"] = df
        return df.copy()

    def parse_diversity(self, filename: Optional[str] = None) -> pd.DataFrame:
        if "diversity" in self._cache:
            return self._cache["diversity"].copy()
        filepath = self._resolve_file(filename, ".windowed.pi")
        df = pd.read_csv(filepath, sep="	")
        df.columns = [c.strip() for c in df.columns]
        df["PI"] = pd.to_numeric(df["PI"], errors="coerce")
        df["BIN_MID"] = (df["BIN_START"] + df["BIN_END"]) // 2
        self._cache["diversity"] = df
        return df.copy()

    def parse_fst(self, filename: Optional[str] = None) -> pd.DataFrame:
        if "fst" in self._cache:
            return self._cache["fst"].copy()
        filepath = self._resolve_file(filename, ".weir.fst")
        df = pd.read_csv(filepath, sep="	")
        df.columns = [c.strip() for c in df.columns]
        df["WEIR_AND_COCKERHAM_FST"] = pd.to_numeric(df["WEIR_AND_COCKERHAM_FST"], errors="coerce")
        df = df[df["WEIR_AND_COCKERHAM_FST"] >= 0].copy()
        self._cache["fst"] = df
        return df.copy()

    def _resolve_file(self, filename: Optional[str], suffix: str) -> Path:
        if filename:
            filepath = self.output_dir / filename
        else:
            matches = list(self.output_dir.glob(f"*{suffix}"))
            if len(matches) == 0:
                raise FileNotFoundError(f"No file with suffix '{suffix}' in {self.output_dir}")
            filepath = matches[0]
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        return filepath

    def list_available_files(self) -> List[str]:
        recognized = [".het", ".hwe", ".Tajima.D", ".windowed.pi", ".weir.fst", ".imiss", ".lmiss"]
        found = []
        for suffix in recognized:
            matches = list(self.output_dir.glob(f"*{suffix}"))
            found.extend([m.name for m in matches])
        return sorted(found)

    def get_summary(self) -> Dict:
        return {
            "output_dir": str(self.output_dir),
            "available_files": self.list_available_files(),
            "parsed_datasets": {k: {"rows": len(v), "columns": list(v.columns)} for k, v in self._cache.items()},
        }
