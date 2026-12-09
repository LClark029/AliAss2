import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
import requests

# RROOM CLASS
class Room:
    def __init__(self, roomnumber, roomtype, price):
        self.roomnumber = roomnumber
        self.roomtype = roomtype
        self.price = price
        self.available = True

# BOOKING CLASS
class Booking:
    def __init__(self, name, contact, room, check_in, nights):
        self.name = name
        self.contact = contact
        self.room = room
        self.check_in = check_in
        self.nights = nights
        self.status = "Booked"

    def calculate_bill(self):
        return self.room.price * self.nights

#Hotel System
class HotelSystems:
    def __init__(self, root):
        self.root = root
        self.root.title("Sunrise Hotel Booking System")
        self.root.geometry("850x600")
        self.root.configure(bg="#f2f5f7")

        self.rooms = [ #creates room records
            Room(101,"single", 50),
            Room(102,"single", 50),
            Room(103,"double", 50),
            Room(104,"double", 50),
            Room(105,"suite", 50),
            Room(106,"suite", 50),
            Room(107,"suite", 50),
        ]

        self.bookings = []
        self.create_gui()
        self.load_bookings() #loads them from JSON
        self.display_rooms()
        self.display_bookings()

    def create_gui(self): # crate the actual gui
        title = tk.Label(
        self.root,
        text="SUNRISE HOTEL",
        font=("Arial", 22, "bold"),
        bg="#f2f5f7",
        fg="#183b56"
     )
        title.pack(pady=15)
        subtitle = tk.Label(
        self.root,
        text="Hotel Room Booking Management",
        font=("Arial", 11),
        bg="#f2f5f7")
        subtitle.pack()

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill=("both"), expand=True, padx=15, pady=15)

        self.room_tab = tk.Frame(self.tabs)
        self.booking_tab = tk.Frame(self.tabs)
        self.current_tab = tk.Frame(self.tabs)

        self.tabs.add(self.room_tab, text="Available Rooms")
        self.tabs.add(self.booking_tab, text="Make Bookings")
        self.tabs.add(self.current_tab, text="Curretn Bookings")

        self.create_room_tab()
        self.create_booking_tab()
        self.create_current_tab()

    def create_room_tab(self):
        columns = ("Number", "Type", "Price", "Status")
        self.room_table = ttk.Treeview(
        self.room_tab,
        columns=columns,
        show="headings"               )
        for column in columns:
            self.room_table.heading(column, text=column)

        self.room_table.pack(fill="both", expand=True, padx=10, pady=10)

        refresh_button = tk.Button(
            self.room_tab,
            text="Refresh Rooms",
            command=self.display_rooms,
            bg="#183b56",
            fg="white" )
        refresh_button.pack(pady=10)
        
    def display_rooms(self):
        for item in self.room_table.get_children():
            self.room_table.delete(item)
        for room in self.rooms:
            if room.available:
                status = "Available"
            else:
                status = "Booked"
            self.room_table.insert(
                "",
                "end",
                values=(
                    room.roomnumber,
                    room.roomtype,
                    f"£{room.price}",
                    status
                )
            )
    def create_booking_tab(self):
        tk.Label(self.booking_tab, text="Customer Name").pack(pady=5)
        self.name_entry = tk.Entry(self.booking_tab)
        self.name_entry.pack()

        tk.Label(self.booking_tab, text="Contact Number").pack(pady=5)
        self.contract_entry = tk.Entry(self.booking_tab)
        self.contract_entry.pack()

        tk.Label(self.booking_tab, text="Select Room").pack(pady=5)
        self.room_choice = ttk.Combobox(
        self.booking_tab,
        values=[room.roomnumber for room in self.rooms],
        state="readonly")

        self.room_choice.pack()

        tk.Label(self.booking_tab, text="Check-in Data (dd/mm/yyyy)").pack(pady=5)

        self.date_entry = tk.Entry(self.booking_tab)
        self.date_entry.pack()

        tk.Label(self.booking_tab, text="Number of Nights").pack(pady=5)
        self.nights_entry = tk.Entry(self.booking_tab)
        self.nights_entry.pack()

        book_button = tk.Button(self.booking_tab,
                                text="Confirm Booking",
                                command=self.make_booking,
                                bg="#26845b",
                                fg="white"
        )
        book_button.pack(pady=20)

    #making  a booking
    def make_booking(self):
        name = self.name_entry.get().strip()
        contact = self.contract_entry.get().strip()
        room_number = self.room_choice.get().strip()            
        check_in = self.date_entry.get().strip()
        nights = self.nights_entry.get().strip()
        #check all fields have been completed
        if not name or not contact or not room_number or not check_in or not nights:
            messagebox.showerror("Error:", "Please complete ALL fields, thank you")
            return
        #check that number of nights is a valid number
        try:
            nights = int(nights)
            if nights <= 0:
                messagebox.showerror("Error:", "Entered Nights Must Be Valid")
                return
        except ValueError:
            messagebox.showerror("Error:", "Pleasee Enter a Valid Number Of Nights")
            return
        #check taht the date is formatted correctly
        try:
            datetime.strptime(check_in, "%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Error:", "Enter Date as DD/MM/YYYY.")
            return
        #find the selected room
        selected_room = None
        for room in self.rooms:
            if str(room.roomnumber) == room_number:
                selected_room = room
        #stop user from booking an already booked room
            if selected_room is None or not selected_room.available:
                messagebox.showerror("Error:", "Room Not Available")
                return
        #create new booking objefct
        booking = Booking(
            name,
            contact,
            selected_room,
            check_in,
            nights,
        )
        self.bookings.append(booking)
        #update room availabilty
        selected_room.available = False
        self.save_bookings() #saves the bookings
        messagebox.showinfo("Success", "the booking has been confirmed!")
        #clear the imput fields
        self.name_entry.delete(0, tk.END)
        self.contract_entry.delete(0, tk.END)
        self.room_choice.set("")
        self.date_entry.delete(0, tk.END)
        self.nights_entry.delete(0, tk.END)

        self.display_rooms()
        self.display_bookings()
    def create_current_tab(self):
        columns = (
            "Customer",
            "Room",
            "Type",
            "Check-in",
            "Nights",
            "Status"
        )
        self.booking_table = ttk.Treeview(
            self.current_tab,
            columns=columns,
            show="headings"
        )
        for column in columns:
            self.booking_table.heading(column, text=column)
        self.booking_table.pack(fill="both", expand=True, padx=10, pady=10)
        cancel_button = tk.Button(
            self.current_tab,
            text="Cancel Selected Booking",
            command=self.cancel_booking,
            bg="#b83b3b",
            fg="white"
        )
        cancel_button.pack(pady=5)

        bill_button = tk.Button(
            self.current_tab,
            text="Calculate The Bill",
            command=self.calculate_customer_bill,
            bg="#183b56",
            fg="white"
        )
        bill_button.pack(pady=5)
    #display bookings
    def display_bookings(self):
        for item in self.booking_table.get_children():
            self.booking_table.delete(item)
        #only display bookings not cancelled
        for booking in self.bookings:
            if booking.status == "Booked":
                self.booking_table.insert(
                    "",
                    "end",
                    values=(
                        booking.name,
                        booking.room.roomnumber,
                        booking.room.roomtype,
                        booking.check_in,
                        booking.nights,
                        booking.status
                    )
                )
    #cancel bookikings
    def cancel_booking(self):
        selected = self.booking_table.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a booking")
            return
        #get the selected details
        values = self.booking_table.item(selected[0], "values")
        roomnumber = int(values[1])
        for booking in self.bookings:
            if (
                booking.room.roomnumber == roomnumber
                and booking.status == "Booked"
            ):
                booking.status = "Cancelled"
                #make room available again
                booking.room.available = True
                self.save_bookings() #saves it
                messagebox.showinfo("Success", "Booking Cancelled.")
                self.display_rooms()
                self.display_bookings()
                return
            messagebox.showerror("Error", "Booking could not be found.")
    #calculate bill
    def calculate_customer_bill(self):
        selected = self.booking_table.selection()
        if not selected:
            messagebox.showerror("Error", "please select a booking.")
            return
        values = self.booking_table.item(selected[0], "values")
        roomnumber = int(values[1])

        for booking in self.bookings:
            if (
                booking.room.roomnumber == roomnumber
                and booking.status == "Booked"
            ):
                total = booking.calculate_bill()
                messagebox.showinfo(
                    "customer Bill",
                    f"Customer: {booking.name}\n"
                    f"Room: {roomnumber}\n"
                    f"Number of nights: {booking.nights}\n"
                    f"Total bill: £{total}"
                )
                return
    def get_exchange_rate(self):
        try:
            #requests the latest exchange rate from an external API
            response = requests.get(
                "https://open.er-api.com/v6/latest/GBP",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            #extract the USD  exchabge rate
            rate = data["rates"]["USD"]
            messagebox.showinfo(
                "Exchange Rate",
                f"1 GBP = {rate} USD"
            )

        except (requests.RequestException, KeyError, ValueError):
            messagebox.showerror(
                "API Error",
                "Could not retrieve exchange rate"
            )
    #Save bookings to json file
    def save_bookings(self):
        booking_data = []
        for booking in self.bookings: #goes through every booking
            booking_record = {
                "name": booking.name,
                "contact": booking.contact,
                "room_number": booking.room.roomnumber,
                "check_in": booking.check_in,
                "nights": booking.nights,
                "status": booking.status
            }
            booking_data.append(booking_record)
            #opens the json file and saves all booking information
            with open("hotel_data.json", "w") as file:
                json.dump(booking_data, file, indent=4)
    #actaullly loads the bookings from the JSON file
    def load_bookings(self):
        #check if a saved booking exists
        if not os.path.exists("hotel_data.json"):
            return
        try:
            #opens the file up and reads the saved info
            with open("hotel_data.json", "r") as file:
                booking_data = json.load(file)
            #recreates the booking objects from the saved info
            for data in booking_data:
                selected_room = None
                #find th eroom by its number
                for room in self.rooms:
                    if room.roomnumber == data["room_number"]:
                        selected_room = room
                        break
                    if selected_room is not None:
                        booking = Booking(
                            data["name"],
                            data["contact"],
                            selected_room,
                            data["check_in"],
                            data["nights"]
                        )
                        #restores the bookings status
                        booking.status = data["status"]

                        self.bookings.append(booking)
                        
                        #only booked rooms are unavailable
                        if booking.status == "Booked":
                            selected_room.available = False
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
            messagebox.showerror(
                "storage Error",
                "could not load booking information"
            )
#runs the app
root = tk.Tk()
hotel = HotelSystems(root)

#a button for the exchange rate
api_button = tk.Button(
    root,
    text="View GBP to USD Exchange rate",
    command=hotel.get_exchange_rate,
    bg="#d49b32",
    fg="white"
)
api_button.pack(pady=5)
root.mainloop()# keeps GUI running until user closes