# Python Job Scraper

A robust, pure Python job scraper that extracts rich, structured job details from careers pages. It leverages Playwright for modern dynamic JavaScript sites, falls back to raw HTTP requests when needed, and organizes outputs into structured, date-stamped directories.

## Features

- **Dynamic JavaScript Support**: Uses Playwright to render pages with dynamic, client-side content (SPAs).
- **Soft-Capped Network Idle Strategy**: Configured with a `domcontentloaded` state and a soft networkidle timeout of 8 seconds to prevent hanging on tracking/analytic scripts.
- **HTTP Fallback**: Automatically falls back to standard HTTP requests (`BeautifulSoup`) if Playwright hits page load timeouts.
- **Rich Structured JSON Extraction**:
  - Automatically identifies target company names from domain patterns or ATS structures (e.g., Lever).
  - Extracts key metadata (Title, Location, Seniority, employment type).
  - Scrapes lists of Responsibilities, Requirements, and Skills (matched against a curated keyword list).
  - Templates custom fallbacks for Mission Statement, Exciting Aspect, and Key Emphasis.
- **Structured Directories**: Organizes data cleanly under `jobs_data/<company-slug>/job_<YYYYMMDD>_<job-title-slug>/`.

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Playwright Browsers**:
   ```bash
   playwright install chromium
   ```

## Usage

Run the scraper using the CLI entrypoint. Make sure to put URLs in quotes to avoid shell splitting:

### Scraping a Single URL
```bash
python3 main.py "https://martiancraft.com/careers/sr-ios-engineer.html"
```

### Scraping Multiple URLs
```bash
python3 main.py \
  "https://martiancraft.com/careers/sr-ios-engineer.html" \
  "https://startup.jobs/senior-ios-engineer-worldwide-remote-duckduckgo-2061058" \
  "https://jobs.lever.co/Yassir/b2116e06-fdfe-4051-b4db-a8a7e7650ddc"
```

### Specifying a Custom Output Folder
Use the `--output` or `-o` flag to specify where to save the files:
```bash
python3 main.py "https://martiancraft.com/careers/sr-ios-engineer.html" --output my_jobs
```

## Output Structure

The output directory is organized by company name and date-stamped job directories:

```
jobs_data/
└── <company_name>/
    └── job_YYYYMMDD_<job_title_slug>/
        ├── job_details.json  # Rich, structured metadata
        ├── full_page.html    # Full raw HTML of the job description page
        └── job_content.txt   # Clean text (title & responsibilities)
```

### Example `job_details.json`
```json
{
    "company": "Martiancraft",
    "job_id": "job_20260603_senior-ios-swiftui-engineer",
    "title": "Senior iOS/SwiftUI Engineer",
    "location": "remote work opportunity",
    "responsibilities": [
        "Build advanced applications in Swift and SwiftUI",
        "Review code from other developers and provide feedback",
        "Assist with mentoring and training junior developers"
    ],
    "requirements": [
        "At least 5 years of software development experience on Apple platforms",
        "Able to quickly become familiar with large, complex code bases"
    ],
    "skills": [
        "swift",
        "swiftui",
        "git",
        "api",
        "core data"
    ],
    "employment_type": "Full-Time",
    "seniority": "Senior",
    "mission_statement": "Delivering high-quality mobile solutions at Martiancraft",
    "exciting_aspect": "Working on cutting-edge iOS applications using modern Swift technologies.",
    "emphasis": "This role emphasizes strong mobile architecture, clean code practices, and collaboration.",
    "source_url": "https://martiancraft.com/careers/sr-ios-engineer.html"
}
```
