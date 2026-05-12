import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class StudiosWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Studios Management")
        self.window.geometry("850x650")
        self.window.configure(bg="#f8f9fa")

        self.wing_map = {}
        self.selected_id = None

        # --- Style Configuration ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=35)
        style.configure("Treeview.Heading", background="#1e272e", foreground="white", font=("Segoe UI", 11, "bold"))

        # --- Header ---
        header = tk.Frame(self.window, bg="#1e272e", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="🏢 STUDIOS MANAGEMENT", font=("Segoe UI", 18, "bold"), bg="#1e272e", fg="white").pack()

        frame = tk.Frame(self.window, bg="#f8f9fa", pady=20)
        frame.pack(fill=tk.X, padx=40)

        # Row 0: Name
        tk.Label(frame, text="Studio Name:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=10, sticky="w")

        # Row 0: Wing
        tk.Label(frame, text="Wing:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=2, sticky="w", padx=(20,0))
        self.wing_combo = ttk.Combobox(frame, state="readonly", width=27)
        self.wing_combo.grid(row=0, column=3, padx=10)

        # Row 1: Studio Type
        tk.Label(frame, text="Studio Type:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=15)
        self.type_combo = ttk.Combobox(frame, values=["Music", "Podcast", "Video", "Editing"], state="readonly", width=28)
        self.type_combo.grid(row=1, column=1, padx=10, sticky="w")

        # --- Action Buttons ---
        btn_frame = tk.Frame(self.window, bg="#f8f9fa")
        btn_frame.pack(pady=10)

        btns = [
            ("➕ Add Studio", self.add, "#2ecc71"),
            ("🔄 Update", self.update, "#3498db"),
            ("🗑️ Delete", self.delete, "#e74c3c")
        ]

        for text, cmd, color in btns:
            tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white", 
                      width=15, relief=tk.FLAT, font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side=tk.LEFT, padx=8)

        self.tree = ttk.Treeview(self.window, columns=("ID", "Name", "Wing", "Type"), show="headings")
        
        headings = [("ID", 60), ("Name", 200), ("Wing", 150), ("Type", 150)]
        for col, width in headings:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        self.tree.bind("<ButtonRelease-1>", self.select)

        self.load_wings()
        self.load_data()

    def load_wings(self):
        wings = execute_query("SELECT WingID, WingName FROM Wing")
        if wings:
            self.wing_combo["values"] = [w[1] for w in wings]
            for w in wings: self.wing_map[w[1]] = w[0]

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        query = """
            SELECT s.StudioID, s.StudioName, w.WingName, s.StudioType
            FROM Studio s 
            JOIN Wing w ON s.WingID = w.WingID
        """
        rows = execute_query(query)
        if rows:
            for r in rows:
                self.tree.insert("", tk.END, values=r)

    def select(self, e):
        item = self.tree.selection()
        if item:
            data = self.tree.item(item[0])["values"]
            self.selected_id = data[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, data[1])
            self.wing_combo.set(data[2])
            self.type_combo.set(data[3])

    def add(self):
        name = self.name_entry.get()
        wing_name = self.wing_combo.get()
        st_type = self.type_combo.get()

        if not all([name, wing_name, st_type]):
            messagebox.showwarning("Warning", "Studio Name, Wing, and Type are required!")
            return

        query = "INSERT INTO Studio (StudioName, WingID, StudioType) VALUES (?, ?, ?)"
        if execute_query(query, (name, self.wing_map[wing_name], st_type), fetch=False):
            self.load_data()
            messagebox.showinfo("Success", "Studio added successfully!")
            self.clear_fields()

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("Selection", "Please select a studio to update")
            return
            
        query = "UPDATE Studio SET StudioName=?, WingID=?, StudioType=? WHERE StudioID=?"
        if execute_query(query, (self.name_entry.get(), self.wing_map[self.wing_combo.get()], 
                               self.type_combo.get(), self.selected_id), fetch=False):
            self.load_data()
            messagebox.showinfo("Success", "Studio updated")

    def delete(self):
        if not self.selected_id: return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this studio?"):
            success = execute_query("DELETE FROM Studio WHERE StudioID=?", (self.selected_id,), fetch=False)
            if success:
                self.load_data()
                self.selected_id = None
                self.clear_fields()
            else:
                messagebox.showerror("Constraint Error", "Can't delete: Studio is linked to existing sessions.")

    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.wing_combo.set('')
        self.type_combo.set('')
        self.selected_id = None