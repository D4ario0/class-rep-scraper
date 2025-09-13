import sqlite3


def insert_job_posting(cursor, title, link, keywords):
    cursor.execute(
        """
        INSERT INTO job_postings (title, link, keywords)
        VALUES (?, ?, ?)
        """,
        (title, link, keywords),
    )


def update_job_posting(cursor, id, field, new_value):
    field_names = {1: "title", 2: "link", 3: "keywords"}
    field_name = field_names.get(field)
    if field_name:
        cursor.execute(
            f"""
            UPDATE job_postings
            SET {field_name} = ?
            WHERE id = ?
            """,
            (new_value, id),
        )
        return cursor.rowcount > 0
    return False


def main():
    conn = sqlite3.connect("job_postings.db")
    cursor = conn.cursor()

    while True:
        print("Choose an option:")
        print("1. Insert a new job posting")
        print("2. Update an existing job posting")
        print("q. Quit")
        choice = input("Enter your choice (1, 2, or 'q'): ")

        if choice.lower() == "q":
            break
        elif choice == "1":
            title = input("Enter job title: ")
            link = input("Enter job link: ")
            keywords = input("Enter keywords (comma-separated): ")

            insert_job_posting(cursor, title, link, keywords)
            print("Job posting added successfully!\n")
        elif choice == "2":
            id_input = input("Enter job posting ID to update: ")
            try:
                id = int(id_input)
            except ValueError:
                print("Invalid ID. Please enter a number.")
                continue

            print("Which field do you want to update?")
            print("1. Title")
            print("2. Link")
            print("3. Keywords")
            field_input = input("Enter your choice (1, 2, or 3): ")

            try:
                field = int(field_input)
                if field not in [1, 2, 3]:
                    raise ValueError
            except ValueError:
                print("Invalid choice. Please enter 1, 2, or 3.")
                continue

            new_value = input("Enter the new value: ")

            if update_job_posting(cursor, id, field, new_value):
                print("Job posting updated successfully!")
            else:
                print("Failed to update job posting. Make sure the ID exists.")
            print()  # Empty line for readability
        else:
            print("Invalid choice. Please enter 1, 2, or 'q'.")

    conn.commit()
    conn.close()
    print("Program ended. All changes have been saved.")


if __name__ == "__main__":
    main()
