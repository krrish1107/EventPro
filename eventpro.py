# EventPro - Event Registration & Management System

import csv
import json
import os
from datetime import datetime


# ==========================================================
# COMMON PART (all 4 members should understand this)
# ==========================================================

events = {}          # event_id -> details of that event
participants = {}    # participant_id -> name and contact
registrations = []   # list of who registered for which event


def input_text(message):
    text = input(message).strip()
    while text == "":
        print("This cannot be empty.")
        text = input(message).strip()
    return text


def input_number(message):
    number = input(message).strip()
    while not number.isdecimal():
        print("Please enter a number (0 or more).")
        number = input(message).strip()
    return int(number)


def input_date(message):
    while True:
        date = input(message).strip()
        try:
            real_date = datetime.strptime(date, "%Y-%m-%d")
            return real_date.strftime("%Y-%m-%d")
        except ValueError:
            print("Wrong date. Use YYYY-MM-DD, like 2027-01-15")


def count_registrations(event_id):
    count = 0
    for r in registrations:
        if r["event_id"] == event_id:
            count = count + 1
    return count


def show_event(event_id):
    e = events[event_id]
    seats_left = e["capacity"] - count_registrations(event_id)
    print("ID:", event_id, "| Name:", e["name"], "| Date:", e["date"])
    print("   Venue:", e["venue"], "| Category:", e["category"])
    print("   Capacity:", e["capacity"], "| Seats left:", seats_left, "| Fee:", e["fee"])


# ==========================================================
# PART A STARTS : EVENT MANAGEMENT (Member 1)
# ==========================================================

def add_event():
    event_id = input_text("Event ID: ").upper()
    if event_id in events:
        print("This Event ID already exists.")
        return
    name = input_text("Event Name: ")
    date = input_date("Date (YYYY-MM-DD): ")
    venue = input_text("Venue: ")
    category = input_text("Category: ").title()
    capacity = input_number("Maximum Capacity: ")
    fee = input_number("Registration Fee: ")
    events[event_id] = {"name": name, "date": date, "venue": venue,
                        "category": category, "capacity": capacity, "fee": fee}
    save_data()
    print("Event added.")


def display_events():
    if len(events) == 0:
        print("No events found.")
    for event_id in events:
        show_event(event_id)


def search_event():
    word = input_text("Enter Event ID or name: ").lower()
    found = False
    for event_id in events:
        name = events[event_id]["name"].lower()
        if word == event_id.lower() or word in name:
            show_event(event_id)
            found = True
    if not found:
        print("No matching event.")


def update_event():
    event_id = input_text("Event ID to update: ").upper()
    if event_id not in events:
        print("Event not found.")
        return
    e = events[event_id]
    print("Press Enter to keep the old value.")

    name = input("New name: ").strip()
    if name != "":
        e["name"] = name

    venue = input("New venue: ").strip()
    if venue != "":
        e["venue"] = venue

    category = input("New category: ").strip()
    if category != "":
        e["category"] = category.title()

    answer = input("Change date? (yes/no): ").lower()
    if answer == "yes":
        e["date"] = input_date("New date (YYYY-MM-DD): ")

    answer = input("Change capacity? (yes/no): ").lower()
    if answer == "yes":
        capacity = input_number("New capacity: ")
        if capacity < count_registrations(event_id):
            print("Not changed. More people have already registered.")
        else:
            e["capacity"] = capacity

    answer = input("Change fee? (yes/no): ").lower()
    if answer == "yes":
        e["fee"] = input_number("New fee: ")

    save_data()
    print("Event updated.")


def delete_event():
    global registrations
    event_id = input_text("Event ID to delete: ").upper()
    if event_id not in events:
        print("Event not found.")
        return
    del events[event_id]

    # also remove the registrations of the deleted event
    remaining = []
    for r in registrations:
        if r["event_id"] != event_id:
            remaining.append(r)
    registrations = remaining

    save_data()
    print("Event deleted.")


def upcoming_events():
    today = datetime.now().strftime("%Y-%m-%d")
    found = False
    for event_id in events:
        if events[event_id]["date"] >= today:
            show_event(event_id)
            found = True
    if not found:
        print("No upcoming events.")


def event_menu():
    while True:
        print("\n--- A. EVENT MANAGEMENT ---")
        print("1.Add  2.Display  3.Search  4.Update  5.Delete  6.Upcoming  0.Back")
        choice = input("Choice: ")
        if choice == "1":
            add_event()
        elif choice == "2":
            display_events()
        elif choice == "3":
            search_event()
        elif choice == "4":
            update_event()
        elif choice == "5":
            delete_event()
        elif choice == "6":
            upcoming_events()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

# ==================== PART A ENDS =========================


