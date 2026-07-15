#!/usr/bin/env python3
"""Fix ppp_plugin.py - the HTML template has f-string/CSS brace conflicts."""

import os
from pathlib import Path

PROJECT = Path("/mnt/d/code/python/ppp-viz")
os.chdir(PROJECT)

plugin = r"""\"\"\"PPP Plugin Integration.\"\"\"

from pathlib import Path
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class PPPVizPlugin:
    \"\"\"Plugin for PopGen Pipeline Platform (PPP).\"\"\"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.auto_launch = self.config.get("auto-launch", False)
        self.port = self.config.get("port", 8050)
        logger.info(f"PPP-Viz plugin initialized: auto-launch={self.auto_launch}, port={self.port}")

    def post_pipeline(self, output_dir: str, pipeline_config: Dict[str, Any] = None) -> Dict[str, Any]:
        \"\"\"Called by PPP after pipeline completion.\"\"\"
        from ppp_viz.parsers import PPPOutputParser
        from ppp_viz.stats import PopulationStatistics

        logger.info(f"PPP-Viz post-pipeline hook: {output_dir}")

        parser = PPPOutputParser(output_dir)
        stats = PopulationStatistics(parser)
        summary = stats.get_full_summary()

        result = {
            "plugin": "ppp-viz",
            "output_dir": output_dir,
            "summary": summary,
            "dashboard_url": None,
        }

        if self.auto_launch:
            from ppp_viz.viz.dashboard import launch_dashboard
            import threading

            def _launch():
                launch_dashboard(ppp_output_dir=output_dir, port=self.port)

            thread = threading.Thread(target=_launch, daemon=True)
            thread.start()
            result["dashboard_url"] = f"http://localhost:{self.port}"
            logger.info(f"Dashboard launched at {result['dashboard_url']}")

        return result

    def generate_report(self, output_dir: str, report_path: str = None) -> str:
        \"\"\"Generate a static HTML report from PPP outputs.\"\"\"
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

        html_parts = [
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            "    <title>PPP-Viz Report</title>",
            "    <style>",
            "        body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }",
            "        h1 { color: #4ecdc4; }",
            "        h2 { color: #ff6b6b; border-bottom: 2px solid #ff6b6b; padding-bottom: 10px; }",
            "        .card { background: #16213e; padding: 20px; margin: 20px 0; border-radius: 10px; }",
            "        .metric { display: inline-block; margin: 10px 20px; }",
            "        .metric-value { font-size: 2em; color: #4ecdc4; }",
            "        .metric-label { font-size: 0.9em; color: #aaa; }",
            "        table { width: 100%; border-collapse: collapse; margin-top: 10px; }",
            "        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }",
            "        th { background: #0f3460; }",
            "    </style>",
            "</head>",
            "<body>",
            "    <h1>🧬 PPP-Viz Analysis Report</h1>",
            "    <p>Generated automatically from PPP pipeline output</p>",
            "",
            "    <div class='card'>",
            "        <h2>Dataset Overview</h2>",
            f"        <div class='metric'><div class='metric-value'>{n_ind}</div><div class='metric-label'>Individuals</div></div>",
            f"        <div class='metric'><div class='metric-value'>{n_hwe}</div><div class='metric-label'>HWE Loci</div></div>",
            f"        <div class='metric'><div class='metric-value'>{n_taj}</div><div class='metric-label'>Tajima D Windows</div></div>",
            f"        <div class='metric'><div class='metric-value'>{n_fst}</div><div class='metric-label'>Fst SNPs</div></div>",
            "    </div>",
            "",
            "    <div class='card'>",
            "        <h2>Available Files</h2>",
            "        <ul>",
            files_list,
            "        </ul>",
            "    </div>",
            "",
            "    <div class='card'>",
            "        <h2>Heterozygosity Summary</h2>",
            f"        <p>Mean Heterozygosity: {mean_het:.4f}</p>",
            f"        <p>Most Inbred: {most_inbred}</p>",
            "    </div>",
            "",
            "    <div class='card'>",
            "        <h2>Tajima's D Summary</h2>",
            f"        <p>Mean Tajima's D: {mean_taj:.4f}</p>",
            f"        <p>Positive Windows: {n_pos}</p>",
            "    </div>",
            "",
            "    <div class='card'>",
            "        <h2>Fst Summary</h2>",
            f"        <p>Mean Fst: {mean_fst:.4f}</p>",
            f"        <p>High Fst SNPs (&gt;0.5): {n_high}</p>",
            "    </div>",
            "",
            "    <footer style='margin-top: 40px; text-align: center; color: #666;'>",
            "        <p>PPP-Viz v0.1.0 | Built for Prof. Arun Sethuraman's Research Group</p>",
            "    </footer>",
            "</body>",
            "</html>",
        ]

        html = "\n".join(html_parts)

        with open(report_path, "w") as f:
            f.write(html)

        logger.info(f"Report generated: {report_path}")
        return report_path
"""

