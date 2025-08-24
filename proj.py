import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import bcrypt
import random
import string
from datetime import datetime

# --- Database Connection ---
def get_db_connection():
    """Establishes a connection to the MySQL database."""
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",  # IMPORTANT: Replace with your MySQL password
            database="courier_db_final"
        )
        return connection
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Could not connect to database: {err}")
        return None

# --- Main Application Class ---
class CourierApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SwiftShip Logistics")
        self.geometry("1280x800")
        self.configure(bg="#2c3e50")

        # --- Style Configuration ---
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        # Colors
        BG_COLOR = "#2c3e50"
        FG_COLOR = "#ecf0f1"
        HEADER_COLOR = "#ffffff"
        PRIMARY_COLOR = "#3498db"
        PRIMARY_ACTIVE_COLOR = "#2980b9"
        ENTRY_BG = "#34495e"
        TREE_BG = "#34495e"
        TREE_FG = "#ecf0f1"
        TREE_HEADING_BG = "#46627f"

        # Style definitions
        self.style.configure("TFrame", background=BG_COLOR)
        self.style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR, font=("Helvetica", 12))
        self.style.configure("Header.TLabel", background=BG_COLOR, foreground=HEADER_COLOR, font=("Helvetica", 32, "bold"))
        self.style.configure("Subheader.TLabel", background=BG_COLOR, foreground=PRIMARY_COLOR, font=("Helvetica", 16, "bold"))
        
        self.style.configure("TButton", font=("Helvetica", 12, "bold"), padding=12, borderwidth=0)
        self.style.map("TButton",
            foreground=[('active', HEADER_COLOR), ('!active', HEADER_COLOR)],
            background=[('active', PRIMARY_ACTIVE_COLOR), ('!active', PRIMARY_COLOR)]
        )
        
        self.style.configure("TEntry", fieldbackground=ENTRY_BG, foreground=FG_COLOR, borderwidth=1, insertcolor=FG_COLOR)
        
        self.style.configure("Treeview", background=TREE_BG, foreground=TREE_FG, fieldbackground=TREE_BG, rowheight=28, font=("Helvetica", 11))
        self.style.configure("Treeview.Heading", background=TREE_HEADING_BG, foreground=HEADER_COLOR, font=("Helvetica", 12, "bold"), padding=10)
        self.style.map("Treeview", background=[('selected', PRIMARY_COLOR)])
        
        # --- Frame Container ---
        container = ttk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        self.current_user_id = None
        self.current_user_name = ""

        for F in (LoginScreen, RegisterScreen, CustomerDashboard, AdminDashboard):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginScreen")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        if hasattr(frame, 'refresh_data'):
            frame.refresh_data()
        frame.tkraise()

    def get_db_connection(self):
        return get_db_connection()

