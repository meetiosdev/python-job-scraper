import argparse
from scraper import JobScraper


def main():
    parser = argparse.ArgumentParser(description="Python Job Scraper")
    parser.add_argument("urls", nargs="*", help="Job URLs")
    parser.add_argument("--output", "-o", default="jobs_data")

    args = parser.parse_args()

    if not args.urls:
        parser.print_help()
        return

    clean_urls = [url.strip().rstrip('.,;"\')') for url in args.urls if url.strip()]

    print(f"🚀 Starting scraper for {len(clean_urls)} URL(s)...\n")

    scraper = JobScraper(output_dir=args.output)

    for url in clean_urls:
        company = scraper.get_clean_company_name(url)
        print(f"📍 Scraping: {url} ({company})")
        jobs = scraper.scrape_careers_page(url, company)
        if jobs:
            print(f"✅ Success: {len(jobs)} job(s) saved\n")
        else:
            print(f"⚠️ No jobs extracted\n")


if __name__ == "__main__":
    main()
