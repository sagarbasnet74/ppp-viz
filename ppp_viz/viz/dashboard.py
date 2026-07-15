"""
PPP-Viz Interactive Dashboard
===============================
Dash/Plotly-based web dashboard for population genomics visualization.
"""

import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ppp_viz.parsers import PPPOutputParser
from ppp_viz.stats import MultipleTestingCorrector, OutlierDetector, PopulationStatistics


# Initialize Dash app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    suppress_callback_exceptions=True
)

app.title = "PPP-Viz | Population Genomics Dashboard"


# ============================================================================
# LAYOUT
# ============================================================================

app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("🧬 PPP-Viz Dashboard", className="text-center my-4"),
            html.P("Interactive Population Genomics Visualization", className="text-center text-muted"),
            html.Hr(),
        ])
    ]),
    
    # Directory Input
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📁 Analysis Directory"),
                    dbc.Input(
                        id="output-dir-input",
                        type="text",
                        placeholder="/path/to/ppp/outputs",
                        value="./test_data",
                        className="mb-2"
                    ),
                    dbc.Button(
                        "Load Data",
                        id="load-btn",
                        color="primary",
                        className="w-100"
                    ),
                    html.Div(id="load-status", className="mt-2 text-info"),
                ])
            ], className="mb-4")
        ], width=12)
    ]),
    
    # Summary Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Individuals", className="text-muted"),
                    html.H3(id="n-individuals", children="-"),
                ])
            ], color="info", outline=True)
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("HWE Loci", className="text-muted"),
                    html.H3(id="n-hwe-loci", children="-"),
                ])
            ], color="warning", outline=True)
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Tajima D Windows", className="text-muted"),
                    html.H3(id="n-tajima-windows", children="-"),
                ])
            ], color="success", outline=True)
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Fst SNPs", className="text-muted"),
                    html.H3(id="n-fst-snps", children="-"),
                ])
            ], color="danger", outline=True)
        ], width=3),
    ], className="mb-4"),
    
    # Tabs
    dbc.Tabs([
        # Tab 1: Heterozygosity
        dbc.Tab(label="Heterozygosity", tab_id="tab-het", children=[
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="het-plot", style={"height": "500px"})
                ], width=8),
                dbc.Col([
                    html.H5("Sample Details"),
                    html.Div(id="het-table")
                ], width=4),
            ], className="mt-3")
        ]),
        
        # Tab 2: HWE Manhattan Plot
        dbc.Tab(label="HWE Manhattan", tab_id="tab-hwe", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("Multiple Testing Correction"),
                            dbc.RadioItems(
                                id="hwe-correction",
                                options=[
                                    {"label": "Raw p-values", "value": "raw"},
                                    {"label": "Bonferroni", "value": "bonferroni"},
                                    {"label": "Benjamini-Hochberg (FDR)", "value": "fdr_bh"},
                                ],
                                value="raw",
                                inline=True,
                            ),
                        ])
                    ], className="mb-3")
                ], width=12),
            ]),
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="hwe-manhattan", style={"height": "600px"})
                ], width=12),
            ]),
            dbc.Row([
                dbc.Col([
                    html.H5("Significant Loci"),
                    html.Div(id="hwe-outliers-table")
                ], width=12),
            ], className="mt-3"),
        ]),
        
        # Tab 3: Tajima's D
        dbc.Tab(label="Tajima's D", tab_id="tab-tajima", children=[
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("Outlier Detection"),
                            dbc.Row([
                                dbc.Col([
                                    dbc.Label("Threshold (|z-score|)"),
                                    dcc.Slider(
                                        id="tajima-threshold",
                                        min=1.0, max=4.0, step=0.1, value=2.5,
                                        marks={1: "1", 2: "2", 2.5: "2.5", 3: "3", 4: "4"},
                                    ),
                                ], width=6),
                                dbc.Col([
                                    dbc.Label("Direction"),
                                    dbc.RadioItems(
                                        id="tajima-direction",
                                        options=[
                                            {"label": "Both", "value": "both"},
                                            {"label": "Positive only", "value": "positive"},
                                            {"label": "Negative only", "value": "negative"},
                                        ],
                                        value="both",
                                        inline=True,
                                    ),
                                ], width=6),
                            ]),
                        ])
                    ], className="mb-3")
                ], width=12),
            ]),
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="tajima-plot", style={"height": "500px"})
                ], width=12),
            ]),
            dbc.Row([
                dbc.Col([
                    html.H5("Outlier Windows"),
                    html.Div(id="tajima-outliers-table")
                ], width=12),
            ], className="mt-3"),
        ]),
        
        # Tab 4: Diversity (π)
        dbc.Tab(label="Nucleotide Diversity (π)", tab_id="tab-pi", children=[
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="pi-plot", style={"height": "500px"})
                ], width=12),
            ], className="mt-3"),
            dbc.Row([
                dbc.Col([
                    html.H5("Diversity Summary"),
                    html.Div(id="pi-summary")
                ], width=12),
            ], className="mt-3"),
        ]),
        
        # Tab 5: Fst
        dbc.Tab(label="Fst Differentiation", tab_id="tab-fst", children=[
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="fst-plot", style={"height": "500px"})
                ], width=12),
            ], className="mt-3"),
            dbc.Row([
                dbc.Col([
                    html.H5("High Fst SNPs (> 0.5)"),
                    html.Div(id="fst-high-table")
                ], width=12),
            ], className="mt-3"),
        ]),
        
        # Tab 6: Multi-Statistic Comparison
        dbc.Tab(label="Multi-Statistic", tab_id="tab-multi", children=[
            dbc.Row([
                dbc.Col([
                    html.H5("Compare Tajima's D and π (ConGen2023 Exercise)"),
                    html.P("Look for overlapping patterns between selection and diversity statistics."),
                    dcc.Graph(id="multi-plot", style={"height": "600px"})
                ], width=12),
            ], className="mt-3"),
        ]),
        
    ], id="tabs", active_tab="tab-het"),
    
    # Footer
    html.Hr(),
    html.P("PPP-Viz v0.1.0 | Built for Prof. Arun Sethuraman's Research Group", className="text-center text-muted"),
    
], fluid=True, className="dbc")


