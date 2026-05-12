import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query


class WingsWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Wings Management")
        self.window.geometry("700x500")
        self.window.configure(bg="#ecf0f1")

        # Title
        title = tk.Label(
            self.window,
            text="Wings Management",
            font=("Arial", 18, "bold"),
            bg="#34495e",
            fg="white",
            pady=15
        )
        title.pack(fill=tk.X)

        # Input Frame
        input_frame = tk.Frame(self.window, bg="#ecf0f1", pady=20)
        input_frame.pack(fill=tk.X, padx=20)

        # Wing Name
        tk.Label(
            input_frame,
            text="Wing Name:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)

        self.wing_name_entry = tk.Entry(input_frame, width=25, font=("Arial", 11))
        self.wing_name_entry.grid(row=0, column=1, pady=5, padx=5)

        # Floor
        tk.Label(
            input_frame,
            text="Floor:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=0, column=2, sticky=tk.W, pady=5, padx=5)

        self.floor_entry = tk.Entry(input_frame, width=20, font=("Arial", 11))
        self.floor_entry.grid(row=0, column=3, pady=5, padx=5)

        # Buttons Frame
        button_frame = tk.Frame(self.window, bg="#ecf0f1", pady=10)
        button_frame.pack()

        tk.Button(
            button_frame,
            text="➕ Add",
            command=self.add_wing,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="✏️ Update",
            command=self.update_wing,
            bg="#f39c12",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="🗑️ Delete",
            command=self.delete_wing,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        # Table Frame
        table_frame = tk.Frame(self.window, bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Wing Name", "Floor"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=15
        )

        scrollbar.config(command=self.tree.yview)

        # Headings
        self.tree.heading("ID", text="Wing ID")
        self.tree.heading("Wing Name", text="Wing Name")
        self.tree.heading("Floor", text="Floor")

        # Columns
        self.tree.column("ID", width=100, anchor=tk.CENTER)
        self.tree.column("Wing Name", width=250, anchor=tk.W)
        self.tree.column("Floor", width=150, anchor=tk.CENTER)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Select Event
        self.tree.bind("<ButtonRelease-1>", self.on_select)

        self.selected_id = None

        # Load Data
        self.load_wings()

    def load_wings(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        query = "SELECT WingID, WingName, Floor FROM Wing ORDER BY WingID"
        rows = execute_query(query, fetch=True)

        if rows:
            for row in rows:
                self.tree.insert("", tk.END, values=row)

    def on_select(self, event):

        selected = self.tree.selection()

        if selected:
            item = self.tree.item(selected[0])
            values = item['values']

            self.selected_id = values[0]

            self.wing_name_entry.delete(0, tk.END)
            self.wing_name_entry.insert(0, values[1])

            self.floor_entry.delete(0, tk.END)
            self.floor_entry.insert(0, values[2])

    def add_wing(self):

        wing_name = self.wing_name_entry.get().strip()
        floor = self.floor_entry.get().strip()

        if not wing_name or not floor:
            messagebox.showwarning("Warning", "Please fill all fields!")
            return

        query = "INSERT INTO Wing (WingName, Floor) VALUES (?, ?)"
        result = execute_query(query, params=(wing_name, floor), fetch=False)

        if result:
            messagebox.showinfo("Success", "Wing added successfully!")
            self.clear_fields()
            self.load_wings()
        else:
            messagebox.showerror("Error", "Failed to add wing!")

    def update_wing(self):
        """تعديل Wing"""

        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a wing!")
            return

        wing_name = self.wing_name_entry.get().strip()
        floor = self.floor_entry.get().strip()

        if not wing_name or not floor:
            messagebox.showwarning("Warning", "Please fill all fields!")
            return

        query = "UPDATE Wing SET WingName=?, Floor=? WHERE WingID=?"

        result = execute_query(
            query,
            params=(wing_name, floor, self.selected_id),
            fetch=False
        )

        if result:
            messagebox.showinfo("Success", "Wing updated successfully!")
            self.clear_fields()
            self.load_wings()
        else:
            messagebox.showerror("Error", "Failed to update wing!")

    def delete_wing(self):

        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a wing!")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this wing?"
        )

        if not confirm:
            return

        query = "DELETE FROM Wing WHERE WingID=?"

        result = execute_query(
            query,
            params=(self.selected_id,),
            fetch=False
        )

        if result:
            messagebox.showinfo("Success", "Wing deleted successfully!")
            self.clear_fields()
            self.load_wings()
        else:
            messagebox.showerror(
                "Error",
                "Failed to delete wing! (may be used by studios)"
            )

    def clear_fields(self):

        self.wing_name_entry.delete(0, tk.END)
        self.floor_entry.delete(0, tk.END)
        self.selected_id = None