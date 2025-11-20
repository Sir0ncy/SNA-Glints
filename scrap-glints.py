import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

# Selenium setup
def create_driver():
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1400,900")
    # options.add_argument("--headless")  # optional

    driver = webdriver.Chrome(options=options)
    return driver

# My Cookieee
CUSTOM_COOKIES = [
    {"name": "session", "value": ""},
    {"name": "device_id", "value": ""},
    {"name": "glints_tracking_id", "value": ""},
]

# Init selenium with my Cookieee
def login_with_cookies(driver):
    driver.get("https://glints.com/id/en")
    time.sleep(3)

    for cookie in CUSTOM_COOKIES:
        driver.add_cookie(cookie)

    driver.refresh()
    time.sleep(3)


# Garbage words
IGNORE_KEYWORDS = [
    "full", "remote", "hybrid", "intern", "contract", "wfo",
    "wfh", "years", "year", "minimum", "degree", "bachelor",
    "sma", "sarjana", "internship", "on-site", "onsite", "office",
    "experience", "exp", "+", "/", "<", ">", "–", "fresh", "bootcamp"
]

VALID_TECH_KEYWORDS = [
    # programming
    "python", "java", "javascript", "node", "express", "go", "golang",
    "php", "laravel", "django", "flask", "spring", "springboot",
    "typescript", "c#", "c++",

    # frontend frameworks
    "react", "vue", "angular", "svelte",

    # devops
    "docker", "kubernetes", "devops", "cicd", "jenkins", "git", "linux",

    # databases
    "mysql", "postgres", "postgresql", "mongodb", "redis", "mariadb",
    "sql", "nosql",

    # cloud
    "gcp", "aws", "azure",

    # infra/tools
    "terraform", "ansible", "kafka",
    "grpc", "graphql",

    # backend concepts
    "oop", "rest", "api", "microservices",

    # cybersec
    'networking', 'lan', 'oscp', 'linux', 'burpsuite', 'siem', 'ids', 'ips', 'pentest', 'tcp'

    # data engineering
    "kafka","hadoop","spark","hive","airflow","dbt","databricks","snowflake",
    "redshift","bigquery", "excel", "nosql"

    # AI/ML
    "machine learning","ml","deep learning","nlp","tensorflow","pytorch",
    "huggingface","sklearn","opencv","llm",

    # frontend
    "react","reactjs","nextjs","vue","vuejs","nuxt","angular","svelte",
    "tailwind","bootstrap",

    # mobile
    "android","kotlin","swift","ios","flutter","react native",

    # backend concepts
    "grpc","graphql","rest","api","microservices","rabbitmq","mqtt"
]


def clean_skill_list(raw_tags):
    cleaned = []

    for s in raw_tags:
        s_lower = s.lower().strip()

        # ignore junk tags
        if any(bad in s_lower for bad in IGNORE_KEYWORDS):
            continue

        # 2. keep only real tech skills
        if any(valid in s_lower for valid in VALID_TECH_KEYWORDS):
            cleaned.append(s)

    return cleaned

# Scrape the jobsss
def scrape_glints(driver, keyword, pages=2):
    results = []

    for page in range(1, pages + 1):
        url = (
            f"https://glints.com/id/en/opportunities/jobs/explore?"
            f"keyword={keyword}&country=ID&page={page}"
        )

        print("[INFO] Loading:", url)
        driver.get(url)
        time.sleep(4)

        # correct card wrapper
        cards = driver.find_elements(
            By.CSS_SELECTOR,
            "div.CompactOpportunityCardsc__CompactJobCardWrapper-sc-dkg8my-5"
        )

        print(f"[INFO] Found {len(cards)} job cards")

        for card in cards:
            try:
                title_el = card.find_element(
                    By.CSS_SELECTOR,
                    "h2.CompactOpportunityCardsc__JobTitle-sc-dkg8my-11 a"
                )
                title = title_el.text.strip()
            except:
                title = ""

            skills = []
            try:
                tag_blocks = card.find_elements(
                    By.CSS_SELECTOR,
                    "div.CompactOpportunityCardTagssc__Tag-sc-16adrz8-0 "
                    "div.TagStyle__TagContentWrapper-sc-r1wv7a-1"
                )
                raw = [t.text.strip() for t in tag_blocks]
                skills = clean_skill_list(raw)

            except:
                pass

            results.append({
                "title": title,
                "skills": ", ".join(skills),
                "skills_list": skills,
            })

        time.sleep(1)

    return results

def main():
    driver = create_driver()
    login_with_cookies(driver)

    keywords = ["iot engineer", "system engineer"]

    for kw in keywords:
        print(f"\n============= SCRAPING {kw.upper()} =============")
        data = scrape_glints(driver, kw, pages=3)

        df = pd.DataFrame(data)
        df.to_csv(f"csv/glints_{kw}.csv", index=False)

        print(f"[+] Saved {len(data)} rows → glints_{kw}.csv")

    driver.quit()

if __name__ == "__main__":
    main()
