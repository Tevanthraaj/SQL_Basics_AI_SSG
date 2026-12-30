# Name : Tevanthraaj P
# Reg no : 7376252AL234
# Project : Contact Book
def input_choice(prompt):
    while True:
        try:
            choice = int(input(prompt))
            if 1 <= choice <= 6:
                return choice
            else:
                print("Invalid choice. Please enter a number between 1 and 6.")
        except ValueError:
            print("Invalid input. Please enter a valid number.")
    
def input_phone_num(prompt):
    try:
        phone = input(prompt)
        if len(str(phone)) == 10 and str(phone).isdigit() and str(phone)[0] in ['6', '7', '8', '9']:
            return phone
        else:
            print("Invalid phone number. Please enter a 10-digit number.")
            return input_phone_num(prompt)
    except ValueError:
        print("Invalid input. Please enter a valid number.")
        return input_phone_num(prompt)

def input_email(prompt):
    email = input(prompt)
    if "@" in email and "." in email and email.count("@") == 1 :
        return email
    else:
        print("Invalid email format. Please enter a valid email address.")
        return input_email(prompt)

def input_group(prompt):
    print("Select a group for the contact:")
    print("1. Family")
    print("2. Friends")
    print("3. Work")
    print("4. collage")
    print("5. Other")
    try :
        group_choice = int(input(prompt))
        if group_choice == 1:
            return "Family"
        elif group_choice == 2:
            return "Friends"
        elif group_choice == 3:
            return "Work"
        elif group_choice == 4:
            return "collage"
        elif group_choice == 5:
            return "Other"
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")
            return input_group(prompt)
    except ValueError:
        print("Invalid input. Please enter a valid number.")
        return input_group(prompt)

def input_birth(prompt):
    while True:
        birth_date = input(prompt)
        try:
            year, month, day = map(int, birth_date.split('-'))
            if 1 <= month <= 12 and 1 <= day <= 31:
                return birth_date
            else:
                print("Invalid date. Please enter a valid date in YYYY-MM-DD format.")
        except ValueError:
            print("Invalid input. Please enter a valid date in YYYY-MM-DD format.")


def load():
    contacts = {}
    try:
        with open("contacts.txt", "r") as file:
            lines = file.readlines()[1:]  # Skip the header line
            for line in lines:
                name, phone, email, group, birthday = line.strip().split("|")
                contacts[phone] = {
                    "name": name,
                    "email": email,
                    "group": group,
                    "birthday": birthday
                }
    except FileNotFoundError:
        print("No contacts found. Starting with an empty contact book.")
    finally:
        return contacts

def add_contact():
    contact = load()
    name = input("Enter contact name: ")
    phone = input_phone_num("Enter contact phone number: ")
    email = input_email("Enter contact email: ")
    group = input_group("Enter contact group: ")
    birthday = input_birth("Enter contact birthday (YYYY-MM-DD): ")

    if phone in contact:
        print("Contact with this phone number already exists.")
        return add_contact()
    elif contact.get(phone) is None:
        with open("contacts.txt", "w") as file:
            file.write(f"Name|Phone|Email|Group|Birthday\n")
            file.write(f"{name}|{phone}|{email}|{group}|{birthday}\n")
        print("Contact added successfully.")
    else:
        with open("contacts.txt", "a") as file:
            file.write(f"{name}|{phone}|{email}|{group}|{birthday}\n")
        print("Contact added successfully.")

def view_contacts(date):
    contacts = load()
    if not contacts:
        print("No contacts found.")
        return

    print("\nContacts:")
    print(f"{'Name':<12}{'Phone':<15}{'Email':<25}{'Group':<12}{'Birthday':<12}")
    print("-" * 76)

    for phone, info in contacts.items():
        print(f"{info['name']:<12}{phone:<15}{info['email']:<25}{info['group']:<12}{info['birthday']:<12}")

    print("-" * 76)
    
    print(f"Upcoming birthdays from  {date} and within the next 30 days:")
    for phone,info in contacts.items():
        birthday = info['birthday']
        if (int(birthday[5:7]) ==1 and  int(date[5:7]) == 12) or (int(birthday[5:7]) == int(date[5:7]) and int(birthday[8:]) >= int(date[8:])) or (int(birthday[5:7]) == int(date[5:7])+1 and int(birthday[8:]) <= int(date[8:])):
            print(f"  🎂 {info['name']:<15} | Birthday: {birthday[5:]} | In {bithday_in(date, birthday)} days")

