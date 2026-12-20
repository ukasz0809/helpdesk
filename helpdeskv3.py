import sqlite3
import csv
import sys

# --------------------------------
# Funkcja do wpisywania hasła z gwiazdkami
# --------------------------------

def input_password(prompt="Hasło: "):
    print(prompt, end="", flush=True)
    password = ""
    
    if sys.platform == "win32":
        import msvcrt
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"): 
                print()
                break
            elif ch == "\x08": 
                if len(password) > 0:
                    password = password[:-1]
                    print("\b \b", end="", flush=True)
            elif ch == "\x03": 
                raise KeyboardInterrupt
            else:
                password += ch
                print("*", end="", flush=True)
    else:
        import tty
        import termios
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            while True:
                ch = sys.stdin.read(1)
                if ch in ("\r", "\n"):
                    print("\r")
                    break
                elif ch in ("\x7f", "\x08"): 
                    if len(password) > 0:
                        password = password[:-1]
                        print("\b \b", end="", flush=True)
                elif ch == "\x03":
                    raise KeyboardInterrupt
                else:
                    password += ch
                    print("*", end="", flush=True)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            
    return password

# --------------------------------
# Połączenie z bazą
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
# Rejestracja użytkownika
# --------------------------------

def register():
    print("\n[ Rejestracja ]")
    username = input("Podaj login: ")
    password = input_password("Podaj hasło: ")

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
    print("\n[ Logowanie ]")
    username = input("Login: ")
    password = input_password("Hasło: ")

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
        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

    elif choice == "2":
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

    filename = "raport_zgoszen.csv"

    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["ID", "Użytkownik", "Temat", "Opis", "Status"])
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

conn.close()