# --- Screen Frames ---
class LoginScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        main_frame = ttk.Frame(self, padding=50)
        main_frame.pack(expand=True)

        ttk.Label(main_frame, text="Welcome to SwiftShip", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 20))
        ttk.Label(main_frame, text="Your reliable delivery partner.", style="Subheader.TLabel").grid(row=1, column=0, columnspan=2, pady=(0, 50))

        ttk.Label(main_frame, text="Username").grid(row=2, column=0, sticky="w", pady=5, padx=5)
        self.username_entry = ttk.Entry(main_frame, width=35, font=("Helvetica", 12))
        self.username_entry.grid(row=2, column=1, pady=5, padx=5)

        ttk.Label(main_frame, text="Password").grid(row=3, column=0, sticky="w", pady=5, padx=5)
        self.password_entry = ttk.Entry(main_frame, show="*", width=35, font=("Helvetica", 12))
        self.password_entry.grid(row=3, column=1, pady=5, padx=5)

        login_btn = ttk.Button(main_frame, text="Login", command=self.login)
        login_btn.grid(row=4, column=0, columnspan=2, pady=(30, 10), sticky="ew")

        register_btn = ttk.Button(main_frame, text="Create Account", style="TButton", command=lambda: controller.show_frame("RegisterScreen"))
        register_btn.grid(row=5, column=0, columnspan=2, pady=10, sticky="ew")

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get().encode('utf-8')

        if not username or not password:
            messagebox.showerror("Login Error", "Username and password cannot be empty.")
            return

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)

        # Check admins
        cursor.execute("SELECT * FROM admins WHERE username = %s", (username,))
        admin = cursor.fetchone()
        if admin and bcrypt.checkpw(password, admin['password_hash'].encode('utf-8')):
            self.controller.current_user_name = admin['full_name']
            self.controller.show_frame("AdminDashboard")
            self.clear_entries()
        # Check customers
        else:
            cursor.execute("SELECT * FROM customers WHERE username = %s", (username,))
            customer = cursor.fetchone()
            if customer and bcrypt.checkpw(password, customer['password_hash'].encode('utf-8')):
                self.controller.current_user_id = customer['customer_id']
                self.controller.current_user_name = customer['full_name']
                self.controller.show_frame("CustomerDashboard")
                self.clear_entries()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")
        
        cursor.close()
        conn.close()

    def clear_entries(self):
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')

class RegisterScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        main_frame = ttk.Frame(self, padding=50)
        main_frame.pack(expand=True)

        ttk.Label(main_frame, text="Create Your Account", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 40))

        fields = ["Full Name:", "Username:", "Password:", "Confirm Password:", "Email:", "Phone Number:", "Address:"]
        self.entries = {}
        for i, field in enumerate(fields):
            ttk.Label(main_frame, text=field).grid(row=i+1, column=0, sticky="w", pady=8, padx=5)
            entry = ttk.Entry(main_frame, show="*" if "Password" in field else "", width=40, font=("Helvetica", 12))
            entry.grid(row=i+1, column=1, pady=8, padx=5)
            self.entries[field] = entry

        register_btn = ttk.Button(main_frame, text="Register", command=self.register_user)
        register_btn.grid(row=len(fields)+1, column=0, columnspan=2, pady=(30, 10), sticky="ew")

        back_btn = ttk.Button(main_frame, text="Back to Login", command=lambda: controller.show_frame("LoginScreen"))
        back_btn.grid(row=len(fields)+2, column=0, columnspan=2, pady=10, sticky="ew")

    def register_user(self):
        full_name = self.entries["Full Name:"].get()
        username = self.entries["Username:"].get()
        password = self.entries["Password:"].get()
        confirm_password = self.entries["Confirm Password:"].get()
        email = self.entries["Email:"].get()
        phone = self.entries["Phone Number:"].get()
        address = self.entries["Address:"].get()

        if not all([full_name, username, password, confirm_password, email]):
            messagebox.showerror("Registration Error", "Please fill in all required fields.")
            return
        if password != confirm_password:
            messagebox.showerror("Registration Error", "Passwords do not match.")
            return

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO customers (full_name, username, password_hash, email, phone_number, address) VALUES (%s, %s, %s, %s, %s, %s)",
                (full_name, username, hashed_password.decode('utf-8'), email, phone, address)
            )
            conn.commit()
            messagebox.showinfo("Registration Success", "Account created successfully! Please log in.")
            for entry in self.entries.values():
                entry.delete(0, 'end')
            self.controller.show_frame("LoginScreen")
        except mysql.connector.Error as err:
            messagebox.showerror("Registration Error", f"Failed to create account: {err}")
        finally:
            cursor.close()
            conn.close()

