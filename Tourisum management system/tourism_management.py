#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║         TOURISM MANAGEMENT SYSTEM - FULL FEATURED           ║
║         Python + Tkinter + File Handling                     ║
╚══════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import os
import datetime
import threading
import time

# ─────────────────────────────────────────────
#  FILE PATHS
# ─────────────────────────────────────────────
DATA_DIR = "tourism_data"
DESTINATIONS_FILE = os.path.join(DATA_DIR, "destinations.json")
PACKAGES_FILE     = os.path.join(DATA_DIR, "packages.json")
BOOKINGS_FILE     = os.path.join(DATA_DIR, "bookings.json")
CUSTOMERS_FILE    = os.path.join(DATA_DIR, "customers.json")
NOTIFICATIONS_FILE= os.path.join(DATA_DIR, "notifications.json")

os.makedirs(DATA_DIR, exist_ok=True)

# ─────────────────────────────────────────────
#  FILE HANDLING HELPERS
# ─────────────────────────────────────────────
def load_data(filepath, default=None):
    if default is None:
        default = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_data(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ─────────────────────────────────────────────
#  SEED DEFAULT DATA IF EMPTY
# ─────────────────────────────────────────────
def seed_defaults():
    if not os.path.exists(DESTINATIONS_FILE):
        save_data(DESTINATIONS_FILE, [
            {"id":"D001","name":"Paris","country":"France","continent":"Europe",
             "description":"The City of Light – Eiffel Tower, Louvre, Seine River.","rating":4.9,
             "currency":"EUR","language":"French","best_season":"Apr-Jun","emoji":"🗼"},
            {"id":"D002","name":"Tokyo","country":"Japan","continent":"Asia",
             "description":"Ultra-modern city blending tradition and technology.","rating":4.8,
             "currency":"JPY","language":"Japanese","best_season":"Mar-May","emoji":"🗾"},
            {"id":"D003","name":"Bali","country":"Indonesia","continent":"Asia",
             "description":"Tropical paradise with temples, rice terraces, and beaches.","rating":4.7,
             "currency":"IDR","language":"Balinese","best_season":"May-Sep","emoji":"🌴"},
            {"id":"D004","name":"New York","country":"USA","continent":"Americas",
             "description":"The Big Apple – Times Square, Central Park, Statue of Liberty.","rating":4.8,
             "currency":"USD","language":"English","best_season":"Sep-Nov","emoji":"🗽"},
            {"id":"D005","name":"Dubai","country":"UAE","continent":"Asia",
             "description":"City of gold – Burj Khalifa, desert safaris, luxury malls.","rating":4.7,
             "currency":"AED","language":"Arabic","best_season":"Nov-Mar","emoji":"🏙"},
            {"id":"D006","name":"Maldives","country":"Maldives","continent":"Asia",
             "description":"Crystal waters, overwater bungalows, coral reefs.","rating":4.9,
             "currency":"MVR","language":"Dhivehi","best_season":"Nov-Apr","emoji":"🏝"},
            {"id":"D007","name":"Rome","country":"Italy","continent":"Europe",
             "description":"Eternal City – Colosseum, Vatican, Trevi Fountain.","rating":4.8,
             "currency":"EUR","language":"Italian","best_season":"Apr-Jun","emoji":"🏛"},
            {"id":"D008","name":"Sydney","country":"Australia","continent":"Oceania",
             "description":"Opera House, Harbour Bridge, Bondi Beach.","rating":4.7,
             "currency":"AUD","language":"English","best_season":"Dec-Feb","emoji":"🦘"},
        ])
    if not os.path.exists(PACKAGES_FILE):
        save_data(PACKAGES_FILE, [
            {"id":"P001","name":"Paris Romantic Getaway","destination_id":"D001",
             "days":7,"price":85000,"includes":"Flights, 5★ Hotel, City Tour, Seine Cruise",
             "max_people":20,"available_seats":20,"category":"Romantic","difficulty":"Easy"},
            {"id":"P002","name":"Tokyo Explorer","destination_id":"D002",
             "days":10,"price":95000,"includes":"Flights, 4★ Hotel, JR Pass, Mount Fuji Day Trip",
             "max_people":15,"available_seats":15,"category":"Adventure","difficulty":"Moderate"},
            {"id":"P003","name":"Bali Bliss","destination_id":"D003",
             "days":8,"price":55000,"includes":"Flights, Beachfront Resort, Spa, Temple Tour",
             "max_people":25,"available_seats":25,"category":"Relaxation","difficulty":"Easy"},
            {"id":"P004","name":"New York City Rush","destination_id":"D004",
             "days":6,"price":110000,"includes":"Flights, Manhattan Hotel, Broadway Show, Museum Pass",
             "max_people":18,"available_seats":18,"category":"City","difficulty":"Easy"},
            {"id":"P005","name":"Dubai Luxe Experience","destination_id":"D005",
             "days":5,"price":75000,"includes":"Flights, 5★ Hotel, Desert Safari, Burj Khalifa Visit",
             "max_people":20,"available_seats":20,"category":"Luxury","difficulty":"Easy"},
            {"id":"P006","name":"Maldives Overwater Dream","destination_id":"D006",
             "days":7,"price":175000,"includes":"Seaplane, Overwater Villa, Snorkeling, All-Meals",
             "max_people":10,"available_seats":10,"category":"Luxury","difficulty":"Easy"},
        ])
    if not os.path.exists(BOOKINGS_FILE):
        save_data(BOOKINGS_FILE, [])
    if not os.path.exists(CUSTOMERS_FILE):
        save_data(CUSTOMERS_FILE, [])
    if not os.path.exists(NOTIFICATIONS_FILE):
        save_data(NOTIFICATIONS_FILE, [])

seed_defaults()

# ─────────────────────────────────────────────
#  COLORS & THEME
# ─────────────────────────────────────────────
BG       = "#0D1117"
BG2      = "#161B22"
BG3      = "#21262D"
ACCENT   = "#00D4FF"
ACCENT2  = "#7C3AED"
GREEN    = "#00E5A0"
ORANGE   = "#FF6B35"
RED      = "#FF4444"
YELLOW   = "#FFD700"
WHITE    = "#E6EDF3"
GRAY     = "#8B949E"
CARD_BG  = "#1C2128"

# ═══════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════
class TourismApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✈  TravelPro – Tourism Management System")
        self.geometry("1400x820")
        self.configure(bg=BG)
        self.resizable(True, True)

        self.current_page = None
        self._build_ui()
        self._start_clock()
        self._check_advance_notifications()

    # ── UI SKELETON ──────────────────────────────────────────
    def _build_ui(self):
        # ── Top Header ──
        hdr = tk.Frame(self, bg=BG2, height=60)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="✈  TravelPro", font=("Georgia", 22, "bold"),
                 bg=BG2, fg=ACCENT).pack(side="left", padx=20)
        tk.Label(hdr, text="Tourism Management System", font=("Georgia", 11),
                 bg=BG2, fg=GRAY).pack(side="left")

        # Live clock
        self.clock_var = tk.StringVar()
        tk.Label(hdr, textvariable=self.clock_var, font=("Courier", 13, "bold"),
                 bg=BG2, fg=GREEN).pack(side="right", padx=20)

        # Notification bell
        self.notif_btn = tk.Button(hdr, text="🔔", font=("Arial",16),
                                   bg=BG2, fg=YELLOW, bd=0, cursor="hand2",
                                   command=self._show_notifications)
        self.notif_btn.pack(side="right", padx=5)

        # ── Body: sidebar + content ──
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        self._build_sidebar(body)

        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self._show_dashboard()

    # ── SIDEBAR ──────────────────────────────────────────────
    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=BG2, width=200)
        sb.pack(side="left", fill="y", padx=(8,0), pady=8)
        sb.pack_propagate(False)

        tk.Label(sb, text="MENU", font=("Arial", 9, "bold"),
                 bg=BG2, fg=GRAY).pack(pady=(18,5))

        items = [
            ("🏠  Dashboard",     self._show_dashboard),
            ("🌍  Destinations",  self._show_destinations),
            ("📦  Tour Packages", self._show_packages),
            ("👤  Customers",     self._show_customers),
            ("📅  Bookings",      self._show_bookings),
            ("🗺  Map Search",    self._show_map),
            ("🔔  Notifications", self._show_notifications),
            ("📊  Reports",       self._show_reports),
        ]
        self._nav_btns = []
        for label, cmd in items:
            b = tk.Button(sb, text=label, font=("Arial", 11),
                          bg=BG2, fg=WHITE, bd=0, anchor="w",
                          padx=18, pady=10, cursor="hand2",
                          activebackground=BG3, activeforeground=ACCENT,
                          command=lambda c=cmd, b2=None: self._nav(c))
            b.pack(fill="x")
            self._nav_btns.append(b)

    def _nav(self, cmd):
        cmd()

    # ── CLOCK ────────────────────────────────────────────────
    def _start_clock(self):
        def _tick():
            while True:
                now = datetime.datetime.now()
                self.clock_var.set(now.strftime("📅 %d %b %Y   🕐 %H:%M:%S"))
                time.sleep(1)
        threading.Thread(target=_tick, daemon=True).start()

    # ── CLEAR CONTENT ───────────────────────────────────────
    def _clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ════════════════════════════════════════
    #  PAGE 1 – DASHBOARD
    # ════════════════════════════════════════
    def _show_dashboard(self):
        self._clear()
        bookings     = load_data(BOOKINGS_FILE)
        destinations = load_data(DESTINATIONS_FILE)
        packages     = load_data(PACKAGES_FILE)
        customers    = load_data(CUSTOMERS_FILE)
        revenue      = sum(b.get("total_price", 0) for b in bookings)

        tk.Label(self.content, text="📊  Dashboard Overview",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,15))

        # Stat cards row
        cards_row = tk.Frame(self.content, bg=BG)
        cards_row.pack(fill="x")

        stats = [
            ("🌍 Destinations", len(destinations), ACCENT),
            ("📦 Packages",     len(packages),     ACCENT2),
            ("👤 Customers",    len(customers),     GREEN),
            ("📅 Bookings",     len(bookings),      ORANGE),
            (f"💰 Revenue (₹)", f"{revenue:,}",     YELLOW),
        ]
        for label, val, color in stats:
            card = tk.Frame(cards_row, bg=CARD_BG, padx=20, pady=18)
            card.pack(side="left", expand=True, fill="both", padx=5)
            tk.Label(card, text=str(val), font=("Arial", 26, "bold"),
                     bg=CARD_BG, fg=color).pack()
            tk.Label(card, text=label, font=("Arial", 10),
                     bg=CARD_BG, fg=GRAY).pack()

        # Recent bookings
        tk.Label(self.content, text="📋  Recent Bookings",
                 font=("Georgia", 14, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(25,8))

        cols = ("Booking ID","Customer","Package","Travel Date","People","Amount","Status")
        tv = self._make_treeview(self.content, cols, height=8)
        tv.pack(fill="x")

        recent = sorted(bookings, key=lambda x: x.get("booked_on",""), reverse=True)[:10]
        for b in recent:
            status_icon = {"Confirmed":"✅","Pending":"⏳","Cancelled":"❌"}.get(b.get("status",""),b.get("status",""))
            tv.insert("", "end", values=(
                b.get("id",""),
                b.get("customer_name",""),
                b.get("package_name",""),
                b.get("travel_date",""),
                b.get("num_people",""),
                f"₹{b.get('total_price',0):,}",
                status_icon + " " + b.get("status",""),
            ))

        # Upcoming trips alert
        today = datetime.date.today()
        upcoming = [b for b in bookings
                    if b.get("status") == "Confirmed"
                    and b.get("travel_date","") >= str(today)]
        if upcoming:
            msg = f"⚠️  {len(upcoming)} confirmed trip(s) coming up!"
            tk.Label(self.content, text=msg, font=("Arial",11,"bold"),
                     bg="#1A2A1A", fg=GREEN, pady=8).pack(fill="x", pady=(15,0))

    # ════════════════════════════════════════
    #  PAGE 2 – DESTINATIONS
    # ════════════════════════════════════════
    def _show_destinations(self):
        self._clear()
        tk.Label(self.content, text="🌍  Destinations",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        # Search bar
        sf = tk.Frame(self.content, bg=BG)
        sf.pack(fill="x", pady=(0,10))
        tk.Label(sf, text="🔍 Search:", font=("Arial",11), bg=BG, fg=GRAY).pack(side="left")
        search_var = tk.StringVar()
        search_entry = tk.Entry(sf, textvariable=search_var, font=("Arial",12),
                                bg=BG3, fg=WHITE, insertbackground=WHITE, bd=0, width=30)
        search_entry.pack(side="left", padx=8, ipady=5)

        # Buttons
        bf = tk.Frame(self.content, bg=BG)
        bf.pack(fill="x", pady=(0,8))
        self._btn(bf, "➕ Add Destination", self._add_destination_dialog, GREEN)
        self._btn(bf, "✏️ Edit", lambda: self._edit_destination(tv), ACCENT)
        self._btn(bf, "🗑 Delete", lambda: self._delete_destination(tv), RED)
        self._btn(bf, "ℹ️ Details", lambda: self._dest_details(tv), YELLOW)

        # Treeview
        cols = ("ID","Emoji","Name","Country","Continent","Rating","Best Season","Language")
        tv = self._make_treeview(self.content, cols)
        tv.pack(fill="both", expand=True)

        def _refresh(filter_text=""):
            tv.delete(*tv.get_children())
            dests = load_data(DESTINATIONS_FILE)
            for d in dests:
                if filter_text.lower() in d["name"].lower() \
                   or filter_text.lower() in d["country"].lower():
                    tv.insert("", "end", iid=d["id"], values=(
                        d["id"], d.get("emoji","🌍"), d["name"], d["country"],
                        d["continent"], f"⭐ {d['rating']}",
                        d["best_season"], d["language"]
                    ))

        search_var.trace_add("write", lambda *_: _refresh(search_var.get()))
        _refresh()

        self._dest_tv_refresh = _refresh

    def _add_destination_dialog(self, prefill=None):
        win = self._popup("Add Destination" if not prefill else "Edit Destination")
        fields = {}
        labels = ["ID","Name","Country","Continent","Description","Rating",
                  "Currency","Language","Best Season","Emoji"]
        defaults = prefill or {}
        for lbl in labels:
            tk.Label(win, text=lbl+":", bg=BG2, fg=WHITE,
                     font=("Arial",10)).pack(anchor="w", padx=20, pady=(5,0))
            var = tk.StringVar(value=defaults.get(lbl.lower().replace(" ","_"),
                               defaults.get(lbl.lower(),"")))
            e = tk.Entry(win, textvariable=var, bg=BG3, fg=WHITE,
                         insertbackground=WHITE, font=("Arial",11), width=35)
            e.pack(padx=20, ipady=4)
            fields[lbl.lower().replace(" ","_")] = var

        def save():
            dests = load_data(DESTINATIONS_FILE)
            record = {k: v.get() for k, v in fields.items()}
            record["rating"] = float(record.get("rating") or 0)
            if prefill:
                for i, d in enumerate(dests):
                    if d["id"] == prefill["id"]:
                        dests[i] = record
                        break
            else:
                record["id"] = record.get("id") or f"D{len(dests)+1:03d}"
                dests.append(record)
            save_data(DESTINATIONS_FILE, dests)
            self._add_notification(f"Destination '{record['name']}' saved ✅")
            win.destroy()
            self._show_destinations()

        self._btn(win, "💾 Save", save, GREEN)

    def _edit_destination(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a destination first.")
            return
        did = sel[0]
        dests = load_data(DESTINATIONS_FILE)
        d = next((x for x in dests if x["id"] == did), None)
        if d:
            self._add_destination_dialog(prefill=d)

    def _delete_destination(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a destination to delete.")
            return
        if messagebox.askyesno("Delete", "Delete this destination?"):
            did = sel[0]
            dests = [d for d in load_data(DESTINATIONS_FILE) if d["id"] != did]
            save_data(DESTINATIONS_FILE, dests)
            self._add_notification(f"Destination {did} deleted 🗑")
            self._show_destinations()

    def _dest_details(self, tv):
        sel = tv.selection()
        if not sel:
            return
        did = sel[0]
        dests = load_data(DESTINATIONS_FILE)
        d = next((x for x in dests if x["id"] == did), None)
        if not d:
            return
        win = self._popup(f"{d.get('emoji','')} {d['name']} – Details")
        info = [
            ("Country",     d["country"]),
            ("Continent",   d["continent"]),
            ("Language",    d["language"]),
            ("Currency",    d["currency"]),
            ("Best Season", d["best_season"]),
            ("Rating",      f"⭐ {d['rating']}"),
            ("Description", d["description"]),
        ]
        for k, v in info:
            row = tk.Frame(win, bg=BG2)
            row.pack(fill="x", padx=20, pady=3)
            tk.Label(row, text=k+":", width=14, anchor="w",
                     font=("Arial",10,"bold"), bg=BG2, fg=ACCENT).pack(side="left")
            tk.Label(row, text=v, font=("Arial",10), bg=BG2, fg=WHITE,
                     wraplength=320, justify="left").pack(side="left")

    # ════════════════════════════════════════
    #  PAGE 3 – TOUR PACKAGES
    # ════════════════════════════════════════
    def _show_packages(self):
        self._clear()
        tk.Label(self.content, text="📦  Tour Packages",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        # Filter row
        ff = tk.Frame(self.content, bg=BG)
        ff.pack(fill="x", pady=(0,8))
        tk.Label(ff, text="Category:", bg=BG, fg=GRAY, font=("Arial",10)).pack(side="left")
        cat_var = tk.StringVar(value="All")
        cats = ["All","Romantic","Adventure","Relaxation","City","Luxury"]
        cat_cb = ttk.Combobox(ff, textvariable=cat_var, values=cats, width=14,
                               state="readonly", font=("Arial",10))
        cat_cb.pack(side="left", padx=8)

        tk.Label(ff, text="Max Price (₹):", bg=BG, fg=GRAY, font=("Arial",10)).pack(side="left")
        price_var = tk.StringVar()
        tk.Entry(ff, textvariable=price_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, width=10, font=("Arial",10)).pack(side="left", padx=8)

        # Buttons
        bf = tk.Frame(self.content, bg=BG)
        bf.pack(fill="x", pady=(0,8))
        self._btn(bf, "➕ Add Package",  self._add_package_dialog, GREEN)
        self._btn(bf, "✏️ Edit",          lambda: self._edit_package(tv), ACCENT)
        self._btn(bf, "🗑 Delete",        lambda: self._delete_package(tv), RED)
        self._btn(bf, "📅 Book Now",      lambda: self._quick_book(tv), YELLOW)

        cols = ("ID","Package Name","Destination","Days","Price (₹)","Category","Seats Left","Difficulty")
        tv = self._make_treeview(self.content, cols)
        tv.pack(fill="both", expand=True)

        def _refresh(*_):
            tv.delete(*tv.get_children())
            pkgs = load_data(PACKAGES_FILE)
            dests = {d["id"]: d["name"] for d in load_data(DESTINATIONS_FILE)}
            fcat = cat_var.get()
            fprice = price_var.get()
            for p in pkgs:
                if fcat != "All" and p.get("category") != fcat:
                    continue
                if fprice:
                    try:
                        if p["price"] > int(fprice):
                            continue
                    except:
                        pass
                tv.insert("", "end", iid=p["id"], values=(
                    p["id"], p["name"],
                    dests.get(p["destination_id"], p["destination_id"]),
                    f"{p['days']} days",
                    f"₹{p['price']:,}",
                    p.get("category",""), p.get("available_seats",""),
                    p.get("difficulty",""),
                ))

        cat_cb.bind("<<ComboboxSelected>>", _refresh)
        price_var.trace_add("write", _refresh)
        _refresh()

    def _add_package_dialog(self, prefill=None):
        win = self._popup("Add Package" if not prefill else "Edit Package")
        dests = load_data(DESTINATIONS_FILE)
        dest_names = [f"{d['id']} – {d['name']}" for d in dests]

        fields = {}
        labels = [("id","Package ID"),("name","Package Name"),("destination_id","Destination"),
                  ("days","Days"),("price","Price (₹)"),("includes","Includes"),
                  ("max_people","Max People"),("available_seats","Available Seats"),
                  ("category","Category"),("difficulty","Difficulty")]

        for key, lbl in labels:
            tk.Label(win, text=lbl+":", bg=BG2, fg=WHITE,
                     font=("Arial",10)).pack(anchor="w", padx=20, pady=(5,0))
            if key == "destination_id":
                var = tk.StringVar(value=prefill.get(key,"") if prefill else "")
                cb = ttk.Combobox(win, textvariable=var, values=dest_names, width=34, font=("Arial",10))
                cb.pack(padx=20, ipady=4)
            elif key == "category":
                var = tk.StringVar(value=prefill.get(key,"") if prefill else "")
                cb = ttk.Combobox(win, textvariable=var,
                                  values=["Romantic","Adventure","Relaxation","City","Luxury"],
                                  width=34, font=("Arial",10))
                cb.pack(padx=20, ipady=4)
            elif key == "difficulty":
                var = tk.StringVar(value=prefill.get(key,"") if prefill else "")
                cb = ttk.Combobox(win, textvariable=var,
                                  values=["Easy","Moderate","Hard"], width=34, font=("Arial",10))
                cb.pack(padx=20, ipady=4)
            else:
                var = tk.StringVar(value=prefill.get(key,"") if prefill else "")
                tk.Entry(win, textvariable=var, bg=BG3, fg=WHITE,
                         insertbackground=WHITE, font=("Arial",11), width=36).pack(padx=20, ipady=4)
            fields[key] = var

        def save():
            pkgs = load_data(PACKAGES_FILE)
            record = {k: v.get() for k, v in fields.items()}
            # extract dest id from "D001 – Paris"
            did = record["destination_id"].split("–")[0].strip() if "–" in record["destination_id"] else record["destination_id"]
            record["destination_id"] = did
            record["days"]     = int(record["days"] or 0)
            record["price"]    = int(record["price"] or 0)
            record["max_people"]      = int(record["max_people"] or 0)
            record["available_seats"] = int(record["available_seats"] or 0)
            if prefill:
                for i, p in enumerate(pkgs):
                    if p["id"] == prefill["id"]:
                        pkgs[i] = record
                        break
            else:
                record["id"] = record.get("id") or f"P{len(pkgs)+1:03d}"
                pkgs.append(record)
            save_data(PACKAGES_FILE, pkgs)
            self._add_notification(f"Package '{record['name']}' saved ✅")
            win.destroy()
            self._show_packages()

        self._btn(win, "💾 Save", save, GREEN)

    def _edit_package(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a package first.")
            return
        pid = sel[0]
        pkgs = load_data(PACKAGES_FILE)
        p = next((x for x in pkgs if x["id"] == pid), None)
        if p:
            self._add_package_dialog(prefill=p)

    def _delete_package(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a package to delete.")
            return
        if messagebox.askyesno("Delete","Delete this package?"):
            pid = sel[0]
            pkgs = [p for p in load_data(PACKAGES_FILE) if p["id"] != pid]
            save_data(PACKAGES_FILE, pkgs)
            self._add_notification(f"Package {pid} deleted 🗑")
            self._show_packages()

    def _quick_book(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a package to book.")
            return
        pid = sel[0]
        pkgs = load_data(PACKAGES_FILE)
        p = next((x for x in pkgs if x["id"] == pid), None)
        if p:
            self._booking_dialog(prefill_pkg=p)

    # ════════════════════════════════════════
    #  PAGE 4 – CUSTOMERS
    # ════════════════════════════════════════
    def _show_customers(self):
        self._clear()
        tk.Label(self.content, text="👤  Customers",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        sf = tk.Frame(self.content, bg=BG)
        sf.pack(fill="x", pady=(0,8))
        tk.Label(sf, text="🔍 Search:", bg=BG, fg=GRAY, font=("Arial",11)).pack(side="left")
        search_var = tk.StringVar()
        tk.Entry(sf, textvariable=search_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, font=("Arial",11), width=30).pack(side="left", padx=8)

        bf = tk.Frame(self.content, bg=BG)
        bf.pack(fill="x", pady=(0,8))
        self._btn(bf, "➕ Add Customer", self._add_customer_dialog, GREEN)
        self._btn(bf, "✏️ Edit",          lambda: self._edit_customer(tv), ACCENT)
        self._btn(bf, "🗑 Delete",        lambda: self._delete_customer(tv), RED)

        cols = ("ID","Name","Email","Phone","Passport","Nationality","Total Bookings")
        tv = self._make_treeview(self.content, cols)
        tv.pack(fill="both", expand=True)

        def _refresh(filter_text=""):
            tv.delete(*tv.get_children())
            customers = load_data(CUSTOMERS_FILE)
            bookings  = load_data(BOOKINGS_FILE)
            for c in customers:
                if filter_text.lower() in c["name"].lower() \
                   or filter_text.lower() in c.get("email","").lower():
                    cnt = sum(1 for b in bookings if b.get("customer_id") == c["id"])
                    tv.insert("", "end", iid=c["id"], values=(
                        c["id"], c["name"], c.get("email",""), c.get("phone",""),
                        c.get("passport",""), c.get("nationality",""), cnt
                    ))

        search_var.trace_add("write", lambda *_: _refresh(search_var.get()))
        _refresh()

    def _add_customer_dialog(self, prefill=None):
        win = self._popup("Add Customer" if not prefill else "Edit Customer")
        fields = {}
        labels = [("id","Customer ID"),("name","Full Name"),("email","Email"),
                  ("phone","Phone"),("passport","Passport No"),
                  ("nationality","Nationality"),("dob","Date of Birth (YYYY-MM-DD)"),
                  ("address","Address")]
        for key, lbl in labels:
            tk.Label(win, text=lbl+":", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(5,0))
            var = tk.StringVar(value=prefill.get(key,"") if prefill else "")
            tk.Entry(win, textvariable=var, bg=BG3, fg=WHITE,
                     insertbackground=WHITE, font=("Arial",11), width=35).pack(padx=20, ipady=4)
            fields[key] = var

        def save():
            customers = load_data(CUSTOMERS_FILE)
            record = {k: v.get() for k, v in fields.items()}
            if prefill:
                for i, c in enumerate(customers):
                    if c["id"] == prefill["id"]:
                        customers[i] = record
                        break
            else:
                record["id"] = record.get("id") or f"C{len(customers)+1:03d}"
                customers.append(record)
            save_data(CUSTOMERS_FILE, customers)
            self._add_notification(f"Customer '{record['name']}' saved ✅")
            win.destroy()
            self._show_customers()

        self._btn(win, "💾 Save", save, GREEN)

    def _edit_customer(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a customer.")
            return
        cid = sel[0]
        customers = load_data(CUSTOMERS_FILE)
        c = next((x for x in customers if x["id"] == cid), None)
        if c:
            self._add_customer_dialog(prefill=c)

    def _delete_customer(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a customer to delete.")
            return
        if messagebox.askyesno("Delete","Delete this customer?"):
            cid = sel[0]
            customers = [c for c in load_data(CUSTOMERS_FILE) if c["id"] != cid]
            save_data(CUSTOMERS_FILE, customers)
            self._add_notification(f"Customer {cid} deleted 🗑")
            self._show_customers()

    # ════════════════════════════════════════
    #  PAGE 5 – BOOKINGS
    # ════════════════════════════════════════
    def _show_bookings(self):
        self._clear()
        tk.Label(self.content, text="📅  Bookings",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        # Filter
        ff = tk.Frame(self.content, bg=BG)
        ff.pack(fill="x", pady=(0,8))
        tk.Label(ff, text="Status:", bg=BG, fg=GRAY, font=("Arial",10)).pack(side="left")
        status_var = tk.StringVar(value="All")
        status_cb  = ttk.Combobox(ff, textvariable=status_var,
                                   values=["All","Confirmed","Pending","Cancelled"],
                                   width=12, state="readonly")
        status_cb.pack(side="left", padx=8)

        bf = tk.Frame(self.content, bg=BG)
        bf.pack(fill="x", pady=(0,8))
        self._btn(bf, "➕ New Booking",    self._booking_dialog, GREEN)
        self._btn(bf, "✅ Confirm",        lambda: self._update_booking_status(tv,"Confirmed"), ACCENT)
        self._btn(bf, "❌ Cancel",         lambda: self._update_booking_status(tv,"Cancelled"), RED)
        self._btn(bf, "🗑 Delete",         lambda: self._delete_booking(tv), ORANGE)
        self._btn(bf, "👁 View Invoice",   lambda: self._view_invoice(tv), YELLOW)

        cols = ("ID","Customer","Package","Travel Date","Return Date","People","Amount","Status","Booked On","Advance Paid")
        tv = self._make_treeview(self.content, cols)
        tv.pack(fill="both", expand=True)

        def _refresh(*_):
            tv.delete(*tv.get_children())
            bookings = load_data(BOOKINGS_FILE)
            fstatus  = status_var.get()
            for b in sorted(bookings, key=lambda x: x.get("booked_on",""), reverse=True):
                if fstatus != "All" and b.get("status") != fstatus:
                    continue
                status_icon = {"Confirmed":"✅","Pending":"⏳","Cancelled":"❌"}.get(b.get("status",""),"")
                tv.insert("", "end", iid=b["id"], values=(
                    b["id"], b.get("customer_name",""),
                    b.get("package_name",""), b.get("travel_date",""),
                    b.get("return_date",""), b.get("num_people",""),
                    f"₹{b.get('total_price',0):,}",
                    f"{status_icon} {b.get('status','')}",
                    b.get("booked_on",""),
                    f"₹{b.get('advance_paid',0):,}",
                ))

        status_cb.bind("<<ComboboxSelected>>", _refresh)
        _refresh()

    def _booking_dialog(self, prefill=None, prefill_pkg=None):
        win = self._popup("New Booking")
        customers = load_data(CUSTOMERS_FILE)
        packages  = load_data(PACKAGES_FILE)

        cust_names = [f"{c['id']} – {c['name']}" for c in customers]
        pkg_names  = [f"{p['id']} – {p['name']}" for p in packages]

        tk.Label(win, text="Customer:", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(10,0))
        cust_var = tk.StringVar()
        ttk.Combobox(win, textvariable=cust_var, values=cust_names,
                     width=36, font=("Arial",10)).pack(padx=20, ipady=4)

        tk.Label(win, text="Package:", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(8,0))
        pkg_var = tk.StringVar()
        if prefill_pkg:
            pkg_var.set(f"{prefill_pkg['id']} – {prefill_pkg['name']}")
        pkg_cb = ttk.Combobox(win, textvariable=pkg_var, values=pkg_names,
                               width=36, font=("Arial",10))
        pkg_cb.pack(padx=20, ipady=4)

        tk.Label(win, text="Number of People:", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(8,0))
        people_var = tk.StringVar(value="1")
        tk.Entry(win, textvariable=people_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, font=("Arial",11), width=10).pack(padx=20, ipady=4, anchor="w")

        tk.Label(win, text="Travel Date (YYYY-MM-DD):", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(8,0))
        travel_var = tk.StringVar(value=str(datetime.date.today()))
        tk.Entry(win, textvariable=travel_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, font=("Arial",11), width=20).pack(padx=20, ipady=4, anchor="w")

        tk.Label(win, text="Advance Payment (₹):", bg=BG2, fg=WHITE, font=("Arial",10)).pack(anchor="w", padx=20, pady=(8,0))
        advance_var = tk.StringVar(value="0")
        tk.Entry(win, textvariable=advance_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, font=("Arial",11), width=15).pack(padx=20, ipady=4, anchor="w")

        # Price preview
        price_lbl = tk.Label(win, text="Total: ₹0", font=("Arial",13,"bold"),
                              bg=BG2, fg=GREEN)
        price_lbl.pack(pady=(10,0))

        def _update_price(*_):
            pkg_str = pkg_var.get()
            if "–" in pkg_str:
                pid = pkg_str.split("–")[0].strip()
                p = next((x for x in packages if x["id"] == pid), None)
                if p:
                    try:
                        total = p["price"] * int(people_var.get() or 1)
                        price_lbl.config(text=f"Total: ₹{total:,}")
                    except:
                        pass

        pkg_cb.bind("<<ComboboxSelected>>", _update_price)
        people_var.trace_add("write", _update_price)

        def save():
            cust_str = cust_var.get()
            pkg_str  = pkg_var.get()
            if "–" not in cust_str or "–" not in pkg_str:
                messagebox.showerror("Error","Select customer and package.")
                return
            cid  = cust_str.split("–")[0].strip()
            pid  = pkg_str.split("–")[0].strip()
            cust = next((c for c in customers if c["id"] == cid), {})
            pkg  = next((p for p in packages  if p["id"] == pid), {})
            people = int(people_var.get() or 1)
            total  = pkg.get("price", 0) * people

            # Calculate return date
            try:
                td   = datetime.datetime.strptime(travel_var.get(), "%Y-%m-%d").date()
                rd   = td + datetime.timedelta(days=pkg.get("days", 0))
                return_date = str(rd)
            except:
                return_date = ""

            bookings = load_data(BOOKINGS_FILE)
            bid = f"B{len(bookings)+1:04d}"
            record = {
                "id":            bid,
                "customer_id":   cid,
                "customer_name": cust.get("name",""),
                "package_id":    pid,
                "package_name":  pkg.get("name",""),
                "num_people":    people,
                "travel_date":   travel_var.get(),
                "return_date":   return_date,
                "total_price":   total,
                "advance_paid":  int(advance_var.get() or 0),
                "status":        "Pending",
                "booked_on":     str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
            }
            bookings.append(record)
            save_data(BOOKINGS_FILE, bookings)

            # Update available seats
            pkgs = load_data(PACKAGES_FILE)
            for i, p in enumerate(pkgs):
                if p["id"] == pid:
                    pkgs[i]["available_seats"] = max(0, p.get("available_seats",0) - people)
            save_data(PACKAGES_FILE, pkgs)

            self._add_notification(
                f"📅 New booking {bid} by {cust.get('name','')} for {pkg.get('name','')} on {travel_var.get()}"
            )
            messagebox.showinfo("Booked!", f"Booking {bid} created!\nTotal: ₹{total:,}\nReturn Date: {return_date}")
            win.destroy()
            self._show_bookings()

        self._btn(win, "✅ Confirm Booking", save, GREEN)

    def _update_booking_status(self, tv, status):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a booking.")
            return
        bid = sel[0]
        bookings = load_data(BOOKINGS_FILE)
        for i, b in enumerate(bookings):
            if b["id"] == bid:
                bookings[i]["status"] = status
                self._add_notification(f"Booking {bid} → {status}")
                break
        save_data(BOOKINGS_FILE, bookings)
        self._show_bookings()

    def _delete_booking(self, tv):
        sel = tv.selection()
        if not sel:
            messagebox.showwarning("Select","Select a booking.")
            return
        if messagebox.askyesno("Delete","Delete this booking?"):
            bid = sel[0]
            bookings = [b for b in load_data(BOOKINGS_FILE) if b["id"] != bid]
            save_data(BOOKINGS_FILE, bookings)
            self._show_bookings()

    def _view_invoice(self, tv):
        sel = tv.selection()
        if not sel:
            return
        bid = sel[0]
        bookings = load_data(BOOKINGS_FILE)
        b = next((x for x in bookings if x["id"] == bid), None)
        if not b:
            return
        win = self._popup(f"Invoice – {bid}")
        win.geometry("460x500")
        lines = [
            ("", "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"),
            ("", f"    ✈  TravelPro  ✈"),
            ("", "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"),
            ("Booking ID",    b["id"]),
            ("Customer",      b.get("customer_name","")),
            ("Package",       b.get("package_name","")),
            ("Travel Date",   b.get("travel_date","")),
            ("Return Date",   b.get("return_date","")),
            ("People",        str(b.get("num_people",""))),
            ("Total",         f"₹{b.get('total_price',0):,}"),
            ("Advance Paid",  f"₹{b.get('advance_paid',0):,}"),
            ("Balance Due",   f"₹{b.get('total_price',0)-b.get('advance_paid',0):,}"),
            ("Status",        b.get("status","")),
            ("Booked On",     b.get("booked_on","")),
            ("", "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"),
        ]
        for k, v in lines:
            row = tk.Frame(win, bg=BG2)
            row.pack(fill="x", padx=20, pady=2)
            if k == "":
                tk.Label(row, text=v, font=("Courier",11), bg=BG2,
                         fg=ACCENT).pack()
            else:
                tk.Label(row, text=k+":", width=14, anchor="w",
                         font=("Arial",10,"bold"), bg=BG2, fg=ACCENT).pack(side="left")
                tk.Label(row, text=v, font=("Arial",10), bg=BG2,
                         fg=WHITE).pack(side="left")

    # ════════════════════════════════════════
    #  PAGE 6 – MAP / SEARCH
    # ════════════════════════════════════════
    def _show_map(self):
        self._clear()
        tk.Label(self.content, text="🗺  World Map & Destination Search",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        # Search
        sf = tk.Frame(self.content, bg=BG)
        sf.pack(fill="x", pady=(0,10))
        tk.Label(sf, text="🔍 Search Country / Destination:", bg=BG, fg=GRAY,
                 font=("Arial",11)).pack(side="left")
        search_var = tk.StringVar()
        tk.Entry(sf, textvariable=search_var, bg=BG3, fg=WHITE,
                 insertbackground=WHITE, font=("Arial",13), width=30).pack(side="left", padx=8, ipady=6)
        self._btn(sf, "Search", lambda: _do_search(), ACCENT, side="left")

        # ASCII World Map
        map_frame = tk.Frame(self.content, bg=CARD_BG)
        map_frame.pack(fill="x", pady=(0,10))
        world_map = """
  ·· North America ··        ·· Europe ··   ·· Asia ··
  🗽 USA    🍁 Canada         🗼 France      🗾 Japan
  🌮 Mexico 🏖 Caribbean      🏛 Italy       🐼 China
                              🏰 UK          🕌 UAE  🕌 India
  ·· South America ··        🏔 Germany      🌴 Bali
  🌿 Brazil  🏔 Peru                         🏝 Maldives
  🌸 Argentina               ·· Africa ··
                              🦁 Kenya       ·· Oceania ··
                              🏜 Egypt       🦘 Australia 🥝 NZ
        """
        tk.Label(map_frame, text=world_map, font=("Courier", 11),
                 bg=CARD_BG, fg=GREEN, justify="left",
                 padx=20, pady=10).pack()

        # Results panel
        result_lbl = tk.Label(self.content, text="", font=("Georgia",14,"bold"),
                              bg=BG, fg=ACCENT)
        result_lbl.pack(anchor="w")

        result_frame = tk.Frame(self.content, bg=BG)
        result_frame.pack(fill="both", expand=True)

        def _do_search():
            for w in result_frame.winfo_children():
                w.destroy()
            q = search_var.get().strip().lower()
            if not q:
                return
            dests = load_data(DESTINATIONS_FILE)
            pkgs  = load_data(PACKAGES_FILE)
            found = [d for d in dests
                     if q in d["name"].lower() or q in d["country"].lower()
                     or q in d.get("continent","").lower()]
            result_lbl.config(text=f"Found {len(found)} destination(s) for '{q}'")

            for d in found:
                card = tk.Frame(result_frame, bg=CARD_BG, padx=15, pady=12)
                card.pack(fill="x", pady=4)
                header = tk.Frame(card, bg=CARD_BG)
                header.pack(fill="x")
                tk.Label(header, text=f"{d.get('emoji','🌍')} {d['name']}, {d['country']}",
                         font=("Georgia",14,"bold"), bg=CARD_BG, fg=WHITE).pack(side="left")
                tk.Label(header, text=f"⭐ {d['rating']}",
                         font=("Arial",11), bg=CARD_BG, fg=YELLOW).pack(side="right")

                info = f"🌏 {d['continent']}  |  💱 {d['currency']}  |  🗣 {d['language']}  |  📅 Best: {d['best_season']}"
                tk.Label(card, text=info, font=("Arial",9), bg=CARD_BG, fg=GRAY).pack(anchor="w")
                tk.Label(card, text=d.get("description",""), font=("Arial",10),
                         bg=CARD_BG, fg=WHITE, wraplength=700, justify="left").pack(anchor="w", pady=(4,0))

                # Related packages
                rel_pkgs = [p for p in pkgs if p["destination_id"] == d["id"]]
                if rel_pkgs:
                    tk.Label(card, text="📦 Available Packages:", font=("Arial",9,"bold"),
                             bg=CARD_BG, fg=ACCENT).pack(anchor="w", pady=(8,2))
                    for p in rel_pkgs:
                        pk_row = tk.Frame(card, bg=BG3)
                        pk_row.pack(fill="x", padx=5, pady=1)
                        tk.Label(pk_row, text=f"  {p['name']} – {p['days']} days – ₹{p['price']:,} – Seats: {p['available_seats']}",
                                 font=("Arial",9), bg=BG3, fg=GREEN).pack(side="left", padx=5)
                        self._btn(pk_row, "Book", lambda pp=p: self._quick_book_pkg(pp),
                                  ACCENT2, side="right", small=True)

        search_var.trace_add("write", lambda *_: None)

    def _quick_book_pkg(self, p):
        self._booking_dialog(prefill_pkg=p)

    # ════════════════════════════════════════
    #  PAGE 7 – NOTIFICATIONS
    # ════════════════════════════════════════
    def _show_notifications(self):
        self._clear()
        tk.Label(self.content, text="🔔  Notifications",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        bf = tk.Frame(self.content, bg=BG)
        bf.pack(fill="x", pady=(0,8))
        self._btn(bf, "🗑 Clear All", self._clear_notifications, RED)

        notifs = load_data(NOTIFICATIONS_FILE)
        notifs.reverse()

        if not notifs:
            tk.Label(self.content, text="✅ No notifications", font=("Arial",13),
                     bg=BG, fg=GRAY).pack(pady=30)
            return

        scroll_frame = tk.Frame(self.content, bg=BG)
        scroll_frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(scroll_frame, bg=BG, highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        sb.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=sb.set)
        inner = tk.Frame(canvas, bg=BG)
        canvas.create_window((0,0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        for n in notifs:
            card = tk.Frame(inner, bg=CARD_BG, padx=15, pady=10)
            card.pack(fill="x", pady=3, padx=5)
            tk.Label(card, text=n.get("message",""), font=("Arial",11),
                     bg=CARD_BG, fg=WHITE, wraplength=900, justify="left").pack(side="left")
            tk.Label(card, text=n.get("timestamp",""), font=("Arial",9),
                     bg=CARD_BG, fg=GRAY).pack(side="right")

    def _add_notification(self, msg):
        notifs = load_data(NOTIFICATIONS_FILE)
        notifs.append({
            "message":   msg,
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        save_data(NOTIFICATIONS_FILE, notifs)

    def _clear_notifications(self):
        save_data(NOTIFICATIONS_FILE, [])
        self._show_notifications()

    def _check_advance_notifications(self):
        """Auto-generate notifications for trips in next 7 days."""
        def _check():
            while True:
                bookings = load_data(BOOKINGS_FILE)
                today = datetime.date.today()
                for b in bookings:
                    if b.get("status") == "Confirmed" and b.get("travel_date"):
                        try:
                            td = datetime.datetime.strptime(b["travel_date"], "%Y-%m-%d").date()
                            days_left = (td - today).days
                            if 0 <= days_left <= 7:
                                notif_key = f"ADVANCE_{b['id']}_{b['travel_date']}"
                                notifs = load_data(NOTIFICATIONS_FILE)
                                already = any(n.get("key") == notif_key for n in notifs)
                                if not already:
                                    notifs.append({
                                        "key":       notif_key,
                                        "message":   f"⚠️ ADVANCE ALERT: Trip '{b['package_name']}' for {b['customer_name']} is in {days_left} day(s)! ({b['travel_date']})",
                                        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                    })
                                    save_data(NOTIFICATIONS_FILE, notifs)
                        except:
                            pass
                time.sleep(60)
        threading.Thread(target=_check, daemon=True).start()

    # ════════════════════════════════════════
    #  PAGE 8 – REPORTS
    # ════════════════════════════════════════
    def _show_reports(self):
        self._clear()
        tk.Label(self.content, text="📊  Reports & Analytics",
                 font=("Georgia", 18, "bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(0,10))

        bookings     = load_data(BOOKINGS_FILE)
        packages     = load_data(PACKAGES_FILE)
        customers    = load_data(CUSTOMERS_FILE)
        destinations = load_data(DESTINATIONS_FILE)

        total_rev   = sum(b.get("total_price",0)   for b in bookings)
        total_adv   = sum(b.get("advance_paid",0)  for b in bookings)
        confirmed   = sum(1 for b in bookings if b.get("status")=="Confirmed")
        cancelled   = sum(1 for b in bookings if b.get("status")=="Cancelled")
        pending     = sum(1 for b in bookings if b.get("status")=="Pending")

        # Summary cards
        row1 = tk.Frame(self.content, bg=BG)
        row1.pack(fill="x")
        for label, val, color in [
            ("Total Revenue",  f"₹{total_rev:,}",  GREEN),
            ("Advance Collected", f"₹{total_adv:,}", ACCENT),
            ("Balance Pending", f"₹{total_rev-total_adv:,}", ORANGE),
            ("Confirmed Trips", confirmed, ACCENT2),
            ("Cancelled",       cancelled, RED),
        ]:
            c = tk.Frame(row1, bg=CARD_BG, padx=15, pady=14)
            c.pack(side="left", expand=True, fill="both", padx=5)
            tk.Label(c, text=str(val), font=("Arial",18,"bold"), bg=CARD_BG, fg=color).pack()
            tk.Label(c, text=label,    font=("Arial",9),         bg=CARD_BG, fg=GRAY).pack()

        # Package-wise bookings
        tk.Label(self.content, text="📦 Package-wise Bookings",
                 font=("Georgia",13,"bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(20,8))
        cols = ("Package","Destination","Total Bookings","Revenue","Seats Left")
        tv = self._make_treeview(self.content, cols, height=6)
        tv.pack(fill="x")
        pkg_dict = {p["id"]: p for p in packages}
        dest_dict = {d["id"]: d["name"] for d in destinations}
        pkg_bookings = {}
        pkg_revenue  = {}
        for b in bookings:
            pid = b.get("package_id","")
            pkg_bookings[pid] = pkg_bookings.get(pid,0) + 1
            pkg_revenue[pid]  = pkg_revenue.get(pid,0) + b.get("total_price",0)
        for pid, count in sorted(pkg_bookings.items(), key=lambda x: x[1], reverse=True):
            p = pkg_dict.get(pid)
            if p:
                tv.insert("","end", values=(
                    p["name"],
                    dest_dict.get(p.get("destination_id",""),""),
                    count,
                    f"₹{pkg_revenue.get(pid,0):,}",
                    p.get("available_seats",""),
                ))

        # Month-wise revenue text bar chart
        tk.Label(self.content, text="📈 Monthly Revenue (Bar Chart)",
                 font=("Georgia",13,"bold"), bg=BG, fg=WHITE).pack(anchor="w", pady=(20,8))
        monthly = {}
        for b in bookings:
            try:
                m = b.get("booked_on","")[:7]
                monthly[m] = monthly.get(m,0) + b.get("total_price",0)
            except:
                pass

        chart_frame = tk.Frame(self.content, bg=CARD_BG, padx=20, pady=15)
        chart_frame.pack(fill="x")
        if monthly:
            max_val = max(monthly.values()) or 1
            for month, val in sorted(monthly.items()):
                row = tk.Frame(chart_frame, bg=CARD_BG)
                row.pack(fill="x", pady=2)
                tk.Label(row, text=month, width=9, font=("Courier",10), bg=CARD_BG, fg=GRAY).pack(side="left")
                bar_len = int((val / max_val) * 50)
                bar = "█" * bar_len
                tk.Label(row, text=bar, font=("Courier",10), bg=CARD_BG, fg=ACCENT2).pack(side="left")
                tk.Label(row, text=f"  ₹{val:,}", font=("Courier",10), bg=CARD_BG, fg=GREEN).pack(side="left")
        else:
            tk.Label(chart_frame, text="No booking data yet.", font=("Arial",11),
                     bg=CARD_BG, fg=GRAY).pack()

    # ─────────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────────
    def _make_treeview(self, parent, cols, height=12):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                         background=CARD_BG,
                         foreground=WHITE,
                         rowheight=26,
                         fieldbackground=CARD_BG,
                         bordercolor=BG3,
                         borderwidth=0)
        style.configure("Treeview.Heading",
                         background=BG3,
                         foreground=ACCENT,
                         font=("Arial",10,"bold"))
        style.map("Treeview", background=[("selected", ACCENT2)])

        frame = tk.Frame(parent, bg=BG)
        tv = ttk.Treeview(frame, columns=cols, show="headings",
                           height=height, selectmode="browse")
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, width=max(80, len(c)*11), anchor="center")
        sb_y = ttk.Scrollbar(frame, orient="vertical", command=tv.yview)
        sb_x = ttk.Scrollbar(frame, orient="horizontal", command=tv.xview)
        tv.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        sb_y.pack(side="right", fill="y")
        sb_x.pack(side="bottom", fill="x")
        tv.pack(fill="both", expand=True)
        frame.pack(fill="both", expand=True)
        return tv

    def _popup(self, title):
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=BG2)
        win.geometry("480x600")
        win.grab_set()
        tk.Label(win, text=title, font=("Georgia",15,"bold"),
                 bg=BG2, fg=ACCENT).pack(pady=(20,10))
        return win

    def _btn(self, parent, text, cmd, color=ACCENT, side="left", small=False):
        font_size = 9 if small else 11
        b = tk.Button(parent, text=text, font=("Arial", font_size, "bold"),
                      bg=color, fg=BG, activebackground=WHITE,
                      activeforeground=BG, bd=0, padx=8 if small else 14,
                      pady=3 if small else 7, cursor="hand2", command=cmd)
        b.pack(side=side, padx=4, pady=2)
        return b


# ─────────────────────────────────────────────
#  LAUNCH
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = TourismApp()
    app.mainloop()