# ==========================================================
# PART B STARTS : PARTICIPANT REGISTRATION (Member 2)
# ==========================================================

def add_participant():
    pid = input_text("Participant ID: ").upper()
    if pid in participants:
        print("This Participant ID already exists.")
        return
    name = input_text("Name: ")
    contact = input_text("Contact Number (10 digits): ")
    while len(contact) != 10 or not contact.isdecimal():
        print("Contact number must be 10 digits.")
        contact = input_text("Contact Number (10 digits): ")
    participants[pid] = {"name": name, "contact": contact}
    save_data()
    print("Participant added.")


def find_registration(pid, event_id):
    for r in registrations:
        if r["participant_id"] == pid and r["event_id"] == event_id:
            return r
    return None


def register_for_event():
    pid = input_text("Participant ID: ").upper()
    if pid not in participants:
        print("Participant not found. Add the participant first.")
        return
    event_id = input_text("Event ID: ").upper()
    if event_id not in events:
        print("Event not found.")
        return

    # prevent duplicate registration
    if find_registration(pid, event_id) is not None:
        print("Already registered for this event.")
        return

    # check seat availability
    if count_registrations(event_id) >= events[event_id]["capacity"]:
        print("Sorry, the event is full.")
        return

    fee = events[event_id]["fee"]
    print("Registration fee:", fee)
    answer = input("Is the fee paid? (yes/no): ").lower()
    if answer == "yes":
        status = "Paid"
    else:
        status = "Pending"

    registrations.append({"participant_id": pid, "event_id": event_id,
                          "fee": fee, "status": status})
    save_data()
    print("Registration successful.")


def mark_paid():
    pid = input_text("Participant ID: ").upper()
    event_id = input_text("Event ID: ").upper()
    r = find_registration(pid, event_id)
    if r is None:
        print("Registration not found.")
    else:
        r["status"] = "Paid"
        save_data()
        print("Payment recorded.")


def cancel_registration():
    pid = input_text("Participant ID: ").upper()
    event_id = input_text("Event ID: ").upper()
    r = find_registration(pid, event_id)
    if r is None:
        print("Registration not found.")
    else:
        registrations.remove(r)
        save_data()
        seats_left = events[event_id]["capacity"] - count_registrations(event_id)
        print("Registration cancelled. Seats left:", seats_left)


def participant_menu():
    while True:
        print("\n--- B. PARTICIPANT REGISTRATION ---")
        print("1.Add Participant  2.Register for Event  3.Mark Paid  4.Cancel  0.Back")
        choice = input("Choice: ")
        if choice == "1":
            add_participant()
        elif choice == "2":
            register_for_event()
        elif choice == "3":
            mark_paid()
        elif choice == "4":
            cancel_registration()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

# ==================== PART B ENDS =========================


# ==========================================================
# PART C STARTS : EVENT ANALYTICS (Member 3)
# ==========================================================

def get_popular_list():
    # makes a list like [[count, event_id], ...] with highest count first
    result = []
    for event_id in events:
        result.append([count_registrations(event_id), event_id])
    result.sort(reverse=True)
    return result


def top_three():
    result = get_popular_list()
    print("Top 3 popular events:")
    for item in result[:3]:
        print(events[item[1]]["name"], "-", item[0], "registrations")


def total_revenue():
    paid = 0
    pending = 0
    for r in registrations:
        if r["status"] == "Paid":
            paid = paid + r["fee"]
        else:
            pending = pending + r["fee"]
    print("Total revenue collected:", paid)
    print("Pending payments:", pending)


def maximum_participation():
    result = get_popular_list()
    if len(result) == 0 or result[0][0] == 0:
        print("No registrations yet.")
        return
    highest = result[0][0]
    print("Events with maximum participation:")
    for item in result:
        if item[0] == highest:
            print(events[item[1]]["name"], "-", highest)


def average_registrations():
    if len(events) == 0:
        print("No events found.")
    else:
        average = len(registrations) / len(events)
        print("Average registrations per event:", round(average, 2))


def category_participation():
    totals = {}
    for event_id in events:
        category = events[event_id]["category"]
        if category not in totals:
            totals[category] = 0
        totals[category] = totals[category] + count_registrations(event_id)
    print("Category-wise participation:")
    for category in totals:
        print(category, ":", totals[category])


def low_registration():
    print("Events with less than half the seats filled:")
    for event_id in events:
        count = count_registrations(event_id)
        capacity = events[event_id]["capacity"]
        if count < capacity / 2:
            print(events[event_id]["name"], "-", count, "of", capacity)


