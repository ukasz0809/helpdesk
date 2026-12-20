import sqlite3
import csv

# --------------------------------
# Połaczenie z bazą
# --------------------------------

conn = sqlite3.connect("helpdesk.db")
cursor = conn.cursor()

# --------------------------------
# Tabele
# --------------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL
)
""")

conn.commit()

# --------------------------------
# Rejestracja uzytkownika
# --------------------------------

def register():
    print("\n[ Rejestracja ]")
    username = input("Podaj login: ")
    password = input("Podaj hasło: ")

    try:
        cursor.execute("""
        INSERT INTO users(username, password)
        VALUES(?, ?)
        """, (username, password))

        conn.commit()
        print("Konto zostało utworzone.")

    except sqlite3.IntegrityError:
        print("Użytkownik o takim loginie już istnieje.")

# --------------------------------
# Logowanie do systemu
# --------------------------------

def login():
    print("\n=[ Logowanie ]")
    username = input("Login: ")
    password = input("Hasło: ")

    cursor.execute("""
    SELECT *
    FROM users
    WHERE username = ?
    AND password = ?
    """, (username, password))

    user = cursor.fetchone()

    if user:
        print(f"\nWitaj {username}!")
        return username
    else:
        print("Błędny login lub hasło.")
        return None

# --------------------------------
# Dodaj nowe zgłoszenie
# --------------------------------

def add_ticket(current_user):
    print("\n[ Nowe zgłoszenie ]")
    subject = input("Temat zgłoszenia: ")
    description = input("Opis problemu: ")

    cursor.execute("""
    INSERT INTO tickets
    (username, subject, description, status)
    VALUES (?, ?, ?, ?)
    """, (
        current_user,
        subject,
        description,
        "Nowe"
    ))

    conn.commit()
    print("Zgłoszenie zostało dodane.")

# --------------------------------
# Aktualny stan zgłoszeń
# --------------------------------

def show_tickets():
    print("\n[ Lista zgłoszeń ]")
    cursor.execute("""
    SELECT *
    FROM tickets
    """)

    tickets = cursor.fetchall()

    if len(tickets) == 0:
        print("Brak zgłoszeń.")
        return

    for ticket in tickets:
        print("-" * 50)
        print(f"ID: {ticket[0]}")
        print(f"Użytkownik: {ticket[1]}")
        print(f"Temat: {ticket[2]}")
        print(f"Opis: {ticket[3]}")
        print(f"Status: {ticket[4]}")

# --------------------------------
# Zmiana statusu
# --------------------------------

def change_status():
    print("\n[ Zmiana statusu ]")
    ticket_id = input("Podaj ID zgłoszenia: ")

    print("\nDostępne statusy:")
    print("1 - Nowe")
    print("2 - W trakcie")
    print("3 - Zakończone")

    choice = input("Wybierz status: ")

    if choice == "1":
        status = "Nowe"
    elif choice == "2":
        status = "W trakcie"
    elif choice == "3":
        status = "Zakończone"
    else:
        print("Nieprawidłowy wybór.")
        return

    cursor.execute("""
    UPDATE tickets
    SET status = ?
    WHERE id = ?
    """, (status, ticket_id))

    conn.commit()
    print("Status został zmieniony.")

# --------------------------------
# Usuwanie zgłoszenia
# --------------------------------

def delete_ticket():
    print("\n[ Usuwanie zgłoszenia ]")
    ticket_id = input("Podaj ID zgłoszenia: ")

    cursor.execute("""
    DELETE FROM tickets
    WHERE id = ?
    """, (ticket_id,))

    conn.commit()
    print("Zgłoszenie zostało usunięte.")

# --------------------------------
# Wyszukiwanie zgłoszeń
# --------------------------------

def search_ticket():
    print("\n[ Wyszukiwanie zgłoszeń ]")
    phrase = input("Podaj frazę: ")

    cursor.execute("""
    SELECT *
    FROM tickets
    WHERE username LIKE ?
    OR subject LIKE ?
    """, (
        f"%{phrase}%",
        f"%{phrase}%"
    ))

    results = cursor.fetchall()

    if len(results) == 0:
        print("Nic nie znaleziono.")
        return

    print("\nWyniki wyszukiwania:")
    for ticket in results:
        print("-" * 50)
        print(f"ID: {ticket[0]}")
        print(f"Użytkownik: {ticket[1]}")
        print(f"Temat: {ticket[2]}")
        print(f"Opis: {ticket[3]}")
        print(f"Status: {ticket[4]}")


# --------------------------------
# Eksport zgłoszeń do pliku
# --------------------------------

def export_tickets():
    print("\n[ Eksport zgłoszeń do pliku ]")
    print("1. Eksportuj wszystkie zgłoszenia")
    print("2. Eksportuj przefiltrowane zgłoszenia (np. po statusie lub frazie)")
    
    choice = input("Wybierz opcję eksportu: ")

    tickets = []

    if choice == "1":
        # Pobieramy wszystkie zgłoszenia z bazy
        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

    elif choice == "2":
        # Pytamy użytkownika o frazę filtrującą
        filter_text = input("Podaj frazę do filtrowania (np. status 'Nowe' lub login użytkownika): ")
        
        cursor.execute("""
        SELECT * FROM tickets
        WHERE username LIKE ? OR subject LIKE ? OR status LIKE ?
        """, (f"%{filter_text}%", f"%{filter_text}%", f"%{filter_text}%"))
        
        tickets = cursor.fetchall()

    else:
        print("Nieprawidłowa opcja.")
        return

    if len(tickets) == 0:
        print("Brak danych do wyeksportowania dla podanych kryteriów.")
        return

    # Nazwa pliku docelowego
    filename = "raport_zgoszen.csv"

    # Zapis do pliku CSV
    # Używamy kodowania utf-8-sig, aby polskie znaki poprawnie otwierały się w programie Excel
    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";") # Używamy średnika, preferowanego w polskim Excelu
        
        # Zapisujemy nagłówek tabeli
        writer.writerow(["ID", "Użytkownik", "Temat", "Opis", "Status"])
        
        # Zapisujemy wszystkie wiersze pobrane z bazy
        writer.writerows(tickets)

    print(f"Sukces! Dane zostały wyeksportowane do pliku: {filename}")


# --------------------------------
# Menu Główne
# --------------------------------

def menu(current_user):

    while True:

        print("\n")
        print("--------------------------------")
        print("        Helpdesk v3")
        print("--------------------------------")
        print(f"Zalogowany: {current_user}")
        print("1. Dodaj zgłoszenie")
        print("2. Wyświetl zgłoszenia")
        print("3. Zmień status")
        print("4. Usuń zgłoszenie")
        print("5. Wyszukaj zgłoszenie")
        print("6. Eksportuj zgłoszenia do pliku")
        print("7. Wyloguj")

        choice = input("\nWybierz opcję: ")

        if choice == "1":
            add_ticket(current_user)

        elif choice == "2":
            show_tickets()

        elif choice == "3":
            change_status()

        elif choice == "4":
            delete_ticket()

        elif choice == "5":
            search_ticket()

        elif choice == "6":
            export_tickets()

        elif choice == "7":
            print("Wylogowano.")
            break

        else:
            print("Niepoprawna opcja.")


# --------------------------------
# Menu
# --------------------------------

def start():

    while True:

        print("\n")
        print("--------------------------------")
        print("    System helpdesk v3")
        print("--------------------------------")
        print("1. Logowanie")
        print("2. Rejestracja")
        print("3. Wyjście")

        choice = input("\nWybierz opcję: ")

        if choice == "1":
            user = login()
            if user:
                menu(user)

        elif choice == "2":
            register()

        elif choice == "3":
            print("Zamykanie programu...")
            break

        else:
            print("Nieprawidłowa opcja.")


# --------------------------------
# Start programu
# --------------------------------

start()

# Zamknięcie połączenia z bazą
conn.close()