with open(PROJECT / "ppp_viz" / "plugins" / "ppp_plugin.py", "w") as f:
    f.write(plugin)
print("Fixed ppp_viz/plugins/ppp_plugin.py")

cli = r"""import argparse
import sys
import json
from pathlib import Path

from ppp_viz.parsers import PPPOutputParser
from ppp_viz.stats import MultipleTestingCorrector, OutlierDetector, PopulationStatistics
from ppp_viz.utils import setup_logging


def main():
    parser = argparse.ArgumentParser(prog="ppp-viz", description="PPP-Viz: Population Genomics Dashboard")
    parser.add_argument("--ppp-output-dir", "-d", required=True, help="Directory with PPP outputs")
    parser.add_argument("--summary", "-s", action="store_true", help="Print summary")
    parser.add_argument("--correct-hwe", action="store_true", help="Apply HWE correction")
    parser.add_argument("--method", choices=["bonferroni", "fdr_bh", "all"], default="all")
    parser.add_argument("--detect-outliers", action="store_true")
    parser.add_argument("--stat", choices=["tajima_d", "fst"], default="tajima_d")
    parser.add_argument("--output", "-o")
    parser.add_argument("--launch", action="store_true", help="Launch interactive dashboard")
    parser.add_argument("--port", type=int, default=8050, help="Dashboard port")
    parser.add_argument("--report", action="store_true", help="Generate static HTML report")
    parser.add_argument("--report-output", help="Report output path")
    args = parser.parse_args()

    logger = setup_logging()

    if args.launch:
        print("Launching dashboard...")
        print(f"Open: http://localhost:{args.port}")
        from ppp_viz.viz.dashboard import launch_dashboard
        launch_dashboard(ppp_output_dir=args.ppp_output_dir, port=args.port)
        return 0

    try:
        ppp_parser = PPPOutputParser(args.ppp_output_dir)
    except Exception as e:
        print(f"Error: {e}")
        return 1

    if args.report:
        from ppp_viz.plugins.ppp_plugin import PPPVizPlugin
        plugin = PPPVizPlugin()
        report_path = plugin.generate_report(args.ppp_output_dir, args.report_output)
        print(f"Report generated: {report_path}")
        return 0

    if args.summary or not (args.correct_hwe or args.detect_outliers):
        stats = PopulationStatistics(ppp_parser)
        summary = stats.get_full_summary()
        print(json.dumps(summary, indent=2, default=str))
        return 0

    if args.correct_hwe:
        df = ppp_parser.parse_hwe()
        corrector = MultipleTestingCorrector(df["P_HWE"])
        results = corrector.apply_all()
        df = corrector.merge_results(df)
        if args.output:
            df.to_csv(args.output, sep="\t", index=False)
        else:
            print(df.head().to_string())
        return 0

    if args.detect_outliers:
        if args.stat == "tajima_d":
            df = ppp_parser.parse_tajima_d()
            detector = OutlierDetector(df, "TajimaD")
        else:
            df = ppp_parser.parse_fst()
            detector = OutlierDetector(df, "WEIR_AND_COCKERHAM_FST")
        result = detector.zscore_outliers()
        n_outliers = result["is_outlier_zscore"].sum()
        print(f"Outliers found: {n_outliers}")
        if args.output:
            result.to_csv(args.output, sep="\t", index=False)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
"""

with open(PROJECT / "ppp_viz" / "cli.py", "w") as f:
    f.write(cli)
print("Fixed ppp_viz/cli.py")

print("\nNow run:")
print("  pip install -e .")
print("  ppp-viz --ppp-output-dir ./test_data --report")
