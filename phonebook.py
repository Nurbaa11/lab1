"""Console phonebook (LAB11). Menu and prompts only; SQL lives in phonebook_repo."""

import csv

from tabulate import tabulate

from phonebook_repo import COLUMNS, PhonebookRepository

HEADERS = ["ID", "Name", "Surname", "Phone"]

MENU = """
    List of the commands:
    1. Type "i" or "I" in order to INSERT data to the table.
    2. Type "q" or "Q" in order to make specific QUERY in the table.
    3. Type "d" or "D" in order to DELETE data from the table.
    4. Type "s" or "S" in order to see the values in the table.
    5. Type "f" or "F" in order to close the program.
    6. Type "8" in order to see all informations about person.
    7. Type "9" in order to add many users by one running code.
    8. Type "p" in order to query with pagination.
    """


def connect():
    import psycopg2

    return psycopg2.connect(host="localhost", dbname="pp2", user="postgres",
                            password="postgres", port=5432)


def all_records(repo):
    n = input("Input 'name' or 'surname' to search by it, "
              "or anything else to search by phone: ")
    if n.lower() == "name":
        rows = repo.search_name_prefix(input("input the name: "))
    elif n.lower() == "surname":
        rows = repo.search_surname_prefix(input("input the surname: "))
    else:
        rows = repo.search_phone_prefix(input("Input the number: "))
    for row in rows:
        print(row)


def call_insert(repo, conn):
    num = int(input("How many users do you want to add? "))
    for i in range(num):
        print(f"\nUser {i+1}:")
        name = input("name: ")
        surname = input("surname: ")
        phone = input("phone: ")
        repo.add(name, surname, phone)
        conn.commit()
        print("Inserted successfully.")


def query_pagination(repo):
    try:
        page_size = int(input("Enter how many records per page (limit): "))
        page_number = int(input("Enter page number: "))

        offset = (page_number - 1) * page_size
        rows = repo.page(page_size, offset)

        if rows:
            print(tabulate(rows, headers=HEADERS, tablefmt="grid"))
        else:
            print("Not found on this page.")
    except ValueError:
        print("Please enter valid integers for page size and number.")


def insert_data(repo):
    print('Type "csv" or "con" to choose option between uploading csv file '
          'or typing from console: ')
    method = input().lower()
    if method == "con":
        name = input("Name: ")
        surname = input("Surname: ")
        phone = input("Phone: ")
        repo.add(name, surname, phone)
    elif method == "csv":
        filepath = input("Enter a file path with proper extension: ")
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # Skip the header row
            repo.add_rows(reader)


def delete_data(repo, conn):
    phone = input('Type phone number which you want to delete: ')
    repo.delete_by_phone(phone)
    conn.commit()


def query_data(repo):
    column = input("Type the column to search by (user_id, name, surname, phone): ")
    value = input(f"Type {column} of the user: ")
    try:
        rows = repo.find_by_column(column, value)
    except ValueError:
        print("Unknown column. Use one of: " + ", ".join(COLUMNS))
        return
    print(tabulate(rows, headers=HEADERS))


def display_data(repo):
    rows = repo.all()
    print(tabulate(rows, headers=HEADERS, tablefmt='fancy_grid'))


def run_menu(repo, conn):
    while True:
        print(MENU)
        command = input().lower()

        if command == "i":
            insert_data(repo)
        elif command == "8":
            all_records(repo)
        elif command == "9":
            call_insert(repo, conn)
        elif command == "d":
            delete_data(repo, conn)
        elif command == "q":
            query_data(repo)
        elif command == "s":
            display_data(repo)
        elif command == "p":
            query_pagination(repo)
        elif command == "f":
            break


def main(conn=None):
    conn = conn or connect()
    repo = PhonebookRepository(conn)
    repo.create_table()
    try:
        run_menu(repo, conn)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
