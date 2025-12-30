from jobspy import scrape_jobs
import pandas as pd
import sys

with open("results.txt", "w", encoding="utf-8") as f:
    try:
        f.write("Starting...\n")
        jobs = scrape_jobs(
            site_name=["indeed"], # Try just one site first
            search_term="Python",
            location="Bangalore",
            results_wanted=2,
            country_indeed='India', # Try 'India' instead of 'IND'
            verbose=0
        )
        f.write(f"Type: {type(jobs)}\n")
        if isinstance(jobs, pd.DataFrame):
            f.write(f"Columns: {jobs.columns.tolist()}\n")
            f.write(f"Rows: {len(jobs)}\n")
    except Exception as e:
        import traceback
        f.write(f"Error: {str(e)}\n")
        traceback.print_exc(file=f)
