from mcp.server.fastmcp import FastMCP
from jobspy import scrape_jobs
import pandas as pd
import json

# Initialize FastMCP Server
mcp = FastMCP("Job Discovery Service")

@mcp.tool()
def search_jobs(
    search_term: str,
    location: str,
    results_wanted: int = 10,
    hours_old: int = 72,
    country_indeed: str = 'India'
) -> str:
    """
    Search for jobs across LinkedIn, Indeed, Glassdoor, and ZipRecruiter.
    
    Args:
        search_term: The job title or keywords (e.g., "Software Engineer")
        location: The location (e.g., "Bangalore" or "Remote")
        results_wanted: Number of results to fetch per site (default: 10)
        hours_old: Filter for jobs posted within X hours (default: 72)
        country_indeed: Country name for Indeed (default: 'India')
        
    Returns:
        A JSON string containing the list of jobs found.
    """
    print(f"Searching for '{search_term}' in '{location}'...")
    
    import io
    import sys
    from contextlib import redirect_stdout, redirect_stderr

    # Capture logs to avoid breaking MCP protocol
    f = io.StringIO()
    try:
        with redirect_stdout(f), redirect_stderr(f):
            jobs: pd.DataFrame = scrape_jobs(
                site_name=["indeed", "linkedin", "glassdoor"],
                search_term=search_term,
                location=location,
                results_wanted=results_wanted,
                hours_old=hours_old,
                country_indeed=country_indeed,
                verbose=0
            )
        
        # Handle empty results
        if jobs.empty:
            return json.dumps({"message": "No jobs found", "jobs": []})
            
        # Convert date/timestamp columns to string
        for col in jobs.columns:
            if pd.api.types.is_datetime64_any_dtype(jobs[col]) or col == 'date_posted':
                 jobs[col] = jobs[col].astype(str)
                 
        # Convert to list of dicts
        jobs_list = jobs.to_dict(orient='records')
        
        # Clean up any NaN values to None for valid JSON
        for job in jobs_list:
            for k, v in job.items():
                if pd.isna(v):
                    job[k] = None
        
        return json.dumps(jobs_list, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e), "logs": f.getvalue()})

@mcp.tool()
def parse_resume(file_path: str) -> str:
    """
    Parses a resume (PDF) and extracts structured data (Name, Education, Skills).
    
    Args:
        file_path: Absolute path to the PDF resume.
        
    Returns:
        JSON string containing the user's structured profile.
    """
    import os
    from pypdf import PdfReader
    
    if not os.path.exists(file_path):
        return json.dumps({"error": "File not found"})
        
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
            
        # TODO: Integrate LLM here to converting 'text' -> JSON
        # For now, we return a Mock Structure to unblock the flow
        mock_profile = {
            "name": "John Doe",  # Logic to extract will go here
            "email": "john@example.com",
            "education": [{"degree": "B.Tech", "major": "CS"}],
            "skills": ["Python", "JavaScript", "Automation"],
            "raw_text_preview": text[:200] + "..."
        }
        
        return json.dumps(mock_profile, indent=2)
        
    except Exception as e:
        return json.dumps({"error": f"Failed to parse PDF: {str(e)}"})

if __name__ == "__main__":
    # Start the server
    print("Starting Job Discovery MCP Server...")
    mcp.run()