def analytics_menu():
    while True:
        print("\n--- C. EVENT ANALYTICS ---")
        print("1.Top 3  2.Revenue  3.Maximum  4.Average  5.Category  6.Low  0.Back")
        choice = input("Choice: ")
        if choice == "1":
            top_three()
        elif choice == "2":
            total_revenue()
        elif choice == "3":
            maximum_participation()
        elif choice == "4":
            average_registrations()
        elif choice == "5":
            category_participation()
        elif choice == "6":
            low_registration()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

# ==================== PART C ENDS =========================


# ==========================================================
# PART D STARTS : REPORTS AND DATA (Member 4)
# ==========================================================

# save all files in the same folder as this program
folder = os.path.dirname(os.path.abspath(__file__))
os.chdir(folder)


def save_data():
    try:
        # event details go into a CSV file
        with open("eventpro_events.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "name", "date", "venue", "category", "capacity", "fee"])
            for event_id in events:
                e = events[event_id]
                writer.writerow([event_id, e["name"], e["date"], e["venue"],
                                 e["category"], e["capacity"], e["fee"]])

        # participants and registrations go into a JSON file
        data = {"participants": participants, "registrations": registrations}
        with open("eventpro_data.json", "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except PermissionError:
        print("Could not save. Close the data file if it is open in Excel.")


def load_data():
    global participants, registrations
    try:
        with open("eventpro_events.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                events[row["id"]] = {"name": row["name"], "date": row["date"],
                                     "venue": row["venue"], "category": row["category"],
                                     "capacity": int(row["capacity"]),
                                     "fee": int(row["fee"])}
    except FileNotFoundError:
        print("No saved events yet.")
    except (KeyError, ValueError, TypeError):
        print("eventpro_events.csv is damaged. Delete it and run again.")
        raise SystemExit

    try:
        with open("eventpro_data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
        participants = data["participants"]

        # keep only registrations whose event and participant still exist
        registrations = []
        for r in data["registrations"]:
            if r["event_id"] in events and r["participant_id"] in participants:
                registrations.append(r)
    except FileNotFoundError:
        print("No saved registrations yet.")
    except (KeyError, ValueError, TypeError):
        print("eventpro_data.json is damaged. Delete it and run again.")
        raise SystemExit


def event_report():
    with open("participation_report.txt", "w") as file:
        file.write("EVENT-WISE PARTICIPATION REPORT\n")
        for event_id in events:
            file.write("\nEvent: " + events[event_id]["name"] + "\n")
            file.write("Total: " + str(count_registrations(event_id)) + "\n")
            for r in registrations:
                if r["event_id"] == event_id:
                    pid = r["participant_id"]
                    name = participants[pid]["name"]
                    file.write("  " + pid + " - " + name + " (" + r["status"] + ")\n")
    print("Saved in participation_report.txt")


def summary_report():
    revenue = 0
    pending = 0
    for r in registrations:
        if r["status"] == "Paid":
            revenue = revenue + r["fee"]
        else:
            pending = pending + r["fee"]

    with open("summary_report.txt", "w") as file:
        file.write("EVENTPRO SUMMARY REPORT\n")
        file.write("Total events: " + str(len(events)) + "\n")
        file.write("Total participants: " + str(len(participants)) + "\n")
        file.write("Total registrations: " + str(len(registrations)) + "\n")
        file.write("Revenue collected: " + str(revenue) + "\n")
        file.write("Pending payments: " + str(pending) + "\n")
        file.write("\nEvent details:\n")
        for event_id in events:
            e = events[event_id]
            file.write(event_id + " | " + e["name"] + " | " + e["date"] + " | ")
            file.write(str(count_registrations(event_id)) + "/" + str(e["capacity"]) + "\n")
    print("Saved in summary_report.txt")


def report_menu():
    while True:
        print("\n--- D. REPORTS AND DATA ---")
        print("1.Save Data  2.Participation Report  3.Summary Report  0.Back")
        choice = input("Choice: ")
        if choice == "1":
            save_data()
            print("Data saved.")
        elif choice == "2":
            event_report()
        elif choice == "3":
            summary_report()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")

# ==================== PART D ENDS =========================


# ==========================================================
# MAIN MENU (common part)
# ==========================================================

load_data()    # load old records when the program starts

while True:
    print("\n===== EVENTPRO =====")
    print("A. Event Management")
    print("B. Participant Registration")
    print("C. Event Analytics")
    print("D. Reports and Data")
    print("E. Exit")
    choice = input("Choice: ").upper()
    if choice == "A":
        event_menu()
    elif choice == "B":
        participant_menu()
    elif choice == "C":
        analytics_menu()
    elif choice == "D":
        report_menu()
    elif choice == "E":
        save_data()
        print("Thank you!")
        break
    else:
        print("Invalid choice.")
