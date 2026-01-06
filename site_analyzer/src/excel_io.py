import pandas as pd
from typing import List, Optional
import logging
from .models import SiteResult

class ExcelHandler:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def read_sites(self, file_path: str, sheet_name: str, url_column: str = "URL") -> List[str]:
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Find column case-insensitively if not found directly
            if url_column not in df.columns:
                cols = {c.lower(): c for c in df.columns}
                if url_column.lower() in cols:
                    url_column = cols[url_column.lower()]
                else:
                    # Fallback to first column if A is specified generically or config is wrong
                    self.logger.warning(f"Column '{url_column}' not found. Using the first column.")
                    url_column = df.columns[0]
            
            urls = df[url_column].dropna().astype(str).tolist()
            # Basic cleanup
            urls = [u.strip() for u in urls if u.strip()]
            return urls
            
        except Exception as e:
            self.logger.error(f"Error reading Excel file {file_path}: {e}")
            raise

    def save_results(self, results: List[SiteResult], output_path: str):
        try:
            data = [r.to_dict() for r in results]
            df = pd.DataFrame(data)
            
            # Sort by FinalScore descending
            df = df.sort_values(by="FinalScore", ascending=False)
            
            df.to_excel(output_path, index=False)
            self.logger.info(f"Results saved to {output_path}")
        except Exception as e:
            self.logger.error(f"Error saving results to {output_path}: {e}")
            raise

    def save_bad_sites(self, results: List[SiteResult], output_path: str, threshold: float):
        try:
            bad_sites = [r for r in results if r.final_score <= threshold and r.status != 'unavailable']
            if not bad_sites:
                self.logger.info("No bad sites found to save.")
                return

            data = [r.to_dict() for r in bad_sites]
            df = pd.DataFrame(data)
            
            # Sort by FinalScore descending
            df = df.sort_values(by="FinalScore", ascending=False)
            
            df.to_excel(output_path, index=False)
            self.logger.info(f"Bad sites saved to {output_path}")
        except Exception as e:
            self.logger.error(f"Error saving bad sites to {output_path}: {e}")
            raise
