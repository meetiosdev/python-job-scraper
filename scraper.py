from playwright.sync_api import sync_playwright, TimeoutError
from bs4 import BeautifulSoup
import json
import os
import re
from slugify import slugify
from datetime import datetime
from urllib.parse import urlparse


class JobScraper:
    def __init__(self, output_dir="jobs_data"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def get_clean_company_name(self, url):
        domain = urlparse(url).netloc.lower().replace("www.", "").replace("careers.", "").replace("jobs.", "")
        if "startup.jobs" in domain:
            return "StartupJobs"
        if "lever.co" in domain:
            path = urlparse(url).path
            return path.split('/')[1].capitalize() if len(path.split('/')) > 1 else "Lever"
        return domain.split('.')[0].capitalize()

    def scrape_careers_page(self, url, company_name=None):
        if not company_name:
            company_name = self.get_clean_company_name(url)
            
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                
                print("   Loading page...")
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
                page.wait_for_timeout(4000)
                
                try:
                    page.wait_for_load_state("networkidle", timeout=8000)
                except:
                    pass

                html_content = page.content()
                browser.close()

        except Exception as e:
            print(f"   ❌ Error loading: {e}")
            return []

        soup = BeautifulSoup(html_content, 'lxml')
        job = self.extract_structured_job(soup, url, company_name)

        if job.get('title'):
            job['source_url'] = url
            job['company_dir'] = company_name.upper()

            # Create clean folder
            job_slug = slugify(job['title'])[:70]
            job_id = f"job_{datetime.now().strftime('%Y%m%d')}_{job_slug[:40]}"
            job['job_id'] = job_id
            job['job_id_file'] = job_id

            folder_path = os.path.join(self.output_dir, slugify(company_name), job_id)
            os.makedirs(folder_path, exist_ok=True)

            self.save_job_files(folder_path, job, html_content)
            print(f"   ✅ Rich JSON saved for: {job['title']}")

        return [job]

    def extract_structured_job(self, soup, url, company_name=""):
        job = {
            "company": company_name,
            "job_id": "",
            "title": "",
            "location": "Not specified",
            "responsibilities": [],
            "requirements": [],
            "skills": [],
            "keywords": [],
            "employment_type": "Full-Time",
            "seniority": "Mid-Level",
            "mission_statement": "",
            "exciting_aspect": "",
            "emphasis": "",
            "source_url": url,
            "company_dir": company_name.upper(),
            "job_id_file": ""
        }

        # Title
        title_tag = soup.find('h1') or soup.find('title')
        job['title'] = title_tag.get_text(strip=True) if title_tag else "Untitled Position"

        # Location
        loc_text = re.search(r'(Remote|Hybrid|On-site|Office).*?([A-Za-z\s,]+)', 
                           soup.get_text(), re.I)
        if loc_text:
            job['location'] = loc_text.group(0).strip()

        # Seniority
        if any(word in job['title'].lower() for word in ['senior', 'lead', 'principal']):
            job['seniority'] = "Senior"
        elif any(word in job['title'].lower() for word in ['junior', 'entry']):
            job['seniority'] = "Junior"

        # Extract sections using common headings
        text = soup.get_text(separator="\n")
        sections = re.split(r'(?i)(responsibilities|requirements|qualifications|what you\'ll do|must have|nice to have)', text)

        for i, section in enumerate(sections):
            if i + 1 < len(sections):
                content = sections[i+1]
                lines = [line.strip() for line in content.split('\n') if line.strip() and len(line.strip()) > 10]

                if 'respons' in section.lower():
                    job['responsibilities'] = lines[:12]
                elif any(x in section.lower() for x in ['require', 'qualif', 'must have']):
                    job['requirements'] = lines[:12]

        # Skills extraction
        skill_keywords = ['swift', 'swiftui', 'uikit', 'kotlin', 'react', 'flutter', 'git', 'agile', 'scrum', 
                         'rest', 'api', 'json', 'core data', 'mvvm', 'ci/cd', 'jenkins', 'docker']
        found_skills = [skill for skill in skill_keywords if skill.lower() in text.lower()]
        job['skills'] = list(dict.fromkeys(found_skills))  # remove duplicates
        job['keywords'] = job['skills'][:15]

        # Mission & Exciting Aspect (simple fallback)
        job['mission_statement'] = f"Delivering high-quality mobile solutions at {company_name}"
        job['exciting_aspect'] = f"Working on cutting-edge iOS applications using modern Swift technologies."
        job['emphasis'] = "This role emphasizes strong mobile architecture, clean code practices, and collaboration."

        return job

    def save_job_files(self, folder_path, job, full_html):
        # Main structured JSON
        with open(os.path.join(folder_path, "job_details.json"), "w", encoding="utf-8") as f:
            json.dump(job, f, indent=4, ensure_ascii=False)

        with open(os.path.join(folder_path, "full_page.html"), "w", encoding="utf-8") as f:
            f.write(full_html)

        with open(os.path.join(folder_path, "job_content.txt"), "w", encoding="utf-8") as f:
            f.write(job.get('title', '') + "\n\n" + "\n".join(job.get('responsibilities', [])))

        print(f"   📁 Saved → {folder_path}/job_details.json")
