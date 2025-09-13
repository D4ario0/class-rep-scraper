import sqlite3


def connect_to_db(db_path):
    return sqlite3.connect(db_path)


def check_duplicates(conn):
    cursor = conn.cursor()

    # Check for exact duplicates (excluding id)
    cursor.execute("""
        SELECT COUNT(*) as count, title, link, keywords, GROUP_CONCAT(id) as ids
        FROM job_postings
        GROUP BY title, link, keywords
        HAVING count > 1
    """)
    exact_duplicates = cursor.fetchall()

    # Check for potential duplicates based on title and keywords
    cursor.execute("""
        SELECT title, keywords, GROUP_CONCAT(id) as ids, GROUP_CONCAT(link) as links
        FROM job_postings
        GROUP BY title, keywords
        HAVING COUNT(*) > 1
    """)
    potential_duplicates = cursor.fetchall()

    return exact_duplicates, potential_duplicates


def delete_exact_duplicates(conn):
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM job_postings
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM job_postings
            GROUP BY title, link, keywords
        )
    """)
    deleted_count = cursor.rowcount
    conn.commit()
    return deleted_count


def delete_potential_duplicate(conn, id_to_keep, ids_to_delete):
    cursor = conn.cursor()
    placeholders = ",".join("?" for _ in ids_to_delete)
    cursor.execute(
        f"DELETE FROM job_postings WHERE id IN ({placeholders})", ids_to_delete
    )
    deleted_count = cursor.rowcount
    conn.commit()
    return deleted_count


def clean_dups(conn):
    exact_duplicates, potential_duplicates = check_duplicates(conn)

    print(f"Exact duplicates: {len(exact_duplicates)}")
    for dup in exact_duplicates:
        print(
            f"  Count: {dup[0]}, Title: {dup[1]}, Link: {dup[2]}, Keywords: {dup[3]}, IDs: {dup[4]}"
        )

    if exact_duplicates:
        confirm = input("Do you want to delete exact duplicates? (y/n): ").lower()
        if confirm == "y":
            deleted = delete_exact_duplicates(conn)
            print(f"Deleted {deleted} exact duplicate entries.")

    print(f"\nPotential duplicates: {len(potential_duplicates)}")
    for dup in potential_duplicates:
        print(f"  Title: {dup[0]}, Keywords: {dup[1]}")
        print(f"  IDs: {dup[2]}")
        print(f"  Links: {dup[3]}")
        print("---")

        confirm = input(
            "Do you want to delete potential duplicates? (y/n/s to skip): "
        ).lower()
        if confirm == "y":
            ids = [int(id) for id in dup[2].split(",")]
            id_to_keep = min(ids)  # Automatically keep the lowest ID
            ids_to_delete = [id for id in ids if id != id_to_keep]
            deleted = delete_potential_duplicate(conn, id_to_keep, ids_to_delete)
            print(f"Deleted {deleted} potential duplicate entries.")
        elif confirm == "s":
            continue


def delete_irrelevant_entries(conn):
    cursor = conn.cursor()

    # Delete entries with no keywords
    cursor.execute("DELETE FROM job_postings WHERE keywords IS NULL OR keywords = ''")
    no_keywords_deleted = cursor.rowcount

    conn.commit()

    return no_keywords_deleted


conn = connect_to_db("./job_postings.db")
clean_dups(conn)
delete_irrelevant_entries(conn)
conn.close()
