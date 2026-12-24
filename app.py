"""EventPro web app. Run with: streamlit run app.py"""
import csv
import json
import os
from datetime import date

import streamlit as st

os.chdir(os.path.dirname(os.path.abspath(__file__)))
EVENT_FILE, DATA_FILE = "eventpro_events.csv", "eventpro_data.json"
FIELDS = ["id", "name", "date", "venue", "category", "capacity", "fee"]


# ---------- data (same file format as the console program) ----------
def load_data():
    events, participants, registrations = {}, {}, []
    if os.path.exists(EVENT_FILE):
        with open(EVENT_FILE, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                eid = row.pop("id")
                row["capacity"], row["fee"] = int(row["capacity"]), int(row["fee"])
                events[eid] = row
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        participants = data["participants"]
        registrations = [r for r in data["registrations"]
                         if r["event_id"] in events and r["participant_id"] in participants]
    return events, participants, registrations


def save(message):
    """Save both files, then redraw the page with a success message."""
    with open(EVENT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for eid, e in events.items():
            writer.writerow({"id": eid, **e})
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"participants": participants, "registrations": registrations}, f, indent=4)
    st.session_state.message = message
    st.rerun()


def count(eid):
    return sum(1 for r in registrations if r["event_id"] == eid)


def label(eid):
    return f"{eid}: {events[eid]['name']}"


def event_fields(e):
    """Inputs for one event, pre-filled when editing."""
    name = st.text_input("Name", e.get("name", ""))
    day = st.date_input("Date", date.fromisoformat(e["date"]) if e else date.today())
    venue = st.text_input("Venue", e.get("venue", ""))
    category = st.text_input("Category", e.get("category", ""), placeholder="Technical")
    capacity = st.number_input("Maximum capacity", 0, value=e.get("capacity", 50))
    fee = st.number_input("Fee (Rs.)", 0, value=e.get("fee", 100))
    return {"name": name.strip(), "date": day.isoformat(), "venue": venue.strip(),
            "category": category.strip().title(), "capacity": int(capacity), "fee": int(fee)}


# ---------- A. events ----------
def events_page():
    query = st.text_input("Search by ID or name").strip().lower()
    upcoming = st.toggle("Upcoming events only")
    shown = 0
    for eid, e in events.items():
        if query and query != eid.lower() and query not in e["name"].lower():
            continue
        if upcoming and e["date"] < date.today().isoformat():
            continue
        shown += 1
        with st.container(border=True):
            st.subheader(e["name"])
            st.write(f"{eid} | {e['date']} | {e['venue']} | {e['category']} | Rs.{e['fee']}")
            filled = count(eid) / e["capacity"] if e["capacity"] else 1.0
            st.progress(min(filled, 1.0), f"{count(eid)} of {e['capacity']} seats filled")
    if not shown:
        st.info("No events to show.")

    with st.expander("Add an event"):
        with st.form("add", clear_on_submit=False):
            eid = st.text_input("Event ID").strip().upper()
            new = event_fields({})
            if st.form_submit_button("Add event"):
                if not (eid and new["name"] and new["venue"] and new["category"]):
                    st.error("Fill in ID, name, venue and category.")
                elif eid in events:
                    st.error("This Event ID already exists.")
                else:
                    events[eid] = new
                    save("Event added.")
    if events:
        with st.expander("Update or delete an event"):
            eid = st.selectbox("Event", events, format_func=label)
            with st.form(f"edit_{eid}"):
                new = event_fields(events[eid])
                if st.form_submit_button("Save changes"):
                    if not (new["name"] and new["venue"] and new["category"]):
                        st.error("Name, venue and category cannot be empty.")
                    elif new["capacity"] < count(eid):
                        st.error("Capacity cannot be below current registrations.")
                    else:
                        events[eid] = new
                        save("Event updated.")
            if st.checkbox("I want to delete this event and its registrations", key=f"sure_{eid}"):
                if st.button("Delete event"):
                    del events[eid]
                    registrations[:] = [r for r in registrations if r["event_id"] != eid]
                    save("Event deleted.")