def bithday_in(date, bdate):
    today = int(date[8:])
    bday = int(bdate[8:])
    this_month = int(date[5:7])
    b_month = int(bdate[5:7])
    if this_month == b_month:
        return bday - today
    if int(date[5:7]) < 8:
        if int(date[5:7]) == 2:
            total_days = 28
        elif int(date[5:7])%2 ==0:
            total_days = 30
        else:
            total_days = 31
    elif int(date[5:7]) >= 8:
        if int(date[5:7])%2 == 0:
            total_days = 31
        else:
            total_days = 30
    return total_days - today + bday


def search_contact():
    contacts = load()
    if not contacts:
        print("No contacts found.")
        return

    search_term = input("Enter any part of contact name or phone number to search: ")
    found_contacts = {phone: info for phone, info in contacts.items() if search_term.lower() in info['name'].lower() or search_term in phone}

    if not found_contacts:
        print("No matching contacts found.")
        return

    print("\nMatching Contacts:")
    print(f"{'Name':<12}{'Phone':<15}{'Email':<25}{'Group':<12}{'Birthday':<12}")
    print("-" * 76)
    
    for phone, info in found_contacts.items():
        print(f"{info['name']:<12}{phone:<15}{info['email']:<25}{info['group']:<12}{info['birthday']:<12}")
    
    print("-" * 76)

def edit_contact():
    contacts = load()
    print("Editing a contact:")
    if not contacts:
        print("No contacts found.")
        return

    phone = input_phone_num("Enter the phone number of the contact to edit: ")
    if phone not in contacts:
        print("Contact not found.")
        return

    contact = contacts[phone]
    old_contact = contact.copy()  # Store the original contact for comparison
    print(f"Editing contact: {contact['name']}")

    name = input(f"Enter new name (leave blank to keep '{contact['name']}'): ") or contact['name']
    email_input = input(f"Enter new email (leave blank to keep '{contact['email']}'): ")

    if email_input == "":
        email = contact['email']
    else:
        email = input_email("Enter new email: ")    
    
    group_input = input(f"Enter new group (leave blank to keep '{contact['group']}'): ")

    if group_input == "":
        group = contact['group']
    else:
        group = input_group("Enter group choice (1-5): ")    
    birthday_input = input(f"Enter new birthday (YYYY-MM-DD, leave blank to keep '{contact['birthday']}'): ")

    if birthday_input == "":
        birthday = contact['birthday']
    else:
        birthday = input_birth("Enter new birthday (YYYY-MM-DD): ")
    

    contacts[phone] = {
        "name": name,
        "email": email,
        "group": group,
        "birthday": birthday
    }

    if  old_contact == contacts[phone]:
        print("No changes made to the contact.")
        return
    
    while True:
        save_choice = input("Do you want to save the changes? (y/n): ").lower()
        if save_choice == 'y':
            print("Saving changes...")
            with open("contacts.txt", "w") as file:
                file.write(f"Name|Phone|Email|Group|Birthday\n")
                for phone, info in contacts.items():
                    file.write(f"{info['name']}|{phone}|{info['email']}|{info['group']}|{info['birthday']}\n")

            print("Contact updated successfully.")
            break
        elif save_choice == 'n':
            print("Changes discarded.")
            return
        else:
            print("Invalid choice. Please enter 'y' or 'n'.")

def delete_contact():
    contacts = load()
    if not contacts:
        print("No contacts found.")
        return

    phone = input_phone_num("Enter the phone number of the contact to delete: ")
    if str(phone) not in contacts:
        print("Contact not found.")
        return

    contact = contacts[str(phone)]
    print(f"Deleting contact: {contact['name']}")

    while True:
        confirm_choice = input("Are you sure you want to delete this contact? (y/n): ").lower()
        if confirm_choice == 'y':
            del contacts[phone]
            with open("contacts.txt", "w") as file:
                file.write(f"Name|Phone|Email|Group|Birthday\n")
                for phone, info in contacts.items():
                    file.write(f"{info['name']}|{phone}|{info['email']}|{info['group']}|{info['birthday']}\n")
            print("Contact deleted successfully.")
            break
        elif confirm_choice == 'n':
            print("Deletion canceled.")
            return
        else:
            print("Invalid choice. Please enter 'y' or 'n'.")

def main(date):
    # Menu for the contact book application
    while True:
        print("\nContact Book Menu:")
        print("1. Add Contact")
        print("2. View Contacts")
        print("3. Search Contact")
        print("4. Edit Contact")
        print("5. Delete Contact")
        print("6. Exit")

        choice = input_choice("Enter your choice (1-6): ")

        if choice == 1:
            add_contact()
        elif choice == 2:
            view_contacts(date)
        elif choice == 3:
            search_contact()
        elif choice == 4:
            edit_contact()
        elif choice == 5:
            delete_contact()
        elif choice == 6:
            print("Exiting Contact Book...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    date = input_birth("Enter Today's date (YYYY-MM-DD): ")
    main(date)