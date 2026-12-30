import mysql.connector as sql
import streamlit as st
import datetime 

class frontend:
    def __init__(self):
        self.contact_book = ContactBook()

    def run(self):
        st.title("Contact Book")
        today = datetime.date.today().strftime("%Y-%m-%d")
        menu_options = [
            "Add Contact",
            "View Contacts",
            "Search Contact",
            "Edit Contact",
            "Delete Contact",
        ]
        choice = st.columns(1)[0].selectbox("Menu", list(menu_options))
        if choice == "Add Contact":
            self.add_contact()
        elif choice == "View Contacts":
            self.view_contacts(today)
        elif choice == "Search Contact":
            self.search_contact()
        elif choice == "Edit Contact":
            self.edit_contact()
        elif choice == "Delete Contact":
            self.delete_contact()


    def add_contact(self):
        st.subheader("Add Contact")
        name = st.text_input("Enter contact name:")
        # name_valid = name.strip()
        # if name_valid and name_valid.replace(" ", "").isalpha():
        #     return name_valid
        # st.error("Invalid name. Please enter a valid name.")
        if not name.replace(" ", "").isalpha():
            st.error("Invalid name. Please enter a valid name.")
            return
        phone = st.text_input("Enter contact phone:")
        if not phone and (len(phone) == 10 and phone.isdigit() and phone[0] in "6789"):
            st.error("Invalid phone number. Please enter a valid 10-digit number starting with 6, 7, 8 or 9.")
            return
        email = st.text_input("Enter contact email:")
        group = ("Select group:")
        birthday = st.date_input("Enter birthday (YYYY-MM-DD):")
        if st.button("Add Contact"):
            self.contact_book.add_contact(name, phone, email, group, birthday.strftime("%Y-%m-%d"))
            st.success("Contact added successfully.")
    
    def view_contacts(self, today):
        st.subheader("View Contacts")
        self.contact_book.view_contacts(today)
    
    def search_contact(self):
        st.subheader("Search Contact")
        search_term = st.text_input("Enter name or phone number to search:")
        if st.button("Search"):
            self.contact_book.search_contact(search_term)
            st.success("Contact found.")
    
    def edit_contact(self):
        st.subheader("Edit Contact")
        phone = st.text_input("Enter phone number of contact to edit:")
        if st.button("Search"):
            self.contact_book.edit_contact(phone)
            st.success("Contact updated successfully.")
    
    def delete_contact(self):
        st.subheader("Delete Contact")
        phone = st.text_input("Enter phone number to delete:")
        if st.button("Delete"):
            self.contact_book.delete_contact(phone)
            st.success("Contact deleted successfully.")
    


class Database:

    def __init__(self):
        self.connection = sql.connect(
            host="localhost",
            user="root",
            password="password",
            database="contact_book"
        )
        self.cursor = self.connection.cursor()

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(255) NOT NULL,
                phone VARCHAR(10) UNIQUE NOT NULL,
                email VARCHAR(255) ,
                contact_group VARCHAR(150),
                birthday DATE
            )
        """)
        self.connection.commit()

    def add_contact(self, name, phone, email,group, birthday):
        self.cursor.execute("""
            INSERT INTO contacts (name, phone, email, contact_group, birthday)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, phone, email, group, birthday))
        self.connection.commit()
    
    def get_all_contacts(self):
        self.cursor.execute("SELECT * FROM contacts")
        return self.cursor.fetchall()
    
    def update_contact(self, contact_id, name, phone, email,group, birthday):
        self.cursor.execute("""
            UPDATE contacts
            SET name = %s, phone = %s, email = %s, contact_group = %s, birthday = %s
            WHERE id = %s
        """, (name, phone, email, group, birthday, contact_id))
        self.connection.commit()
    
    def delete_contact(self, contact_id):
        self.cursor.execute("DELETE FROM contacts WHERE id = %s", (contact_id,))
        self.connection.commit()
    

    def close(self):
        self.connection.close()


class Contact:

    def __init__(self, name, phone, email, group, birthday):
        self.name = name
        self.phone = phone
        self.email = email
        self.group = group
        self.birthday = birthday

    def display(self):
        print(
            f"{self.name:<15}"
            f"{self.phone:<15}"
            f"{self.email:<25}"
            f"{self.group:<12}"
            f"{self.birthday:<12}"
        )

    def update(self, name, email, group, birthday):
        self.name = name
        self.email = email
        self.group = group
        self.birthday = birthday

