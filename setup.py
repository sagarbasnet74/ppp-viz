from setuptools import setup, find_packages

setup(
    name="ppp-viz",
    version="0.1.0",
    description="Interactive visualization dashboard for PPP",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.24", "pandas>=2.0", "scipy>=1.10",
        "scikit-learn>=1.3", "statsmodels>=0.14",
        "matplotlib>=3.7", "seaborn>=0.12",
        "plotly>=5.15", "dash>=2.14",
        "cyvcf2>=0.30", "pysam>=0.21",
    ],
    python_requires=">=3.10",
    entry_points={"console_scripts": ["ppp-viz=ppp_viz.cli:main"]},
)
