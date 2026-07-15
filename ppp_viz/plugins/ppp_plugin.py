"""PPP Plugin Integration."""

from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class PPPVizPlugin:
    """Plugin for PopGen Pipeline Platform (PPP)."""

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.auto_launch = self.config.get("auto-launch", False)
        self.port = self.config.get("port", 8050)

    def generate_report(self, output_dir: str, report_path: str = None) -> str:
        from ppp_viz.parsers import PPPOutputParser
        from ppp_viz.stats import PopulationStatistics

        if report_path is None:
            report_path = str(Path(output_dir) / "ppp_viz_report.html")

        parser = PPPOutputParser(output_dir)
        stats = PopulationStatistics(parser)
        summary = stats.get_full_summary()

        n_ind = summary["heterozygosity"].get("n_individuals", "N/A")
        n_hwe = summary["hwe"].get("n_loci", "N/A")
        n_taj = summary["tajima_d"].get("n_windows", "N/A")
        n_fst = summary["fst"].get("n_snps", "N/A")
        files_list = "\n".join(f"<li>{f}</li>" for f in summary["available_files"])
        mean_het = summary["heterozygosity"].get("mean_het", 0)
        most_inbred = summary["heterozygosity"].get("most_inbred", "N/A")
        mean_taj = summary["tajima_d"].get("mean_tajima_d", 0)
        n_pos = summary["tajima_d"].get("n_positive", "N/A")
        mean_fst = summary["fst"].get("mean_fst", 0)
        n_high = summary["fst"].get("n_fst_gt_05", "N/A")

        lines = [
            "<style>", "body { font-family: Arial; margin: 40px; background: #1a1a2e; color: #eee; }",
            "h1 { color: #4ecdc4; }", "h2 { color: #ff6b6b; border-bottom: 2px solid #ff6b6b; padding-bottom: 10px; }",
            ".card { background: #16213e; padding: 20px; margin: 20px 0; border-radius: 10px; }",
            ".metric { display: inline-block; margin: 10px 20px; }",
            ".metric-value { font-size: 2em; color: #4ecdc4; }",
            ".metric-label { font-size: 0.9em; color: #aaa; }",
            "</style>", "</head>", "<body>",
            "<h1>PPP-Viz Analysis Report</h1>",
            "<div class='card'><h2>Dataset Overview</h2>",
            f"<div class='metric'><div class='metric-value'>{n_ind}</div><div class='metric-label'>Individuals</div></div>",
            f"<div class='metric'><div class='metric-value'>{n_hwe}</div><div class='metric-label'>HWE Loci</div></div>",
            f"<div class='metric'><div class='metric-value'>{n_taj}</div><div class='metric-label'>Tajima D Windows</div></div>",
            f"<div class='metric'><div class='metric-value'>{n_fst}</div><div class='metric-label'>Fst SNPs</div></div>",
            "</div>",
            "<div class='card'><h2>Available Files</h2><ul>" + files_list + "</ul></div>",
            f"<div class='card'><h2>Heterozygosity</h2><p>Mean: {mean_het:.4f}</p><p>Most Inbred: {most_inbred}</p></div>",
            f"<div class='card'><h2>Tajima D</h2><p>Mean: {mean_taj:.4f}</p><p>Positive: {n_pos}</p></div>",
            f"<div class='card'><h2>Fst</h2><p>Mean: {mean_fst:.4f}</p><p>High (&gt;0.5): {n_high}</p></div>",
            "<footer style='text-align:center;color:#666;'><p>PPP-Viz v0.1.0</p></footer>",
            "</body></html>",
        ]

        html = "\n".join(lines)
        with open(report_path, "w") as f:
            f.write(html)
        return report_path
