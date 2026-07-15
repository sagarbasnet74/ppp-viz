"""Statistical analysis modules."""
from .multiple_testing import MultipleTestingCorrector
from .outliers import OutlierDetector
from .population_stats import PopulationStatistics
__all__ = ["MultipleTestingCorrector", "OutlierDetector", "PopulationStatistics"]