class CustomerDashboard(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        dashboard_frame = ttk.Frame(self, padding=25)
        dashboard_frame.pack(expand=True, fill="both")

        header_frame = ttk.Frame(dashboard_frame)
        header_frame.pack(fill='x', pady=10, anchor="n")
        self.welcome_label = ttk.Label(header_frame, text="", font=("Helvetica", 22, "bold"))
        self.welcome_label.pack(side="left")
        ttk.Button(header_frame, text="Logout", command=self.logout).pack(side="right")

        columns = ("tracking_id", "recipient_name", "status", "estimated_delivery_date")
        self.tree = ttk.Treeview(dashboard_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=200, anchor="center")
        self.tree.pack(expand=True, fill="both", pady=20)

        action_frame = ttk.Frame(dashboard_frame)
        action_frame.pack(pady=10, fill='x', side="bottom")
        ttk.Button(action_frame, text="➕ Book New Shipment", command=self.book_shipment).pack(side="left", padx=10)
        ttk.Button(action_frame, text="🚚 Track Shipment", command=self.track_shipment).pack(side="left", padx=10)
        ttk.Button(action_frame, text="❌ Cancel Shipment", command=self.cancel_shipment).pack(side="left", padx=10)

    def logout(self):
        self.controller.current_user_id = None
        self.controller.current_user_name = ""
        self.controller.show_frame("LoginScreen")

    def refresh_data(self):
        self.welcome_label.config(text=f"Welcome, {self.controller.current_user_name}")
        for item in self.tree.get_children(): self.tree.delete(item)
        if not self.controller.current_user_id: return

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT tracking_id, recipient_name, status, estimated_delivery_date FROM shipments WHERE customer_id = %s ORDER BY created_at DESC", (self.controller.current_user_id,))
        for shipment in cursor.fetchall():
            self.tree.insert("", "end", values=list(shipment.values()))
        cursor.close()
        conn.close()

    def book_shipment(self): 
        BookShipmentWindow(self)

    def track_shipment(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Track Shipment", "Please select a shipment to track.")
            return
        tracking_id = self.tree.item(selected_item)['values'][0]
        TrackShipmentWindow(self, tracking_id)

    def cancel_shipment(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Cancel Shipment", "Please select a shipment to cancel.")
            return
        
        details = self.tree.item(selected_item)['values']
        tracking_id, status = details[0], details[2]

        if status != 'Pending':
            messagebox.showerror("Error", "Cannot cancel a shipment that is already in transit or delivered.")
            return

        if messagebox.askyesno("Confirm Cancellation", f"Are you sure you want to cancel shipment {tracking_id}?"):
            conn = self.controller.get_db_connection()
            if not conn: return
            cursor = conn.cursor()
            cursor.execute("UPDATE shipments SET status = 'Cancelled' WHERE tracking_id = %s", (tracking_id,))
            conn.commit()
            messagebox.showinfo("Success", "Shipment has been cancelled.")
            self.refresh_data()
            cursor.close()
            conn.close()

class AdminDashboard(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        header_frame = ttk.Frame(self, padding=(25, 15, 25, 0))
        header_frame.pack(fill='x')
        self.welcome_label = ttk.Label(header_frame, text="", font=("Helvetica", 22, "bold"))
        self.welcome_label.pack(side="left")
        ttk.Button(header_frame, text="Logout", command=lambda: controller.show_frame("LoginScreen")).pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both", padx=25, pady=15)

        self.shipments_tab = self.create_shipments_tab(notebook)
        self.customers_tab = self.create_customers_tab(notebook)
        notebook.add(self.shipments_tab, text="Manage Shipments")
        notebook.add(self.customers_tab, text="Manage Customers")

    def create_shipments_tab(self, parent):
        tab = ttk.Frame(parent, padding=15)
        columns = ("tracking_id", "customer_id", "sender_name", "recipient_name", "status", "estimated_delivery_date")
        self.shipments_tree = ttk.Treeview(tab, columns=columns, show="headings")
        for col in columns: self.shipments_tree.heading(col, text=col.replace("_", " ").title())
        self.shipments_tree.pack(expand=True, fill="both")

        action_frame = ttk.Frame(tab)
        action_frame.pack(pady=15, fill='x')
        ttk.Button(action_frame, text="✏️ Edit Shipment", command=self.open_edit_shipment_window).pack(side="left", padx=10)
        ttk.Button(action_frame, text="🔄 Update Status", command=self.open_update_status_window).pack(side="left", padx=10)
        return tab

    def create_customers_tab(self, parent):
        tab = ttk.Frame(parent, padding=15)
        columns = ("customer_id", "full_name", "username", "email", "phone_number")
        self.customers_tree = ttk.Treeview(tab, columns=columns, show="headings")
        for col in columns:
            self.customers_tree.heading(col, text=col.replace("_", " ").title())
        self.customers_tree.pack(expand=True, fill="both")
        return tab

    def open_edit_shipment_window(self):
        selected_item = self.shipments_tree.focus()
        if not selected_item:
            messagebox.showwarning("Edit Shipment", "Please select a shipment to edit.")
            return
        tracking_id = self.shipments_tree.item(selected_item)['values'][0]
        EditShipmentWindow(self, tracking_id)

    def open_update_status_window(self):
        selected_item = self.shipments_tree.focus()
        if not selected_item:
            messagebox.showwarning("Update Status", "Please select a shipment to update.")
            return
        values = self.shipments_tree.item(selected_item)['values']
        tracking_id, current_status = values[0], values[4]
        UpdateStatusWindow(self, tracking_id, current_status)

    def refresh_data(self):
        self.welcome_label.config(text=f"Admin Panel - Welcome, {self.controller.current_user_name}")
        
        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)

        # Refresh Shipments
        for item in self.shipments_tree.get_children(): self.shipments_tree.delete(item)
        cursor.execute("SELECT tracking_id, customer_id, sender_name, recipient_name, status, estimated_delivery_date FROM shipments ORDER BY created_at DESC")
        for row in cursor.fetchall(): self.shipments_tree.insert("", "end", values=list(row.values()))

        # Refresh Customers
        for item in self.customers_tree.get_children(): self.customers_tree.delete(item)
        cursor.execute("SELECT customer_id, full_name, username, email, phone_number FROM customers ORDER BY created_at DESC")
        for row in cursor.fetchall(): self.customers_tree.insert("", "end", values=list(row.values()))
        
        cursor.close()
        conn.close()

# --- Toplevel Windows for specific tasks ---
class BookShipmentWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Book a New Shipment")
        self.geometry("550x650")
        self.transient(parent)
        self.grab_set()
        self.controller = parent.controller
        self.configure(bg="#2c3e50")

        main_frame = ttk.Frame(self, padding=25)
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text="New Shipment Details", font=("Helvetica", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 25))

        fields = ["Sender Name:", "Sender Address:", "Recipient Name:", "Recipient Address:", "Package Description:", "Weight (kg):", "Estimated Delivery (YYYY-MM-DD):"]
        self.entries = {}
        for i, field in enumerate(fields):
            ttk.Label(main_frame, text=field).grid(row=i+1, column=0, sticky="w", pady=8, padx=5)
            entry = ttk.Entry(main_frame, width=40, font=("Helvetica", 11))
            entry.grid(row=i+1, column=1, pady=8, padx=5)
            self.entries[field] = entry

        submit_btn = ttk.Button(main_frame, text="Submit Shipment", command=self.submit_shipment)
        submit_btn.grid(row=len(fields)+1, column=0, columnspan=2, pady=(30, 0))

    def submit_shipment(self):
        values = {key.replace(":", "").replace(" (kg)", "").replace(" (YYYY-MM-DD)", "").replace(" ", "_").lower(): entry.get() for key, entry in self.entries.items()}
        
        if not all([values['sender_name'], values['sender_address'], values['recipient_name'], values['recipient_address']]):
            messagebox.showerror("Error", "Please fill all sender and recipient details.")
            return

        tracking_id = 'SWIFT' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        customer_id = self.controller.current_user_id

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
            sql = """INSERT INTO shipments (tracking_id, customer_id, sender_name, sender_address, recipient_name, recipient_address, package_description, weight, estimated_delivery_date)
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql, (tracking_id, customer_id, values['sender_name'], values['sender_address'], values['recipient_name'], values['recipient_address'], values['package_description'], float(values.get('weight', 0.0)), values.get('estimated_delivery')))
            conn.commit()
            messagebox.showinfo("Success", f"Shipment booked successfully!\nTracking ID: {tracking_id}")
            self.destroy()
            self.master.refresh_data()
        except (mysql.connector.Error, ValueError) as err:
            messagebox.showerror("Error", f"Failed to book shipment: {err}")
        finally:
            cursor.close()
            conn.close()

class TrackShipmentWindow(tk.Toplevel):
    def __init__(self, parent, tracking_id):
        super().__init__(parent)
        self.title(f"Tracking Details - {tracking_id}")
        self.geometry("600x400")
        self.transient(parent)
        self.grab_set()
        self.controller = parent.controller
        self.configure(bg="#2c3e50")

        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text=f"Tracking ID: {tracking_id}", font=("Helvetica", 14, "bold")).pack(anchor="w")

        columns = ("timestamp", "status", "location")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.title())
        self.tree.pack(expand=True, fill="both", pady=10)

        self.load_tracking_history(tracking_id)

    def load_tracking_history(self, tracking_id):
        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT created_at, sender_address FROM shipments WHERE tracking_id = %s", (tracking_id,))
            initial_status = cursor.fetchone()
            if initial_status:
                self.tree.insert("", "end", values=(initial_status['created_at'], "Pending", initial_status['sender_address']))

            cursor.execute("SELECT updated_at, status_update, location FROM tracking_history WHERE shipment_id = (SELECT shipment_id FROM shipments WHERE tracking_id = %s) ORDER BY updated_at ASC", (tracking_id,))
            for record in cursor.fetchall():
                self.tree.insert("", "end", values=list(record.values()))
        finally:
            cursor.close()
            conn.close()

class UpdateStatusWindow(tk.Toplevel):
    def __init__(self, parent, tracking_id, current_status):
        super().__init__(parent)
        self.title("Update Shipment Status")
        self.geometry("450x300")
        self.transient(parent)
        self.grab_set()
        self.controller = parent.controller
        self.tracking_id = tracking_id
        self.configure(bg="#2c3e50")

        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text=f"Updating: {tracking_id}", font=("Helvetica", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(main_frame, text="New Status:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.status_var = tk.StringVar()
        status_options = ['Pending', 'In Transit', 'Out for Delivery', 'Delivered', 'Cancelled']
        self.status_menu = ttk.Combobox(main_frame, textvariable=self.status_var, values=status_options, state="readonly")
        self.status_menu.set(current_status)
        self.status_menu.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(main_frame, text="Current Location:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.location_entry = ttk.Entry(main_frame, width=30)
        self.location_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        submit_btn = ttk.Button(main_frame, text="Submit Update", command=self.submit_update)
        submit_btn.grid(row=3, column=0, columnspan=2, pady=20)

    def submit_update(self):
        new_status = self.status_var.get()
        location = self.location_entry.get()

        if not new_status:
            messagebox.showerror("Error", "Please select a status.")
            return
        if new_status in ['In Transit', 'Out for Delivery'] and not location:
            messagebox.showerror("Error", "Location is required for this status.")
            return

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE shipments SET status = %s WHERE tracking_id = %s", (new_status, self.tracking_id))
            
            cursor.execute("SELECT shipment_id FROM shipments WHERE tracking_id = %s", (self.tracking_id,))
            shipment_id = cursor.fetchone()[0]
            
            cursor.execute("INSERT INTO tracking_history (shipment_id, location, status_update) VALUES (%s, %s, %s)",
                           (shipment_id, location, new_status))
            
            conn.commit()
            messagebox.showinfo("Success", "Shipment status updated successfully.")
            self.destroy()
            self.master.refresh_data()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Failed to update status: {err}")
        finally:
            cursor.close()
            conn.close()

class EditShipmentWindow(tk.Toplevel):
    def __init__(self, parent, tracking_id):
        super().__init__(parent)
        self.title("Edit Shipment Details")
        self.geometry("550x650")
        self.transient(parent)
        self.grab_set()
        self.controller = parent.controller
        self.tracking_id = tracking_id
        
        self.configure(bg="#2c3e50")

        main_frame = ttk.Frame(self, padding=25)
        main_frame.pack(expand=True, fill="both")

        ttk.Label(main_frame, text=f"Editing: {tracking_id}", font=("Helvetica", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 25))

        self.fields = ["Sender Name:", "Sender Address:", "Recipient Name:", "Recipient Address:", "Package Description:", "Weight (kg):", "Estimated Delivery (YYYY-MM-DD):"]
        self.entries = {}
        for i, field_text in enumerate(self.fields):
            ttk.Label(main_frame, text=field_text).grid(row=i+1, column=0, sticky="w", pady=8, padx=5)
            entry = ttk.Entry(main_frame, width=40, font=("Helvetica", 11))
            entry.grid(row=i+1, column=1, pady=8, padx=5)
            self.entries[field_text] = entry

        self.load_shipment_data()

        submit_btn = ttk.Button(main_frame, text="Save Changes", command=self.save_changes)
        submit_btn.grid(row=len(self.fields)+1, column=0, columnspan=2, pady=(30, 0))

    def load_shipment_data(self):
        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT sender_name, sender_address, recipient_name, recipient_address, package_description, weight, estimated_delivery_date FROM shipments WHERE tracking_id = %s", (self.tracking_id,))
        data = cursor.fetchone()
        if data:
            data_map = {
                "Sender Name:": data.get('sender_name', ''), "Sender Address:": data.get('sender_address', ''),
                "Recipient Name:": data.get('recipient_name', ''), "Recipient Address:": data.get('recipient_address', ''),
                "Package Description:": data.get('package_description', ''), "Weight (kg):": str(data.get('weight', '')),
                "Estimated Delivery (YYYY-MM-DD):": str(data.get('estimated_delivery_date', ''))
            }
            for field, value in data_map.items():
                self.entries[field].insert(0, value or "")
        cursor.close()
        conn.close()

    def save_changes(self):
        values = {
            'sender_name': self.entries["Sender Name:"].get(), 'sender_address': self.entries["Sender Address:"].get(),
            'recipient_name': self.entries["Recipient Name:"].get(), 'recipient_address': self.entries["Recipient Address:"].get(),
            'package_description': self.entries["Package Description:"].get(), 'weight': self.entries["Weight (kg):"].get(),
            'estimated_delivery_date': self.entries["Estimated Delivery (YYYY-MM-DD):"].get()
        }

        conn = self.controller.get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
            sql = """UPDATE shipments SET sender_name=%s, sender_address=%s, recipient_name=%s, recipient_address=%s,
                     package_description=%s, weight=%s, estimated_delivery_date=%s WHERE tracking_id=%s"""
            cursor.execute(sql, (
                values['sender_name'], values['sender_address'], values['recipient_name'], values['recipient_address'],
                values['package_description'], float(values['weight']), values['estimated_delivery_date'], self.tracking_id
            ))
            conn.commit()
            messagebox.showinfo("Success", "Shipment details updated successfully.")
            self.destroy()
            self.master.refresh_data()
        except (mysql.connector.Error, ValueError) as err:
            messagebox.showerror("Error", f"Failed to update shipment: {err}")
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    app = CourierApp()
    app.mainloop()
