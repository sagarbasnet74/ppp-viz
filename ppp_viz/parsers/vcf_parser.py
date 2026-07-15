"""VCF Metadata Extractor"""
from pathlib import Path
from typing import Union, List
import logging

logger = logging.getLogger(__name__)

class VCFMetadataExtractor:
    def __init__(self, vcf_path: Union[str, Path]):
        self.vcf_path = Path(vcf_path)
        if not self.vcf_path.exists():
            raise FileNotFoundError(f"VCF not found: {self.vcf_path}")
