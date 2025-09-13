from playwright.sync_api import sync_playwright
import sqlite3
import time


def initialize_db():
    conn = sqlite3.connect("job_postings.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_postings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        link TEXT UNIQUE,
        keywords TEXT
    )
    """)
    conn.commit()
    return conn, cursor


def save_posting(page, conn, cursor):
    job_titles = page.query_selector_all("h2.jobTitle")

    for title in job_titles:
        link_element = title.query_selector("a")

        if link_element:
            href = link_element.get_attribute("href")
            span_element = link_element.query_selector("span")
            job_title = span_element.inner_text() if span_element else "No title found"
            full_link = "https://ca.indeed.com" + href

            # Insert into database
            try:
                cursor.execute(
                    """
                INSERT INTO job_postings (title, link, keywords)
                VALUES (?, ?, ?)
                """,
                    (job_title, full_link, None),
                )
                conn.commit()
                print(f"Saved: {job_title} - {full_link}")
            except sqlite3.IntegrityError:
                print(f"Duplicate entry not saved: {full_link}")


def get_postings(playwright, url):
    browser = playwright.firefox.launch(headless=False)
    page = browser.new_page()

    conn, cursor = initialize_db()

    try:
        page.goto(url)
        time.sleep(5)
        save_posting(page, conn, cursor)
    finally:
        browser.close()
        conn.close()


URL = "https://ca.indeed.com/jobs?q=software+developer&l=ottawa%2C+on&radius=50&start=210&vjk=267c51eb9ddbd07a"
with sync_playwright() as playwright:
    get_postings(playwright, URL)