class ContactBook:
    GROUPS = {
        "1": "Family",
        "2": "Friends",
        "3": "Work",
        "4": "College",
        "5": "Other"
    }

    def __init__(self):
        self.contacts = {}
        self.load_contacts()

    # ---------------- VALIDATION ----------------

    @staticmethod
    def input_choice(prompt, minimum, maximum):
        while True:
            try:
                choice = int(input(prompt))
                if minimum <= choice <= maximum:
                    return choice
                print(f"Enter a number between {minimum} and {maximum}.")
            except ValueError:
                print("Invalid input. Enter a valid number.")

    @staticmethod
    def input_phone(prompt):
        while True:
            phone = input(prompt).strip()
            if (
                len(phone) == 10
                and phone.isdigit()
                and phone[0] in "6789"
            ):
                return phone
            print("Invalid phone number. Enter a valid 10-digit number starting with 6, 7, 8 or 9.")

    @staticmethod
    def input_email(prompt):
        while True:
            email = input(prompt).strip()
            if (
                email.count("@") == 1
                and "." in email
                and email.index("@") > 0
                and email.index("@") < email.rindex(".")
                and " " not in email
            ):
                return email
            print("Invalid email format. Please enter a valid email address.")

    @classmethod
    def input_group(cls, prompt):
        while True:
            print("\nSelect a group:")
            for key, value in cls.GROUPS.items():
                print(f"{key}. {value}")
            choice = input(prompt).strip()
            if choice in cls.GROUPS:
                return cls.GROUPS[choice]
            print("Invalid choice. Please select between 1 and 5.")

    @staticmethod
    def input_birth(prompt):
        while True:
            birthday = input(prompt)
            try:
                year, month, day = map(int, birthday.split("-"))
                if len(birthday.split("-")) != 3:
                    raise ValueError
                if year < 1900 or not 1 <= month <= 12:
                    raise ValueError
                leap = (year % 400 == 0) or (
                    year % 4 == 0 and year % 100 != 0
                )
                days = [31, 29 if leap else 28, 31, 30, 31, 30,
                        31, 31, 30, 31, 30, 31]
                if 1 <= day <= days[month - 1]:
                    return birthday
                raise ValueError
            except ValueError:
                print("Invalid date. Enter a valid date in YYYY-MM-DD format.")

    @staticmethod
    def input_name(prompt):
        while True:
            name = input(prompt).strip()
            if name and name.replace(" ", "").isalpha():
                return name
            print("Invalid name. Please enter a valid name.")

    # ---------------- FILE HANDLING ----------------

    def load_contacts(self):
        try:
            database = Database()
            database.create_table()
            data = database.get_all_contacts()
            for row in data:
                contact_id, name, phone, email, group, birthday = row
                contact = Contact(name, phone, email, group, birthday)
                self.contacts[phone] = contact
            database.close()
        except sql.Error as e:
            print(f"Error loading contacts: {e}")
            print("No contacts found. Starting with an empty contact book.")

    def save_contacts(self):
        try:
            database = Database()
            database.create_table()
            for contact in self.contacts.values():
                database.add_contact(
                    contact.name,
                    contact.phone,
                    contact.email,
                    contact.group,
                    contact.birthday
                )
            database.close()
        except sql.Error as e:
            print(f"Error saving contacts: {e}")

    # ---------------- ADD CONTACT ----------------

    def add_contact(self):
        print("\n========== ADD CONTACT ==========")
        name = self.input_name("Enter contact name: ")
        phone = self.input_phone("Enter contact phone: ")
        if phone in self.contacts:
            print("Contact with this phone number already exists.")
            return
        email = self.input_email("Enter contact email: ")
        group = self.input_group("Enter group choice: ")
        birthday = self.input_birth(
            "Enter birthday (YYYY-MM-DD): "
        )
        contact = Contact(name, phone, email, group, birthday)
        self.contacts[phone] = contact
        self.save_contacts()
        print("Contact added successfully.")

    # ---------------- VIEW CONTACTS ----------------

    def view_contacts(self,today):
        if not self.contacts:
            print("No contacts found.")
            return
        print("\n========== CONTACTS ==========")
        print(
            f"{'Name':<15}"
            f"{'Phone':<15}"
            f"{'Email':<25}"
            f"{'Group':<12}"
            f"{'Birthday':<12}"
        )
        print("-" * 79)
        sorted_contacts = sorted(self.contacts.values(), key=lambda c: c.name.lower())
        for contact in sorted_contacts:
            contact.display()
        print("-" * 79)
        self.upcoming_birthdays(today)

    # ---------------- BIRTHDAY REMINDERS ----------------

    @staticmethod
    def birthday_in(today, birthday):

        ty, tm, td = map(int, today.split("-"))
        by, bm, bd = map(int, birthday.split("-"))

        month_days = [31, 28, 31, 30, 31, 30,
                      31, 31, 30, 31, 30, 31]

        # Check leap year
        if (ty % 400 == 0) or (ty % 4 == 0 and ty % 100 != 0):
            month_days[1] = 29

        # Handle February 29 birthdays
        if bm == 2 and bd == 29 and month_days[1] == 28:
            bd = 28

        # Calculate birthday in current year
        days = sum(month_days[:bm - 1]) + bd

        # Calculate today's day number
        today_days = sum(month_days[:tm - 1]) + td

        remaining = days - today_days

        if remaining < 0:
            remaining += sum(month_days)

        return remaining

    def upcoming_birthdays(self,today):
        # today = input("Enter today's date (YYYY-MM-DD): ")
        print("\n========== UPCOMING BIRTHDAYS ==========")
        print("Birthdays within the next 30 days:")
        print("-" * 60)

        found = False

        for contact in self.contacts.values():
            days = self.birthday_in(today, contact.birthday)
            if 0 <= days <= 30:
                print(
                    f"🎂 {contact.name:<18} | "
                    f"Birthday: {contact.birthday[5:]} | "
                    f"In {days:>2} days"
                )
                found = True

        if not found:
            print("No upcoming birthdays.")
        print("-" * 60)

    # ---------------- SEARCH CONTACT ----------------

    def search_contact(self):
        if not self.contacts:
            print("No contacts found.")
            return
        search_term = input(
            "Enter name or phone number to search: "
        ).strip().lower()
        found = False
        print("\n========== SEARCH RESULTS ==========")
        for contact in self.contacts.values():
            if (
                search_term in contact.name.lower()
                or search_term in contact.phone
            ):
                contact.display()
                found = True
        if not found:
            print("No matching contacts found.")

    # ---------------- EDIT CONTACT ----------------

    def edit_contact(self):
        if not self.contacts:
            print("No contacts found.")
            return
        print("\n========== EDIT CONTACT ==========")
        phone = self.input_phone(
            "Enter phone number of contact to edit: "
        )
        if phone not in self.contacts:
            print("Contact not found.")
            return
        contact = self.contacts[phone]
        print(f"\nEditing contact: {contact.name}")
        name_input = input(
            f"New name (leave blank to keep '{contact.name}'): "
        ).strip()
        if name_input:
            while True:
                if name_input.replace(" ", "").isalpha():
                    name = name_input
                    break
                print("Invalid name.")
                name_input = input("Enter new name: ").strip()
        else:
            name = contact.name
        email_input = input(
            f"New email (leave blank to keep '{contact.email}'): "
        ).strip()
        if email_input:
            while True:
                if (
                    email_input.count("@") == 1
                    and "." in email_input
                    and email_input.index("@") > 0
                    and email_input.index("@") < email_input.rindex(".")
                    and " " not in email_input
                ):
                    email = email_input
                    break
                print("Invalid email format.")
                email_input = input("Enter new email: ").strip()
        else:
            email = contact.email
        group_input = input(
            f"New group (leave blank to keep '{contact.group}'): "
        ).strip()
        if group_input:
            group = self.input_group("Enter group choice: ")
        else:
            group = contact.group
        birthday_input = input(
            f"New birthday (leave blank to keep '{contact.birthday}'): "
        ).strip()
        if birthday_input:
            birthday = self.input_birth("Enter new birthday (YYYY-MM-DD): ")
        else:
            birthday = contact.birthday
        if (
            name == contact.name
            and email == contact.email
            and group == contact.group
            and birthday == contact.birthday
        ):
            print("No changes made.")
            return
        while True:
            save_choice = input(
                "Do you want to save changes? (y/n): "
            ).lower().strip()
            if save_choice == "y":
                contact.update(
                    name, email, group, birthday
                )
                self.save_contacts()
                print("Contact updated successfully.")
                break
            elif save_choice == "n":
                print("Changes discarded.")
                break
            else:
                print("Invalid choice. Enter y or n.")

    # ---------------- DELETE CONTACT ----------------

    def delete_contact(self):
        if not self.contacts:
            print("No contacts found.")
            return
        phone = self.input_phone(
            "Enter phone number to delete: "
        )
        if phone not in self.contacts:
            print("Contact not found.")
            return
        contact = self.contacts[phone]
        print(f"Deleting contact: {contact.name}")
        while True:
            choice = input(
                "Are you sure you want to delete? (y/n): "
            ).lower().strip()
            if choice == "y":
                del self.contacts[phone]
                self.save_contacts()
                print("Contact deleted successfully.")
                break
            elif choice == "n":
                print("Deletion cancelled.")
                break
            else:
                print("Invalid choice. Enter y or n.")

    # ---------------- MAIN MENU ----------------

    def menu(self):
        today = datetime.date.today().strftime("%Y-%m-%d")
        while True:
            print("\n========== CONTACT BOOK ==========")
            print("1. Add Contact")
            print("2. View Contacts")
            print("3. Search Contact")
            print("4. Edit Contact")
            print("5. Delete Contact")
            print("6. Exit")
            choice = self.input_choice(
                "Enter your choice (1-6): ", 1, 6
            )
            if choice == 1:
                self.add_contact()
            elif choice == 2:
                self.view_contacts(today)
            elif choice == 3:
                self.search_contact()
            elif choice == 4:
                self.edit_contact()
            elif choice == 5:
                self.delete_contact()
            elif choice == 6:
                print("Exiting Contact Book...")
                break

# ---------------- MAIN PROGRAM ----------------

if __name__ == "__main__":
    # contact_book = ContactBook()
    # contact_book.menu()
    frontend_app = frontend()
    frontend_app.run()