# ============================================================================
# CALLBACKS
# ============================================================================

@callback(
    Output("load-status", "children"),
    Output("n-individuals", "children"),
    Output("n-hwe-loci", "children"),
    Output("n-tajima-windows", "children"),
    Output("n-fst-snps", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    prevent_initial_call=False,
)
def load_data(n_clicks, output_dir):
    """Load data and update summary cards."""
    if not output_dir:
        return "Enter a directory path", "-", "-", "-", "-"
    
    dir_path = Path(output_dir)
    if not dir_path.exists():
        return f"❌ Directory not found: {output_dir}", "-", "-", "-", "-"
    
    try:
        parser = PPPOutputParser(output_dir)
        stats = PopulationStatistics(parser)
        summary = stats.get_full_summary()
        
        n_ind = summary["heterozygosity"].get("n_individuals", "-")
        n_hwe = summary["hwe"].get("n_loci", "-")
        n_taj = summary["tajima_d"].get("n_windows", "-")
        n_fst = summary["fst"].get("n_snps", "-")
        
        return f"✅ Loaded: {len(summary['available_files'])} file types", n_ind, n_hwe, n_taj, n_fst
    except Exception as e:
        return f"❌ Error: {str(e)}", "-", "-", "-", "-"


@callback(
    Output("het-plot", "figure"),
    Output("het-table", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    prevent_initial_call=False,
)
def update_het_plot(n_clicks, output_dir):
    """Update heterozygosity plot and table."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure(), "No data loaded"
    
    try:
        parser = PPPOutputParser(output_dir)
        df = parser.parse_het()
        
        # Bar plot of heterozygosity
        fig = px.bar(
            df, x="INDV", y="genome_wide_het",
            title="Genome-wide Heterozygosity by Individual",
            labels={"genome_wide_het": "Heterozygosity", "INDV": "Individual"},
            color="F", color_continuous_scale="RdYlBu",
            template="plotly_dark"
        )
        fig.update_layout(
            xaxis_tickangle=-45,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        
        # Table
        table = dbc.Table.from_dataframe(
            df[["INDV", "genome_wide_het", "F"]].head(10),
            striped=True, bordered=True, hover=True, size="sm",
            color="dark"
        )
        
        return fig, table
    except Exception as e:
        return go.Figure(), f"Error: {e}"


@callback(
    Output("hwe-manhattan", "figure"),
    Output("hwe-outliers-table", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    Input("hwe-correction", "value"),
    prevent_initial_call=False,
)
def update_hwe_plot(n_clicks, output_dir, correction):
    """Update HWE Manhattan plot."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure(), "No data loaded"
    
    try:
        parser = PPPOutputParser(output_dir)
        df = parser.parse_hwe()
        
        # Apply correction if selected
        if correction == "bonferroni":
            corrector = MultipleTestingCorrector(df["P_HWE"])
            df["p_display"] = corrector.bonferroni()
            df["sig"] = df["p_display"] < 0.05
            y_label = "-log10(Bonferroni corrected p)"
            title = "HWE Manhattan Plot (Bonferroni Corrected)"
        elif correction == "fdr_bh":
            corrector = MultipleTestingCorrector(df["P_HWE"])
            df["p_display"] = corrector.benjamini_hochberg()
            df["sig"] = df["p_display"] < 0.05
            y_label = "-log10(FDR corrected p)"
            title = "HWE Manhattan Plot (FDR Corrected)"
        else:
            df["p_display"] = df["P_HWE"]
            df["sig"] = df["P_HWE"] < 0.05
            y_label = "-log10(raw p)"
            title = "HWE Manhattan Plot (Raw p-values)"
        
        df["neg_log10_display"] = -np.log10(df["p_display"].replace(0, np.nan))
        
        # Manhattan plot
        fig = px.scatter(
            df, x="POS", y="neg_log10_display", color="CHR",
            title=title,
            labels={"neg_log10_display": y_label, "POS": "Position (bp)"},
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Set1,
        )
        
        # Add significance threshold line
        threshold = -np.log10(0.05)
        fig.add_hline(y=threshold, line_dash="dash", line_color="red",
                      annotation_text="α = 0.05", annotation_position="right")
        
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
        )
        
        # Outliers table
        outliers = df[df["sig"]].copy()
        if len(outliers) > 0:
            table = dbc.Table.from_dataframe(
                outliers[["CHR", "POS", "P_HWE"]].head(20),
                striped=True, bordered=True, hover=True, size="sm", color="dark"
            )
        else:
            table = html.P("No significant loci found at α = 0.05")
        
        return fig, table
    except Exception as e:
        return go.Figure(), f"Error: {e}"


@callback(
    Output("tajima-plot", "figure"),
    Output("tajima-outliers-table", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    Input("tajima-threshold", "value"),
    Input("tajima-direction", "value"),
    prevent_initial_call=False,
)
def update_tajima_plot(n_clicks, output_dir, threshold, direction):
    """Update Tajima's D plot with outlier detection."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure(), "No data loaded"
    
    try:
        parser = PPPOutputParser(output_dir)
        df = parser.parse_tajima_d()
        
        # Detect outliers
        detector = OutlierDetector(df, "TajimaD")
        df = detector.zscore_outliers(threshold=threshold, direction=direction)
        
        # Color by outlier status
        df["outlier_status"] = df["is_outlier_zscore"].map({
            True: "Outlier", False: "Neutral"
        })
        
        fig = px.scatter(
            df, x="BIN_MID", y="TajimaD", color="outlier_status",
            facet_col="CHROM", facet_col_wrap=3,
            title=f"Tajima's D by Chromosome (|z| > {threshold}, {direction})",
            labels={"BIN_MID": "Position (bp)", "TajimaD": "Tajima's D"},
            template="plotly_dark",
            color_discrete_map={"Outlier": "#ff6b6b", "Neutral": "#4ecdc4"},
        )
        fig.add_hline(y=0, line_dash="dash", line_color="white", opacity=0.5)
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        
        # Outliers table
        outliers = df[df["is_outlier_zscore"]].copy()
        if len(outliers) > 0:
            table = dbc.Table.from_dataframe(
                outliers[["CHROM", "BIN_START", "BIN_END", "TajimaD", "zscore"]].head(20),
                striped=True, bordered=True, hover=True, size="sm", color="dark"
            )
        else:
            table = html.P("No outliers detected with current threshold")
        
        return fig, table
    except Exception as e:
        return go.Figure(), f"Error: {e}"


@callback(
    Output("pi-plot", "figure"),
    Output("pi-summary", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    prevent_initial_call=False,
)
def update_pi_plot(n_clicks, output_dir):
    """Update nucleotide diversity plot."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure(), "No data loaded"
    
    try:
        parser = PPPOutputParser(output_dir)
        df = parser.parse_diversity()
        
        fig = px.line(
            df, x="BIN_MID", y="PI", color="CHROM",
            title="Nucleotide Diversity (π) by Chromosome",
            labels={"BIN_MID": "Position (bp)", "PI": "π"},
            template="plotly_dark",
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        
        summary_text = html.Div([
            html.P(f"Mean π: {df['PI'].mean():.6f}"),
            html.P(f"Max π: {df['PI'].max():.6f}"),
            html.P(f"Min π: {df['PI'].min():.6f}"),
        ])
        
        return fig, summary_text
    except Exception as e:
        return go.Figure(), f"Error: {e}"


@callback(
    Output("fst-plot", "figure"),
    Output("fst-high-table", "children"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    prevent_initial_call=False,
)
def update_fst_plot(n_clicks, output_dir):
    """Update Fst plot."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure(), "No data loaded"
    
    try:
        parser = PPPOutputParser(output_dir)
        df = parser.parse_fst()
        
        fig = px.scatter(
            df, x="POS", y="WEIR_AND_COCKERHAM_FST", color="CHROM",
            title="Weir-Cockerham Fst by Chromosome",
            labels={"POS": "Position (bp)", "WEIR_AND_COCKERHAM_FST": "Fst"},
            template="plotly_dark",
            opacity=0.6,
        )
        fig.add_hline(y=0.5, line_dash="dash", line_color="red",
                      annotation_text="Fst = 0.5", annotation_position="right")
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        
        high_fst = df[df["WEIR_AND_COCKERHAM_FST"] > 0.5].copy()
        if len(high_fst) > 0:
            table = dbc.Table.from_dataframe(
                high_fst[["CHROM", "POS", "WEIR_AND_COCKERHAM_FST"]].head(20),
                striped=True, bordered=True, hover=True, size="sm", color="dark"
            )
        else:
            table = html.P("No SNPs with Fst > 0.5")
        
        return fig, table
    except Exception as e:
        return go.Figure(), f"Error: {e}"


@callback(
    Output("multi-plot", "figure"),
    Input("load-btn", "n_clicks"),
    Input("output-dir-input", "value"),
    prevent_initial_call=False,
)
def update_multi_plot(n_clicks, output_dir):
    """Update multi-statistic comparison plot."""
    if not output_dir or not Path(output_dir).exists():
        return go.Figure()
    
    try:
        parser = PPPOutputParser(output_dir)
        tajima = parser.parse_tajima_d()
        pi = parser.parse_diversity()
        
        # Create subplot: Tajima's D vs π
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=("Tajima's D", "Nucleotide Diversity (π)"),
            shared_xaxes=True,
        )
        
        for chrom in tajima["CHROM"].unique():
            taj_chrom = tajima[tajima["CHROM"] == chrom]
            pi_chrom = pi[pi["CHROM"] == chrom]
            
            fig.add_trace(
                go.Scatter(x=taj_chrom["BIN_MID"], y=taj_chrom["TajimaD"],
                          mode="markers", name=f"Chr {chrom} - TajimaD",
                          legendgroup=f"chr{chrom}"),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=pi_chrom["BIN_MID"], y=pi_chrom["PI"],
                          mode="lines", name=f"Chr {chrom} - π",
                          legendgroup=f"chr{chrom}"),
                row=2, col=1
            )
        
        fig.update_layout(
            title="Multi-Statistic Comparison: Selection vs Diversity",
            template="plotly_dark",
            height=600,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        
        return fig
    except Exception as e:
        return go.Figure()


# ============================================================================
# LAUNCH
# ============================================================================

def launch_dashboard(ppp_output_dir: str = None, vcf_path: str = None, port: int = 8050):
    """Launch the dashboard server."""
    app.run(debug=False, port=port, host="0.0.0.0")


if __name__ == "__main__":
    launch_dashboard()
