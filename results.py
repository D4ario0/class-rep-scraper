import sqlite3
import matplotlib.pyplot as plt
from collections import Counter

# Mapping of programming languages to their related terms
LANGUAGE_MAP = {
    "javascript/typescript": [
        "javascript",
        "typescript",
    "react",
        "angular",
        "vue.js",
        "node.js",
        "svelte",
    ],
    "python": [
        "python",
        "django",
        "flask",
        "fastapi",
        "pytorch",
        "tensorflow",
        "keras",
        "scikit-learn",
        "pytest",
    ],
    "java": ["java", "spring", "spring boot", "jakarta", "junit"],
    "c#": ["c#", ".net", "xamarin", "unity"],
    "go": ["go", "golang"],
    "c++": ["c++"],
    "swift": ["swift", "swiftui"],
    "kotlin": ["kotlin"],
    "ruby": ["ruby", "ruby on rails"],
    "php": ["php", "laravel"],
    "rust": ["rust"],
    "sql": ["sql", "postgres", "mysql"],
    "r": ["r"],
    "matlab": ["matlab"],
    "shell scripting": ["shell scripting", "bash"],
    "html": ["html"],
    "css": ["css", "sass", "scss", "bootstrap", "tailwind css"],
    "scala": ["scala"],
    "c": ["c"],
}


def connect_to_db(db_path):
    return sqlite3.connect(db_path)


def fetch_keywords(conn, condition="1=1"):
    cursor = conn.cursor()
    cursor.execute(
        f"SELECT keywords FROM job_postings WHERE {condition} AND keywords IS NOT NULL AND keywords != ''"
    )
    return cursor.fetchall()


def analyze_keyword_frequency(keywords_list):
    all_keywords = []
    for keywords in keywords_list:
        all_keywords.extend(keywords[0].split(", "))
    return Counter(all_keywords)


def analyze_language_presence(keywords_list):
    language_count = {language: 0 for language in LANGUAGE_MAP}

    for keywords in keywords_list:
        job_keywords = keywords[0].lower().split(", ")
        for language, related_terms in LANGUAGE_MAP.items():
            if any(term in job_keywords for term in related_terms):
                language_count[language] += 1

    return language_count


def create_graph(
    data_dict, graph_title, filename, xlabel, ylabel, top_n=50, orientation="vertical"
):
    top_data = dict(Counter(data_dict).most_common(top_n))

    plt.figure(figsize=(12, 8))
    if orientation == "vertical":
        bars = plt.bar(top_data.keys(), top_data.values())
        plt.xticks(rotation=45, ha="right")
    else:
        bars = plt.barh(list(top_data.keys()), list(top_data.values()))
        plt.gca().invert_yaxis()  # Invert y-axis for horizontal bars

    plt.title(graph_title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()

    # Add numerical labels to bars
    for bar in bars:
        plt.text(
            bar.get_width()
            if orientation == "horizontal"
            else bar.get_x() + bar.get_width() / 2,
            bar.get_y() + bar.get_height() / 2
            if orientation == "horizontal"
            else bar.get_height(),
            f"{int(bar.get_width())}"
            if orientation == "horizontal"
            else f"{int(bar.get_height())}",
            va="center",
            ha="left" if orientation == "horizontal" else "center",
        )

    plt.savefig(filename)
    plt.close()


def main(db_path):
    conn = connect_to_db(db_path)

    # Fetch keywords from database
    keywords_list = fetch_keywords(conn)
    filtered_keywords_list = fetch_keywords(
        conn, "title LIKE '%co-op%' OR title LIKE '%intern%' OR title LIKE '%entry%'"
    )

    # Analyze keyword frequency
    keyword_freq = analyze_keyword_frequency(keywords_list)
    filtered_keyword_freq = analyze_keyword_frequency(filtered_keywords_list)

    # Analyze language presence
    language_count = analyze_language_presence(keywords_list)

    # Create graphs
    create_graph(
        keyword_freq,
        "Top 50 Most Frequent Keywords in Job Postings",
        "keyword_frequency.png",
        "Keywords",
        "Frequency",
        top_n=50,
    )
    create_graph(
        filtered_keyword_freq,
        "Top 20 Keywords in Co-op, Intern, or Entry-level Job Postings",
        "filtered_inverted_keyword_frequency.png",
        "Frequency",
        "Keywords",
        top_n=20,
        orientation="horizontal",
    )
    create_graph(
        language_count,
        "Top 20 Most Frequent Programming Languages in Job Postings",
        "language_frequency.png",
        "Programming Languages",
        "Frequency",
        top_n=20,
    )

    # Print top 50 keywords and top 20 programming languages
    print("Top 50 keywords and their frequencies:")
    for keyword, freq in keyword_freq.most_common(50):
        print(f"{keyword}: {freq}")

    print("\nTop 20 programming languages and their frequencies:")
    for language, count in Counter(language_count).most_common(20):
        print(f"{language}: {count}")

    print("\nTop 20 keywords in Co-op, Intern, or Entry-level job postings:")
    for keyword, freq in filtered_keyword_freq.most_common(20):
        print(f"{keyword}: {freq}")

    conn.close()


if __name__ == "__main__":
    db_path = "./job_postings.db"
    main(db_path)
