# PPP-Viz 🧬

> Interactive Visualization Dashboard for the PopGen Pipeline Platform (PPP)

An extension to [PPP](https://github.com/jaredgk/PPP) that provides interactive web-based visualization for population genomics analyses, built for Prof. Arun Sethuraman's research group at San Diego State University.

## Features

### Phase 1 ✅
- **PPP Output Parsers**: Parse all standard vcftools/PPP outputs (.het, .hwe, .Tajima.D, .windowed.pi, .weir.fst)
- **Multiple Testing Correction**: Bonferroni, Holm, Benjamini-Hochberg, Benjamini-Yekutieli, Šidák
- **Outlier Detection**: Z-score, percentile, OutFLANK-style methods
- **Population Statistics**: Automated summary generation
- **VCF Metadata Extraction**: Streaming parser optimized for 16GB RAM
- **CLI Tool**: Command-line interface for batch processing

### Phase 2 ✅
- **Interactive Dashboard**: Dash/Plotly web interface with 6 tabs
  - Heterozygosity visualization
  - HWE Manhattan plots with real-time correction comparison
  - Tajima's D with interactive outlier detection
  - Nucleotide diversity (π) plots
  - Fst differentiation plots
  - Multi-statistic comparison

### Phase 3 ✅
- **PPP Plugin**: Auto-generate dashboard after pipeline completion
- **Static Report Generation**: One-click HTML reports
- **Reproducibility**: Session state tracking

## Installation

```bash
cd /mnt/d/code/python/ppp-viz
conda env create -f environment.yml
conda activate ppp-viz
pip install -e .
