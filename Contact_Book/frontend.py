import os
import time
import re
from datetime import date, datetime

import mysql.connector
from mysql.connector import Error
import streamlit as st


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Contact Book",
    page_icon="📒",
    layout="wide"
)

GROUPS = ["Family", "Friends", "Work", "College", "Other"]


# =========================================================
# DATABASE
# =========================================================

class Database:
    """
    Handles MySQL operations.

    Configure these environment variables before running:
        DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

    Defaults match the local settings in the original project.
    """

    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "password")
        self.database = os.getenv("DB_NAME", "contact_book")

    def connect(self, include_database=True):
        config = {
            "host": self.host,
            "user": self.user,
            "password": self.password,
        }

        if include_database:
            config["database"] = self.database

        return mysql.connector.connect(**config)

    def create_database_and_table(self):
        connection = None
        cursor = None

        try:
            connection = self.connect(include_database=False)
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database}`")
            cursor.execute(f"USE `{self.database}`")

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    phone VARCHAR(10) NOT NULL UNIQUE,
                    email VARCHAR(255) NOT NULL,
                    contact_group VARCHAR(150),
                    birthday DATE NOT NULL
                )
            """)
            connection.commit()
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()

    def get_all_contacts(self):
        connection = self.connect()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT id, name, phone, email, contact_group, birthday
                FROM contacts
                ORDER BY name
            """)
            return cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

    def add_contact(self, name, phone, email, group, birthday):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO contacts
                    (name, phone, email, contact_group, birthday)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, phone, email, group, birthday))
            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def update_contact(self, contact_id, name, email, group, birthday):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                UPDATE contacts
                SET name = %s,
                    email = %s,
                    contact_group = %s,
                    birthday = %s
                WHERE id = %s
            """, (name, email, group, birthday, contact_id))
            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def delete_contact(self, contact_id):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "DELETE FROM contacts WHERE id = %s",
                (contact_id,)
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()


# =========================================================
# CONTACT MODEL
# =========================================================

class Contact:
    def __init__(self, contact_id, name, phone, email, group, birthday):
        self.id = contact_id
        self.name = name
        self.phone = phone
        self.email = email
        self.group = group
        self.birthday = birthday


# =========================================================
# CONTACT BOOK / BUSINESS LOGIC
# =========================================================

class ContactBook:
    GROUPS = GROUPS

    def __init__(self, database):
        self.database = database

    @staticmethod
    def validate_name(name):
        name = name.strip()
        if not name or not name.replace(" ", "").isalpha():
            return False, "Enter a valid name using letters and spaces only."
        return True, ""

    @staticmethod
    def validate_phone(phone):
        phone = phone.strip()
        if (
            len(phone) != 10
            or not phone.isdigit()
            or phone[0] not in "6789"
        ):
            return False, (
                "Enter a valid 10-digit mobile number starting with "
                "6, 7, 8 or 9."
            )
        return True, ""

    @staticmethod
    def validate_email(email):
        email = email.strip()
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.match(pattern, email):
            return False, "Enter a valid email address."

        return True, ""

    @staticmethod
    def birthday_in(today, birthday):
        """
        Number of days until the next birthday.
        February 29 is treated as February 28 in non-leap years.
        """
        if isinstance(today, datetime):
            today = today.date()

        if isinstance(birthday, datetime):
            birthday = birthday.date()

        year = today.year

        try:
            next_birthday = date(year, birthday.month, birthday.day)
        except ValueError:
            next_birthday = date(year, 2, 28)

        if next_birthday < today:
            year += 1
            try:
                next_birthday = date(year, birthday.month, birthday.day)
            except ValueError:
                next_birthday = date(year, 2, 28)

        return (next_birthday - today).days

    def get_contacts(self):
        return self.database.get_all_contacts()

    def add_contact(self, name, phone, email, group, birthday):
        valid, message = self.validate_name(name)
        if not valid:
            raise ValueError(message)

        valid, message = self.validate_phone(phone)
        if not valid:
            raise ValueError(message)

        valid, message = self.validate_email(email)
        if not valid:
            raise ValueError(message)

        if group not in self.GROUPS:
            raise ValueError("Select a valid contact group.")

        self.database.add_contact(
            name.strip(),
            phone.strip(),
            email.strip(),
            group,
            birthday
        )

    def update_contact(self, contact_id, name, email, group, birthday):
        valid, message = self.validate_name(name)
        if not valid:
            raise ValueError(message)

        valid, message = self.validate_email(email)
        if not valid:
            raise ValueError(message)

        if group not in self.GROUPS:
            raise ValueError("Select a valid contact group.")

        self.database.update_contact(
            contact_id,
            name.strip(),
            email.strip(),
            group,
            birthday
        )

    def delete_contact(self, contact_id):
        self.database.delete_contact(contact_id)

    def search_contacts(self, search_term):
        search_term = search_term.strip().lower()

        if not search_term:
            return []

        contacts = self.get_contacts()

        return [
            contact for contact in contacts
            if search_term in contact["name"].lower()
            or search_term in contact["phone"]
            or search_term in contact["contact_group"].lower()
        ]

    def upcoming_birthdays(self, contacts, days=30):
        today = date.today()
        upcoming = []

        for contact in contacts:
            birthday = contact["birthday"]
            remaining = self.birthday_in(today, birthday)

            if remaining <= days:
                upcoming.append({
                    "Name": contact["name"],
                    "Birthday": birthday.strftime("%d %b"),
                    "Days remaining": remaining,
                    "Phone": contact["phone"],
                })

        return sorted(upcoming, key=lambda item: item["Days remaining"])


# =========================================================
# DISPLAY HELPERS
# =========================================================

def contact_rows(contacts):
    rows = []

    for contact in contacts:
        birthday = contact["birthday"]

        if isinstance(birthday, datetime):
            birthday = birthday.date()

        rows.append({
            "Name": contact["name"],
            "Phone": contact["phone"],
            "Email": contact["email"],
            "Group": contact["contact_group"],
            "Birthday": birthday.strftime("%Y-%m-%d"),
        })

    return rows


def show_database_error(error):
    st.error(f"Database error: {error}")
    st.info(
        "Check that MySQL Server is running and that the database "
        "credentials in this file match your MySQL setup."
    )


# =========================================================
# STREAMLIT UI
# =========================================================

def show_add_contact(contact_book):
    st.subheader("➕ Add Contact")

    with st.form("add_contact_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Contact name *")
            phone = st.text_input("Phone number *", max_chars=10)
            email = st.text_input("Email address *")

        with col2:
            group = st.selectbox("Contact group", GROUPS)
            birthday = st.date_input(
                "Birthday",
                value=date(2000, 1, 1),
                min_value=date(1900, 1, 1)
            )

        submitted = st.form_submit_button(
            "Add Contact",
            type="primary",
            use_container_width=True
        )

    if submitted:
        try:
            contact_book.add_contact(name, phone, email, group, birthday)
            st.error("Contact added successfully.")
            st.info("You can view the contact in the 'View Contacts' section.")
            time.sleep(3)  # Optional: Pause for a moment before rerunning
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except Error as error:
            if error.errno == 1062:
                st.error("A contact with this phone number already exists.")
            else:
                show_database_error(error)


def show_view_contacts(contact_book):
    st.subheader("👥 View Contacts")

    contact = contact_book.get_contacts()
    contacts = sorted(contact, key=lambda c: c["name"].lower())

    if not contacts:
        st.info("No contacts found. Add a contact to get started.")
        return

    col1, col2 = st.columns(2)
    col1.metric("Total contacts", len(contacts))
    col2.metric(
        "Contact groups",
        len({contact["contact_group"] for contact in contacts})
    )

    st.dataframe(
        contact_rows(contacts),
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.subheader("🎂 Upcoming Birthdays")
    st.caption("Birthdays occurring within the next 30 days.")

    upcoming = contact_book.upcoming_birthdays(contacts, days=30)

    if upcoming:
        st.dataframe(
            upcoming,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No upcoming birthdays in the next 30 days.")


def show_search_contact(contact_book):
    st.subheader("🔎 Search Contact")

    search_term = st.text_input(
        "Search by name or phone number",
        placeholder="Type a name or phone number..."
    )

    if search_term.strip():
        matches = contact_book.search_contacts(search_term)

        if matches:
            st.success(f"Found {len(matches)} matching contact(s).")
            st.dataframe(
                contact_rows(matches),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("No matching contacts found.")
    else:
        st.caption("Enter a name or phone number to search.")


def show_edit_contact(contact_book):
    st.subheader("✏️ Edit Contact")

    contacts = contact_book.get_contacts()

    if not contacts:
        st.info("No contacts available to edit.")
        return

    options = {
        f'{contact["name"]} — {contact["phone"]}': contact
        for contact in contacts
    }

    selected_label = st.selectbox(
        "Select the contact to edit",
        list(options.keys()),
        key="edit_contact_selection"
    )

    selected = options[selected_label]
    current_group = selected["contact_group"]

    if current_group not in GROUPS:
        current_group = "Other"

    with st.form("edit_contact_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input(
                "Name",
                value=selected["name"]
            )
            phone = st.text_input(
                "Phone number (not editable)",
                value=selected["phone"],
                disabled=True
            )
            email = st.text_input(
                "Email",
                value=selected["email"]
            )

        with col2:
            group = st.selectbox(
                "Group",
                GROUPS,
                index=GROUPS.index(current_group)
            )
            birthday = st.date_input(
                "Birthday",
                value=selected["birthday"],
                min_value=date(1900, 1, 1)
            )

        submitted = st.form_submit_button(
            "Save Changes",
            type="primary",
            use_container_width=True
        )

    if submitted:
        try:
            contact_book.update_contact(
                selected["id"],
                name,
                email,
                group,
                birthday
            )
            st.success("Contact updated successfully.")
            time.sleep(3)  # Optional: Pause for a moment before rerunning
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except Error as error:
            show_database_error(error)


def show_delete_contact(contact_book):
    st.subheader("🗑️ Delete Contact")

    contacts = contact_book.get_contacts()

    if not contacts:
        st.info("No contacts available to delete.")
        return

    options = {
        f'{contact["name"]} — {contact["phone"]}': contact
        for contact in contacts
    }

    selected_label = st.selectbox(
        "Select the contact to delete",
        list(options.keys()),
        key="delete_contact_selection"
    )

    selected = options[selected_label]

    st.warning(
        f'You are about to delete **{selected["name"]}** '
        f'({selected["phone"]}). This action cannot be undone.'
    )

    with st.form("delete_contact_form"):
        confirm = st.checkbox("I confirm that I want to delete this contact.")
        submitted = st.form_submit_button(
            "Delete Contact",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not confirm:
            st.error("Please confirm before deleting the contact.")
        else:
            try:
                contact_book.delete_contact(selected["id"])
                st.success("Contact deleted successfully.")
                st.rerun()
            except Error as error:
                show_database_error(error)


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

def main():
    st.title("📒 Contact Book")
    st.caption("Manage contacts, search records and track upcoming birthdays.")

    database = Database()

    try:
        database.create_database_and_table()
        contact_book = ContactBook(database)

        with st.sidebar:
            st.header("Navigation")
            choice = st.radio(
                "Choose an operation",
                [
                    "Add Contact",
                    "View Contacts",
                    "Search Contact",
                    "Edit Contact",
                    "Delete Contact",
                ]
            )

            st.divider()
            st.caption("Contact Book · Python + Streamlit + MySQL")

        if choice == "Add Contact":
            show_add_contact(contact_book)

        elif choice == "View Contacts":
            show_view_contacts(contact_book)

        elif choice == "Search Contact":
            show_search_contact(contact_book)

        elif choice == "Edit Contact":
            show_edit_contact(contact_book)

        elif choice == "Delete Contact":
            show_delete_contact(contact_book)

    except Error as error:
        show_database_error(error)


if __name__ == "__main__":
    main()
