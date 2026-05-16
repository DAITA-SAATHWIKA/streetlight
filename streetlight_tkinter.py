from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

import database


# Matplotlib must use TkAgg backend for Tkinter embedding.
import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


ISSUE_TYPES = ["Not working", "Flickering", "Damaged"]
STATUS_PENDING = "Pending"
STATUS_RESOLVED = "Resolved"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Street Light Fault Reporting (Tkinter + MySQL)")
        self.geometry("980x600")
        self.resizable(True, True)

        # Holds currently logged-in identity
        self.current_role: Optional[str] = None  # "user" | "admin"
        self.current_user_id: Optional[int] = None
        self.current_user_name: Optional[str] = None

        # Make sure DB exists and has dummy rows
        try:
            database.ensure_seed_data()
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not connect/create DB:\n{e}")
            raise

        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self._show_login()

    def _clear_container(self):
        for child in self.container.winfo_children():
            child.destroy()

    def _set_session(self, role: str, user_id: int, user_name: str):
        self.current_role = role
        self.current_user_id = user_id
        self.current_user_name = user_name

    def _show_login(self):
        self._clear_container()
        LoginFrame(self.container, self).pack(fill="both", expand=True)

    def _show_register(self):
        self._clear_container()
        RegisterFrame(self.container, self).pack(fill="both", expand=True)

    def _show_user_dashboard(self):
        self._clear_container()
        UserDashboardFrame(self.container, self).pack(fill="both", expand=True)

    def _show_admin_dashboard(self):
        self._clear_container()
        AdminDashboardFrame(self.container, self).pack(fill="both", expand=True)

    def logout(self):
        self.current_role = None
        self.current_user_id = None
        self.current_user_name = None
        self._show_login()

    def open_analytics_window(self):
        AnalyticsWindow(self, title="Analytics")

    def open_register_admin_window(self):
        RegisterAdminWindow(self)


class LoginFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Login", font=("Arial", 20, "bold")).pack(pady=20)

        box = tk.Frame(self, padx=16, pady=16)
        box.pack(pady=10)

        tk.Label(box, text="Login as:").grid(row=0, column=0, sticky="w", pady=8)
        self.role_var = tk.StringVar(value="user")
        role_combo = ttk.Combobox(box, textvariable=self.role_var, state="readonly", width=20)
        role_combo["values"] = ("user", "admin")
        role_combo.grid(row=0, column=1, sticky="w", pady=8)

        tk.Label(box, text="Email:").grid(row=1, column=0, sticky="w", pady=8)
        self.email_entry = tk.Entry(box, width=30)
        self.email_entry.grid(row=1, column=1, sticky="w", pady=8)

        tk.Label(box, text="Password:").grid(row=2, column=0, sticky="w", pady=8)
        self.password_entry = tk.Entry(box, width=30, show="*")
        self.password_entry.grid(row=2, column=1, sticky="w", pady=8)

        btn_row = tk.Frame(self)
        btn_row.pack(pady=18)

        tk.Button(btn_row, text="Login", width=16, command=self.login).grid(row=0, column=0, padx=8)
        tk.Button(btn_row, text="Register (User)", width=20, command=self.app._show_register).grid(
            row=0, column=1, padx=8
        )

        # Dummy logins
        tk.Label(
            self,
            text="Dummy Login:\n"
            "User: demo.user@example.com / demo123\n"
            "Admin: admin@example.com / admin123",
            fg="gray",
            justify="left",
        ).pack(pady=10)

    def login(self):
        role = self.role_var.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not email or not password:
            messagebox.showwarning("Missing Info", "Please enter email and password.")
            return

        try:
            if role == "user":
                user = database.login_user(email, password)
                if not user:
                    messagebox.showerror("Login Failed", "Invalid user credentials.")
                    return
                self.app._set_session("user", user["id"], user["name"])
                self.app._show_user_dashboard()
            else:
                admin = database.login_admin(email, password)
                if not admin:
                    messagebox.showerror("Login Failed", "Invalid admin credentials.")
                    return
                self.app._set_session("admin", admin["id"], admin["name"])
                self.app._show_admin_dashboard()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class RegisterFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="User Registration", font=("Arial", 18, "bold")).pack(pady=20)

        box = tk.Frame(self, padx=16, pady=16)
        box.pack(pady=10)

        tk.Label(box, text="Name:").grid(row=0, column=0, sticky="w", pady=8)
        self.name_entry = tk.Entry(box, width=32)
        self.name_entry.grid(row=0, column=1, sticky="w", pady=8)

        tk.Label(box, text="Email:").grid(row=1, column=0, sticky="w", pady=8)
        self.email_entry = tk.Entry(box, width=32)
        self.email_entry.grid(row=1, column=1, sticky="w", pady=8)

        tk.Label(box, text="Password:").grid(row=2, column=0, sticky="w", pady=8)
        self.password_entry = tk.Entry(box, width=32, show="*")
        self.password_entry.grid(row=2, column=1, sticky="w", pady=8)

        btns = tk.Frame(self)
        btns.pack(pady=18)
        tk.Button(btns, text="Create Account", width=18, command=self.register).grid(row=0, column=0, padx=8)
        tk.Button(btns, text="Back to Login", width=18, command=self.app._show_login).grid(row=0, column=1, padx=8)

    def register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not name or not email or not password:
            messagebox.showwarning("Missing Info", "Please fill all fields.")
            return
        if len(password) < 3:
            messagebox.showwarning("Weak Password", "Password must be at least 3 characters.")
            return

        try:
            user_id = database.register_user(name, email, password)
            messagebox.showinfo("Success", "Account created. Please login now.")
            self.app._show_login()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class UserDashboardFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app

        header = tk.Frame(self)
        header.pack(fill="x", pady=10)
        tk.Label(header, text="User Dashboard", font=("Arial", 16, "bold")).pack(side="left", padx=10)
        tk.Label(
            header, text=f"Logged in as: {self.app.current_user_name}", fg="gray"
        ).pack(side="left", padx=10)
        tk.Button(header, text="Logout", command=self.app.logout).pack(side="right", padx=10)

        # Complaint submit form
        form = tk.LabelFrame(self, text="Submit Complaint", padx=12, pady=12)
        form.pack(fill="x", padx=10, pady=10)

        tk.Label(form, text="Issue Type:").grid(row=0, column=0, sticky="w", pady=6)
        self.issue_type_var = tk.StringVar(value=ISSUE_TYPES[0])
        issue_combo = ttk.Combobox(form, textvariable=self.issue_type_var, values=ISSUE_TYPES, state="readonly", width=25)
        issue_combo.grid(row=0, column=1, sticky="w", pady=6)

        tk.Label(form, text="Location:").grid(row=1, column=0, sticky="w", pady=6)
        self.location_entry = tk.Entry(form, width=35)
        self.location_entry.grid(row=1, column=1, sticky="w", pady=6)

        tk.Label(form, text="Description:").grid(row=2, column=0, sticky="nw", pady=6)
        self.desc_text = tk.Text(form, width=40, height=4)
        self.desc_text.grid(row=2, column=1, sticky="w", pady=6)

        submit_row = tk.Frame(form)
        submit_row.grid(row=3, column=0, columnspan=2, pady=6)
        tk.Button(submit_row, text="Submit", width=14, command=self.submit_complaint).pack(side="left")
        tk.Button(submit_row, text="Show Analytics", width=18, command=self.app.open_analytics_window).pack(
            side="left", padx=10
        )
        tk.Button(submit_row, text="Refresh Complaints", width=18, command=self.refresh).pack(
            side="left"
        )

        # Complaints table
        table_box = tk.LabelFrame(self, text="Your Complaints", padx=12, pady=12)
        table_box.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "issue_type", "location", "description", "status", "created_at")
        self.tree = ttk.Treeview(table_box, columns=columns, show="headings", height=10)

        self.tree.heading("id", text="ID")
        self.tree.heading("issue_type", text="Issue Type")
        self.tree.heading("location", text="Location")
        self.tree.heading("description", text="Description")
        self.tree.heading("status", text="Status")
        self.tree.heading("created_at", text="Created At")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("issue_type", width=130)
        self.tree.column("location", width=200)
        self.tree.column("description", width=260)
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("created_at", width=180)

        vsb = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        user_id = self.app.current_user_id
        if not user_id:
            return

        try:
            complaints = database.get_user_complaints(user_id)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for c in complaints:
            self.tree.insert(
                "",
                "end",
                values=(
                    c["id"],
                    c["issue_type"],
                    c["location"],
                    (c["description"][:40] + "...") if len(c["description"]) > 43 else c["description"],
                    c["status"],
                    str(c["created_at"]),
                ),
            )

    def submit_complaint(self):
        user_id = self.app.current_user_id
        if not user_id:
            return

        issue_type = self.issue_type_var.get().strip()
        location = self.location_entry.get().strip()
        description = self.desc_text.get("1.0", "end").strip()

        if not issue_type or not location or not description:
            messagebox.showwarning("Missing Info", "Please fill issue type, location, and description.")
            return

        try:
            database.add_complaint(user_id, issue_type, location, description)
            messagebox.showinfo("Submitted", "Complaint submitted successfully.")
            self.location_entry.delete(0, "end")
            self.desc_text.delete("1.0", "end")
            self.refresh()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class AdminDashboardFrame(tk.Frame):
    def __init__(self, parent, app: App):
        super().__init__(parent)
        self.app = app
        self.selected_complaint_id: Optional[int] = None

        header = tk.Frame(self)
        header.pack(fill="x", pady=10)
        tk.Label(header, text="Admin Dashboard", font=("Arial", 16, "bold")).pack(side="left", padx=10)
        tk.Label(header, text=f"Logged in as: {self.app.current_user_name}", fg="gray").pack(side="left", padx=10)
        tk.Button(header, text="Logout", command=self.app.logout).pack(side="right", padx=10)

        # Analytics & Admin Registration
        top = tk.Frame(self)
        top.pack(fill="x", padx=10)
        tk.Button(top, text="Show Analytics", width=18, command=self.app.open_analytics_window).pack(side="right", padx=5)
        tk.Button(top, text="Register New Admin", width=20, command=self.app.open_register_admin_window).pack(side="right", padx=5)

        # Table
        table_box = tk.LabelFrame(self, text="All Complaints", padx=12, pady=12)
        table_box.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "user_name", "issue_type", "location", "description", "status", "created_at")
        self.tree = ttk.Treeview(table_box, columns=columns, show="headings", height=12)

        self.tree.heading("id", text="ID")
        self.tree.heading("user_name", text="User")
        self.tree.heading("issue_type", text="Issue Type")
        self.tree.heading("location", text="Location")
        self.tree.heading("description", text="Description")
        self.tree.heading("status", text="Status")
        self.tree.heading("created_at", text="Created At")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("user_name", width=140)
        self.tree.column("issue_type", width=120)
        self.tree.column("location", width=200)
        self.tree.column("description", width=270)
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("created_at", width=180)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        vsb = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Status update controls
        update_box = tk.LabelFrame(self, text="Update Complaint Status", padx=12, pady=12)
        update_box.pack(fill="x", padx=10, pady=10)

        tk.Label(update_box, text="Selected Complaint ID:").grid(row=0, column=0, sticky="w", pady=6)
        self.id_label = tk.Label(update_box, text="None", fg="gray")
        self.id_label.grid(row=0, column=1, sticky="w", pady=6, padx=8)

        tk.Label(update_box, text="New Status:").grid(row=1, column=0, sticky="w", pady=6)
        self.status_var = tk.StringVar(value=STATUS_RESOLVED)
        status_combo = ttk.Combobox(
            update_box,
            textvariable=self.status_var,
            values=[STATUS_PENDING, STATUS_RESOLVED],
            state="readonly",
            width=22,
        )
        status_combo.grid(row=1, column=1, sticky="w", pady=6, padx=8)

        btns = tk.Frame(update_box)
        btns.grid(row=2, column=0, columnspan=2, pady=6)
        tk.Button(btns, text="Update Status", width=15, command=self.update_status).pack(side="left", padx=6)
        tk.Button(btns, text="Refresh", width=10, command=self.refresh).pack(side="left", padx=6)

        self.refresh()

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            self.selected_complaint_id = None
            self.id_label.config(text="None")
            return
        values = self.tree.item(sel[0], "values")
        # columns[0] is id
        self.selected_complaint_id = int(values[0])
        self.id_label.config(text=str(self.selected_complaint_id))

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            complaints = database.get_all_complaints()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        for c in complaints:
            self.tree.insert(
                "",
                "end",
                values=(
                    c["id"],
                    c.get("user_name", ""),
                    c["issue_type"],
                    c["location"],
                    (c["description"][:45] + "...") if len(c["description"]) > 48 else c["description"],
                    c["status"],
                    str(c["created_at"]),
                ),
            )

        self.selected_complaint_id = None
        self.id_label.config(text="None")

    def update_status(self):
        if not self.selected_complaint_id:
            messagebox.showwarning("Select Row", "Please select a complaint from the table first.")
            return

        new_status = self.status_var.get().strip()
        if new_status not in (STATUS_PENDING, STATUS_RESOLVED):
            messagebox.showwarning("Invalid Status", "Please select a valid status.")
            return

        try:
            database.update_complaint_status(self.selected_complaint_id, new_status)
            messagebox.showinfo("Updated", "Complaint status updated.")
            self.refresh()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class RegisterAdminWindow(tk.Toplevel):
    def __init__(self, parent: App, title: str = "Register New Admin"):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x300")
        self.resizable(False, False)

        tk.Label(self, text="Register New Admin", font=("Arial", 14, "bold")).pack(pady=10)

        box = tk.Frame(self, padx=16, pady=16)
        box.pack(pady=10)

        tk.Label(box, text="Name:").grid(row=0, column=0, sticky="w", pady=8)
        self.name_entry = tk.Entry(box, width=25)
        self.name_entry.grid(row=0, column=1, sticky="w", pady=8)

        tk.Label(box, text="Email:").grid(row=1, column=0, sticky="w", pady=8)
        self.email_entry = tk.Entry(box, width=25)
        self.email_entry.grid(row=1, column=1, sticky="w", pady=8)

        tk.Label(box, text="Password:").grid(row=2, column=0, sticky="w", pady=8)
        self.password_entry = tk.Entry(box, width=25, show="*")
        self.password_entry.grid(row=2, column=1, sticky="w", pady=8)

        btns = tk.Frame(self)
        btns.pack(pady=10)
        tk.Button(btns, text="Create Admin", width=18, command=self.register_admin).grid(row=0, column=0, padx=8)
        tk.Button(btns, text="Close", width=10, command=self.destroy).grid(row=0, column=1, padx=8)

    def register_admin(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not name or not email or not password:
            messagebox.showwarning("Missing Info", "Please fill all fields.", parent=self)
            return
        if len(password) < 3:
            messagebox.showwarning("Weak Password", "Password must be at least 3 characters.", parent=self)
            return

        try:
            database.register_admin(name, email, password)
            messagebox.showinfo("Success", "New admin account created successfully.", parent=self)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)


