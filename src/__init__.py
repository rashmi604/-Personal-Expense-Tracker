"""FinPulse ETL, Star-Schema SQL, and KPI analytics package."""

from src.generate_data import SEED, generate_all_raw_files
from src.clean_data import clean_all_data
from src.run_sql import build_and_run_sql
from src.analyze_kpis import run_kpi_analysis

__all__ = [
    "SEED",
    "generate_all_raw_files",
    "clean_all_data",
    "build_and_run_sql",
    "run_kpi_analysis",
]
__version__ = "2.0.0"
__author__ = "Rashmi Rajput"
