from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType

# Known venue guidelines URLs
VENUE_URLS = {
    "ieee access": "https://ieeeaccess.ieee.org/guide-for-authors/writing-your-article/",
    "acm": "https://www.acm.org/publications/authors/submissions",
    "nature": "https://www.nature.com/nature/for-authors/preparing-your-submission",
    "neurips": "https://neurips.cc/Conferences/2024/CallForPapers",
    "arxiv": "https://arxiv.org/help/submit",
    "springer": "https://www.springer.com/gp/authors-editors/journal-author",
    "elsevier": "https://www.elsevier.com/journals/author-resources",
}

def get_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-debugging-port=9222")
    options.add_argument("--disable-software-rasterizer")
    options.binary_location = "/usr/bin/chromium-browser"

    driver = webdriver.Chrome(
        service=Service(
            ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install()
        ),
        options=options
    )
    return driver

def scrape_venue(venue_name: str) -> dict:
    driver = get_driver()

    key = venue_name.lower().strip()
    url = VENUE_URLS.get(key)

    if not url:
        return {"error": f"Venue '{venue_name}' not in known venues list."}

    try:
        print(f"Opening: {url}")
        driver.get(url)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        body_text = driver.find_element(By.TAG_NAME, "body").text

        # Extract page limit
        import re
        page_limit = None
        page_match = re.search(r'(\d+)\s*page', body_text, re.IGNORECASE)
        if page_match:
            page_limit = int(page_match.group(1))

        # Extract deadlines — any line mentioning a date
        deadlines = []
        for line in body_text.split("\n"):
            if re.search(r'\b(deadline|submission|due|notification)\b', line, re.IGNORECASE):
                if re.search(r'\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d{4})\b', line, re.IGNORECASE):
                    deadlines.append(line.strip())

        # Extract formatting keywords
        format_keywords = []
        for line in body_text.split("\n"):
            if re.search(r'\b(latex|word|template|format|style|font|margin|column)\b', line, re.IGNORECASE):
                format_keywords.append(line.strip())

        return {
            "name": venue_name,
            "url": url,
            "page_limit": page_limit,
            "deadlines": deadlines[:5],
            "format_requirements": format_keywords[:5],
            "raw_text_preview": body_text[:300]
        }

    finally:
        driver.quit()

if __name__ == "__main__":
    result = scrape_venue("neurips")
    print(result)