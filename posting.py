from playwright.sync_api import sync_playwright
import time
import re
import sqlite3

keywords = {
    # Programming Languages
    "python",
    "java",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "go",
    "golang",
    "swift",
    "kotlin",
    "ruby",
    "php",
    "rust",
    "sql",
    "r",
    "matlab",
    "shell scripting",
    "html",
    "css",
    "sass",
    "scss",
    "bash",
    "sql",
    "postgres",
    "mysql",
    "scala",
    "c"
    # Frameworks and Libraries
    "node.js",
    "django",
    "flask",
    "fastapi",
    "react",
    "angular",
    "vue.js",
    "spring",
    "express.js",
    "laravel",
    "ruby on rails",
    "bootstrap",
    "tailwind css",
    "tensorflow",
    "pytorch",
    "keras",
    "scikit-learn",
    "pandas",
    "numpy",
    "pytest",
    "junit",
    "selenium",
    "playwright",
    "cypress",
    "redux",
    "next.js",
    "nuxt.js",
    "electron",
    "svelte",
    "qt",
    "unity",
    "unreal engine",
    "spring boot",
    "jakarta",
    "swiftui",
    ".net",
    "xamarin",
    "flutter",
    # Development Tools
    "git",
    "github",
    "gitlab",
    "bitbucket",
    "docker",
    "kubernetes",
    "jenkins",
    "travis ci",
    "circleci",
    "vercel",
    "netlify",
    "postman",
    "vs code",
    "intellij idea",
    "pycharm",
    "eclipse",
    "jira",
    "trello",
    "confluence",
    "visual studio",
    "xcode",
    "android studio",
    "sublime text",
    "notepad++",
    "figma",
    "sketch",
    "adobe xd",
    "webpack",
    "babel",
    "npm",
    "yarn",
    "grunt",
    "gulp",
    "cmake",
    "terraform",
    "ansible",
    "chef",
    "puppet",
    "helm",
    "prometheus",
    "grafana",
    "elasticsearch",
    "logstash",
    "kibana",
    "splunk",
    # Operating Systems
    "windows",
    "linux",
    "ubuntu",
    "debian",
    "fedora",
    "red hat",
    "macos",
    "ios",
    "android",
    # Cloud Providers and Services
    "aws",
    "azure",
    "google cloud platform",
    "gcp",
    "firebase",
    "heroku",
    "digitalocean",
    "linode",
    "cloudflare",
    "ibm cloud",
    "oracle cloud",
    "openstack",
    "mongodb",
    # Methodologies and Buzzwords
    "agile",
    "scrum",
    "kanban",
    "ci/cd",
    "devops",
    "tdd",
    "oop",
    "serverless",
    "api",
    "graphql",
    "microservice",
}


def connect_to_db(db_path):
    return sqlite3.connect(db_path)


def clean_text(text):
    # Remove special characters except spaces, hyphens, plus signs, hash, and dots
    return re.sub(r"[^a-zA-Z0-9\s\-+#.]", "", text.lower())


def create_keyword_pattern(keywords):
    keyword_patterns = []
    for keyword in sorted(keywords, key=len, reverse=True):
        if keyword.lower() in ["c", "r"]:
            # For single-letter keywords, ensure they're not part of other words
            keyword_patterns.append(rf"(?<!\w){re.escape(keyword)}(?!\w)")
        elif keyword.lower() == "java":
            # Ensure "java" is not followed by an "s" or any other word character
            keyword_patterns.append(rf"\b{re.escape(keyword)}\b(?!s\w*)")
        elif any(char in keyword for char in ["+", "#", "."]):
            # For keywords with special characters, use lookaround assertions
            keyword_patterns.append(rf"(?<!\w){re.escape(keyword)}(?!\w)")
        else:
            # Default pattern with strict word boundaries
            keyword_patterns.append(rf"\b{re.escape(keyword)}\b")
    pattern = "|".join(keyword_patterns)
    return re.compile(pattern, re.IGNORECASE)


def extract_keywords(text, keyword_pattern):
    cleaned_text = clean_text(text)
    return set(keyword_pattern.findall(cleaned_text))


def analyze_job_posting(playwright, url, keyword_pattern):
    browser = playwright.firefox.launch(headless=True)
    page = browser.new_page()
    page.goto(url)
    time.sleep(0.5)

    all_keywords = set()

    title = page.query_selector("h1.jobsearch-JobInfoHeader-title span").text_content()

    list_items = page.query_selector_all("li")
    for li in list_items:
        extracted_keywords = extract_keywords(li.text_content(), keyword_pattern)
        all_keywords.update(extracted_keywords)

    browser.close()
    return ", ".join(all_keywords), title


def update_job_keywords(conn, job_id, keywords):
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE job_postings SET keywords = ? WHERE id = ?", (keywords, job_id)
    )
    conn.commit()


def scrape_from_db(conn):
    cursor = conn.cursor()

    keyword_pattern = create_keyword_pattern(keywords)

    # Get all job postings without keywords
    cursor.execute("SELECT id, link FROM job_postings")
    jobs = cursor.fetchall()

    with sync_playwright() as playwright:
        for job_id, link in jobs:
            print(f"Analyzing job ID {job_id}: {link}")
            try:
                extracted_keywords, _ = analyze_job_posting(
                    playwright, link, keyword_pattern
                )
                update_job_keywords(conn, job_id, extracted_keywords)
                print(f"Updated keywords for job ID {job_id}: {extracted_keywords}")
            except Exception as e:
                print(f"Error analyzing job ID {job_id}: {str(e)}")


def scrape_from_txt(conn, file_path):
    # Compile the keyword pattern once
    keyword_pattern = create_keyword_pattern(keywords)

    with open(file_path, "r") as file:
        links = [line.strip() for line in file.readlines()]

    with sync_playwright() as playwright:
        cursor = conn.cursor()  # Reuse the database cursor
        for link in links:
            # Check if the link already exists in the database
            cursor.execute("SELECT id FROM job_postings WHERE link = ?", (link,))
            result = cursor.fetchone()

            if result is None:
                print(f"Inserting new job posting for link: {link}")
                try:
                    # Analyze the job posting to extract the title and keywords
                    extracted_keywords, title = analyze_job_posting(
                        playwright, link, keyword_pattern
                    )

                    # Insert the new job posting into the database
                    cursor.execute(
                        "INSERT INTO job_postings (title, link, keywords) VALUES (?, ?, ?)",
                        (title, link, extracted_keywords),
                    )
                    conn.commit()
                    job_id = cursor.lastrowid
                    print(f"Inserted job posting with ID {job_id} and title '{title}'")
                    print(f"Updated keywords for job ID {job_id}: {extracted_keywords}")

                except Exception as e:
                    print(f"Error processing link {link}: {str(e)}")
            else:
                print(f"Job posting already exists in the database for link: {link}")


if __name__ == "__main__":
    conn = connect_to_db("./job_postings.db")
    scrape_from_txt(conn, "./links.txt")
    conn.close()
