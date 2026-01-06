import argparse
import logging
import sys
import os
from typing import List

from .config import (
    DEFAULT_BAD_THRESHOLD, 
    DEFAULT_TIMEOUT, 
    DEFAULT_USER_AGENT, 
    STATUS_UNAVAILABLE, 
    STATUS_OK, 
    STATUS_BAD
)
from .models import SiteResult, AnalysisMetrics
from .db import DatabaseManager
from .excel_io import ExcelHandler
from .analyzer import SiteAnalyzer
from .scorer import Scorer

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('site_analyzer.log')
        ]
    )

def main():
    setup_logging()
    logger = logging.getLogger(__name__)

    parser = argparse.ArgumentParser(description="Site Analyzer Tool")
    parser.add_argument("--input", required=True, help="Input Excel file path")
    parser.add_argument("--sheet", default="Sites", help="Sheet name in Excel file")
    parser.add_argument("--output", default="sites_scored.xlsx", help="Output Excel file path")
    parser.add_argument("--db", default="sites.db", help="Database connection string or file path")
    parser.add_argument("--threshold", type=float, default=DEFAULT_BAD_THRESHOLD, help="Threshold for bad sites")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Request timeout in seconds")
    parser.add_argument("--user-agent", default=DEFAULT_USER_AGENT, help="Custom User-Agent")
    
    args = parser.parse_args()

    # Initialize components
    try:
        db_manager = DatabaseManager(args.db)
        excel_handler = ExcelHandler()
        analyzer = SiteAnalyzer(timeout=args.timeout, user_agent=args.user_agent)
        scorer = Scorer()
    except Exception as e:
        logger.critical(f"Failed to initialize components: {e}")
        sys.exit(1)

    # Read sites
    logger.info(f"Reading sites from {args.input}...")
    try:
        urls = excel_handler.read_sites(args.input, args.sheet)
        logger.info(f"Found {len(urls)} sites to analyze.")
    except Exception as e:
        logger.critical(f"Failed to read input file: {e}")
        sys.exit(1)

    results: List[SiteResult] = []

    # Analyze loop
    for i, url in enumerate(urls, 1):
        logger.info(f"[{i}/{len(urls)}] Analyzing {url}...")
        
        try:
            metrics, status_code_or_msg = analyzer.analyze(url)
            
            result = SiteResult(url=url, metrics=metrics)
            
            if status_code_or_msg == "unavailable":
                result.status = STATUS_UNAVAILABLE
                result.final_score = 0.0
                result.error_message = "Site unavailable"
            else:
                result.final_score = scorer.calculate_final_score(metrics)
                result.status = STATUS_OK if result.final_score > args.threshold else STATUS_BAD
            
            results.append(result)
            
        except Exception as e:
            logger.error(f"Unexpected error analyzing {url}: {e}")
            # Add a failed result
            results.append(SiteResult(url=url, status=STATUS_UNAVAILABLE, error_message=str(e)))

    # Save results
    logger.info("Saving results...")
    
    # 1. To Excel (All)
    try:
        excel_handler.save_results(results, args.output)
    except Exception as e:
        logger.error(f"Failed to save main Excel output: {e}")

    # 2. To Excel (Bad sites)
    output_dir = os.path.dirname(args.output)
    bad_sites_filename = "bad_" + os.path.basename(args.output)
    bad_sites_output = os.path.join(output_dir, bad_sites_filename) if output_dir else bad_sites_filename
    
    try:
        excel_handler.save_bad_sites(results, bad_sites_output, args.threshold)
    except Exception as e:
        logger.error(f"Failed to save bad sites Excel output: {e}")

    # 3. To DB
    try:
        db_manager.save_results(results, args.threshold)
    except Exception as e:
        logger.error(f"Failed to save to database: {e}")

    logger.info("Analysis complete.")

if __name__ == "__main__":
    main()