class AnalyticsWindow(tk.Toplevel):
    def __init__(self, parent: App, title: str = "Analytics"):
        super().__init__(parent)
        self.title(title)
        self.geometry("900x600")

        container = tk.Frame(self, padx=10, pady=10)
        container.pack(fill="both", expand=True)

        tk.Label(container, text="Complaint Analytics", font=("Arial", 14, "bold")).pack(pady=8)

        self.figure = Figure(figsize=(9, 5), dpi=100)
        self.ax1 = self.figure.add_subplot(1, 2, 1)
        self.ax2 = self.figure.add_subplot(1, 2, 2)

        self.canvas = FigureCanvasTkAgg(self.figure, master=container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        tk.Button(container, text="Close", width=10, command=self.destroy).pack(pady=6)

        self._draw_charts()

    def _draw_charts(self):
        # Fetch live data
        try:
            status_dist = database.get_status_distribution()
            per_loc = database.get_complaints_per_location(limit=10)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        pending = int(status_dist.get(STATUS_PENDING, 0))
        resolved = int(status_dist.get(STATUS_RESOLVED, 0))
        total = pending + resolved

        self.ax1.clear()
        self.ax1.set_title("Status Distribution (Pending vs Resolved)")
        if total == 0:
            self.ax1.text(0.5, 0.5, "No complaints yet", ha="center", va="center")
        else:
            self.ax1.pie([pending, resolved], labels=[f"Pending ({pending})", f"Resolved ({resolved})"], autopct="%1.1f%%")

        self.ax2.clear()
        self.ax2.set_title("Complaints per Location (Top 10)")
        if not per_loc:
            self.ax2.text(0.5, 0.5, "No location data", ha="center", va="center")
        else:
            locations = [x[0] for x in per_loc]
            counts = [x[1] for x in per_loc]
            self.ax2.bar(range(len(locations)), counts)
            self.ax2.set_xticks(range(len(locations)))
            self.ax2.set_xticklabels(locations, rotation=45, ha="right", fontsize=9)
            for i, v in enumerate(counts):
                self.ax2.text(i, v + 0.1, str(v), ha="center", va="bottom", fontsize=9)

        self.figure.tight_layout()
        self.canvas.draw()


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()

