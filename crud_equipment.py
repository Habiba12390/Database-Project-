import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class EquipmentWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Equipment Management System")
        self.window.geometry("1000x750")
        self.window.configure(bg="#f8f9fa") 
        self.selected_id = None

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=35, background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background="#1e272e", foreground="white")
        style.map("Treeview", background=[('selected', '#3498db')]) # لون أزرق عند الاختيار

        # --- 🔝 Header ---
        header = tk.Frame(self.window, bg="#1e272e", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="🛠️ EQUIPMENT INVENTORY", font=("Segoe UI", 20, "bold"), bg="#1e272e", fg="white").pack()

        form_container = tk.Frame(self.window, bg="#f8f9fa", pady=20)
        form_container.pack(fill=tk.X, padx=40)

        tk.Label(form_container, text="Serial Number:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.ent_serial = ttk.Entry(form_container, width=25)
        self.ent_serial.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_container, text="Equipment Name:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=2, sticky="w", pady=5, padx=(20,0))
        self.ent_name = ttk.Entry(form_container, width=25)
        self.ent_name.grid(row=0, column=3, padx=10, pady=5)

        tk.Label(form_container, text="Equipment Type:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.cmb_type = ttk.Combobox(form_container, values=["Camera", "Lighting", "Audio", "Grip"], state="readonly", width=23)
        self.cmb_type.grid(row=1, column=1, padx=10, pady=10)

        btn_frame = tk.Frame(self.window, bg="#f8f9fa")
        btn_frame.pack(pady=10)

        self.btn_add = tk.Button(btn_frame, text="➕ Add Item", command=self.add_item, 
                                 bg="#2ecc71", fg="white", font=("Segoe UI", 10, "bold"), 
                                 width=15, relief=tk.FLAT, cursor="hand2")
        self.btn_add.pack(side=tk.LEFT, padx=10)

        self.btn_update = tk.Button(btn_frame, text="🔄 Update", command=self.update_item, 
                                    bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"), 
                                    width=15, relief=tk.FLAT, cursor="hand2")
        self.btn_update.pack(side=tk.LEFT, padx=10)

        self.btn_delete = tk.Button(btn_frame, text="🗑️ Delete", command=self.delete_item, 
                                    bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"), 
                                    width=15, relief=tk.FLAT, cursor="hand2")
        self.btn_delete.pack(side=tk.LEFT, padx=10)

        # --- 📊 Table (Treeview) ---
        table_frame = tk.Frame(self.window, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)

        self.tree = ttk.Treeview(table_frame, columns=("ID", "Serial", "Name", "Type"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Serial", text="Serial Number")
        self.tree.heading("Name", text="Equipment Name")
        self.tree.heading("Type", text="Type")
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Serial", width=150)
        self.tree.column("Name", width=250)
        self.tree.column("Type", width=150)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Bindings & Loading
        self.tree.bind("<<TreeviewSelect>>", self.get_selected)
        self.load_data()

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        query = "SELECT EquipmentID, SerialNumber, EquipmentName, EquipmentType FROM Equipment"
        rows = execute_query(query)
        if rows:
            for row in rows:
                self.tree.insert("", tk.END, values=row)

    def get_selected(self, event):
        selected = self.tree.selection()
        if not selected: return
        val = self.tree.item(selected[0])['values']
        self.selected_id = val[0]
        self.ent_serial.delete(0, tk.END); self.ent_serial.insert(0, val[1])
        self.ent_name.delete(0, tk.END); self.ent_name.insert(0, val[2])
        self.cmb_type.set(val[3])

    def add_item(self):
        q = "INSERT INTO Equipment (SerialNumber, EquipmentName, EquipmentType, PurchaseDate) VALUES (?, ?, ?, '2024-01-01')"
        params = (self.ent_serial.get(), self.ent_name.get(), self.cmb_type.get())
        
        if not params[0] or not params[1]:
            messagebox.showwarning("Warning", "Please fill Name and Serial!")
            return

        if execute_query(q, params, fetch=False):
            messagebox.showinfo("Success", "Equipment added successfully")
            self.clear_entries()
            self.load_data()

    def update_item(self):
        if not self.selected_id: 
            messagebox.showwarning("Warning", "Select an item to update")
            return
        q = "UPDATE Equipment SET SerialNumber=?, EquipmentName=?, EquipmentType=? WHERE EquipmentID=?"
        params = (self.ent_serial.get(), self.ent_name.get(), self.cmb_type.get(), self.selected_id)
        if execute_query(q, params, fetch=False):
            messagebox.showinfo("Success", "Updated successfully")
            self.load_data()

    def delete_item(self):
        if not self.selected_id: return
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this item?")
        if confirm:
            if execute_query("DELETE FROM Equipment WHERE EquipmentID=?", (self.selected_id,), fetch=False):
                self.clear_entries()
                self.load_data()

    def clear_entries(self):
        self.ent_serial.delete(0, tk.END)
        self.ent_name.delete(0, tk.END)
        self.cmb_type.set('')
        self.selected_id = None