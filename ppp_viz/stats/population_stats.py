from typing import Dict

class PopulationStatistics:
    def __init__(self, parser):
        self.parser = parser

    def heterozygosity_summary(self) -> Dict:
        try:
            df = self.parser.parse_het()
            return {
                "n_individuals": len(df),
                "mean_het": float(df["genome_wide_het"].mean()),
                "most_inbred": str(df.loc[df["F"].idxmax(), "INDV"]),
            }
        except FileNotFoundError:
            return {"error": "No .het file found"}

    def hwe_summary(self) -> Dict:
        try:
            df = self.parser.parse_hwe()
            return {"n_loci": len(df), "sig_raw_05": int((df["P_HWE"] < 0.05).sum())}
        except FileNotFoundError:
            return {"error": "No .hwe file found"}

    def tajima_summary(self) -> Dict:
        try:
            df = self.parser.parse_tajima_d()
            return {"n_windows": len(df), "mean_tajima_d": float(df["TajimaD"].mean())}
        except FileNotFoundError:
            return {"error": "No .Tajima.D file found"}

    def fst_summary(self) -> Dict:
        try:
            df = self.parser.parse_fst()
            return {"n_snps": len(df), "mean_fst": float(df["WEIR_AND_COCKERHAM_FST"].mean())}
        except FileNotFoundError:
            return {"error": "No .weir.fst file found"}

    def get_full_summary(self) -> Dict:
        return {
            "heterozygosity": self.heterozygosity_summary(),
            "hwe": self.hwe_summary(),
            "tajima_d": self.tajima_summary(),
            "fst": self.fst_summary(),
            "available_files": self.parser.list_available_files(),
        }
