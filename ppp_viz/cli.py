import argparse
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