# ---------- B. registration ----------
def registration_page():
    st.subheader("New participant")
    with st.form("person", clear_on_submit=False):
        pid = st.text_input("Participant ID").strip().upper()
        name = st.text_input("Name").strip()
        contact = st.text_input("Contact number (10 digits)").strip()
        if st.form_submit_button("Add participant"):
            if not pid or not name or not (contact.isdecimal() and len(contact) == 10):
                st.error("Enter an ID, a name and a 10-digit number.")
            elif pid in participants:
                st.error("This Participant ID already exists.")
            else:
                participants[pid] = {"name": name, "contact": contact}
                save("Participant added.")

    st.subheader("Register for an event")
    if participants and events:
        pid = st.selectbox("Participant", participants,
                           format_func=lambda p: f"{p}: {participants[p]['name']}")
        eid = st.selectbox("Event", events, format_func=label)
        left = events[eid]["capacity"] - count(eid)
        st.write(f"Fee: Rs.{events[eid]['fee']} | Seats left: {left}")
        paid = st.checkbox("Fee paid")
        if st.button("Register", type="primary"):
            if any(r["participant_id"] == pid and r["event_id"] == eid for r in registrations):
                st.error("Already registered for this event.")
            elif events[eid]["date"] < date.today().isoformat():
                st.error("This event is over.")
            elif left <= 0:
                st.error("Sorry, the event is full.")
            else:
                registrations.append({"participant_id": pid, "event_id": eid,
                                      "fee": events[eid]["fee"],
                                      "status": "Paid" if paid else "Pending"})
                save("Registered.")
    else:
        st.info("Add at least one event and one participant first.")

    st.subheader("Registrations")
    for i, r in enumerate(registrations):
        info, pay, cancel = st.columns([4, 1, 1])
        info.write(f"{participants[r['participant_id']]['name']}, "
                   f"{events[r['event_id']]['name']}, Rs.{r['fee']}, {r['status']}")
        if r["status"] == "Pending" and pay.button("Mark paid", key=f"pay{i}"):
            r["status"] = "Paid"
            save("Payment recorded.")
        if cancel.button("Cancel", key=f"cancel{i}"):
            registrations.pop(i)
            save("Registration cancelled.")


# ---------- C. analytics ----------
def analytics_page():
    if not events:
        st.info("Add events to see analytics.")
        return
    paid = sum(r["fee"] for r in registrations if r["status"] == "Paid")
    total = sum(r["fee"] for r in registrations)
    a, b, c = st.columns(3)
    a.metric("Collected", f"Rs.{paid}")
    b.metric("Pending", f"Rs.{total - paid}")
    c.metric("Average per event", round(len(registrations) / len(events), 2))

    ranked = sorted(events, key=count, reverse=True)
    st.subheader("Top 3 events")
    for n, eid in enumerate(ranked[:3], 1):
        st.write(f"{n}. {events[eid]['name']}: {count(eid)}")
    highest = count(ranked[0])
    if highest:
        st.subheader("Maximum participation")
        st.write(", ".join(events[i]["name"] for i in events if count(i) == highest))

    st.subheader("Participation by category")
    totals = {}
    for eid, e in events.items():
        totals[e["category"]] = totals.get(e["category"], 0) + count(eid)
    st.bar_chart(totals)

    st.subheader("Low registration (under half full)")
    low = [e["name"] for i, e in events.items() if count(i) < e["capacity"] / 2]
    st.write(", ".join(low) or "None")


# ---------- D. reports ----------
def reports_page():
    lines = []
    for eid, e in events.items():
        lines.append(f"\n{e['name']} ({eid}): {count(eid)}/{e['capacity']}")
        for r in registrations:
            if r["event_id"] == eid:
                person = participants[r["participant_id"]]
                lines.append(f"  {r['participant_id']} {person['name']}: {r['status']}")
    paid = sum(r["fee"] for r in registrations if r["status"] == "Paid")
    pending = sum(r["fee"] for r in registrations) - paid
    summary = (f"Events: {len(events)}\nParticipants: {len(participants)}\n"
               f"Registrations: {len(registrations)}\nCollected: Rs.{paid}\n"
               f"Pending: Rs.{pending}\n" + "\n".join(lines))
    st.code(summary, language=None)
    st.download_button("Download participation report", "\n".join(lines), "participation_report.txt")
    st.download_button("Download summary report", summary, "summary_report.txt")
    st.caption("Records are saved to CSV and JSON after each change and loaded on every visit.")


def add_samples():
    for eid, name, day, venue, cat, cap, fee in [
            ("E1", "Hackathon", "2027-01-15", "Lab 1", "Technical", 2, 200),
            ("E2", "Dance Fest", "2027-02-10", "Auditorium", "Cultural", 10, 150)]:
        events[eid] = dict(name=name, date=day, venue=venue, category=cat, capacity=cap, fee=fee)
    participants["P1"] = {"name": "Asha (sample)", "contact": "0000000000"}
    registrations.append({"participant_id": "P1", "event_id": "E1", "fee": 200, "status": "Paid"})
    save("Sample data loaded.")


# ---------- page ----------
st.set_page_config(page_title="EventPro", page_icon="🎟️")
events, participants, registrations = load_data()
st.title("🎟️ EventPro")
if "message" in st.session_state:
    st.success(st.session_state.pop("message"))
if not events and not participants and st.button("Load sample data"):
    add_samples()
PAGES = {"Events": events_page, "Registration": registration_page,
         "Analytics": analytics_page, "Reports": reports_page}
PAGES[st.sidebar.radio("Section", PAGES)]()
