import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class AssignmentWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Equipment Assignment")
        self.window.geometry("800x650")
        self.window.configure(bg="#f8f9fa")

        self.sessions_map = {}
        self.equip_map = {}
        self.pro_map = {}

        # Header
        header = tk.Frame(self.window, bg="#1e272e", pady=25)
        header.pack(fill=tk.X)
        tk.Label(header, text="🔗 EQUIPMENT ASSIGNMENT", font=("Segoe UI", 20, "bold"), bg="#1e272e", fg="white").pack()

        # Main Form Container
        form_container = tk.Frame(self.window, bg="#f8f9fa", pady=30)
        form_container.pack()

        fields = [
            ("Select Session:", "session_combo"),
            ("Select Equipment:", "equip_combo"),
            ("Responsible Person:", "pro_combo"),
            ("Return Condition:", "return_entry")
        ]

        for i, (label_text, var_name) in enumerate(fields):
            tk.Label(form_container, text=label_text, bg="#f8f9fa", font=("Segoe UI", 11)).grid(row=i, column=0, sticky="e", pady=12, padx=10)
            
            if "combo" in var_name:
                setattr(self, var_name, ttk.Combobox(form_container, width=40, state="readonly"))
                getattr(self, var_name).grid(row=i, column=1, pady=12)
            else:
                setattr(self, var_name, ttk.Entry(form_container, width=43))
                getattr(self, var_name).grid(row=i, column=1, pady=12)

        tk.Button(self.window, text="🔗 COMPLETE ASSIGNMENT", command=self.assign,
                  bg="#2ecc71", fg="white", font=("Segoe UI", 12, "bold"), 
                  width=35, height=2, relief=tk.FLAT, cursor="hand2").pack(pady=20)

        tk.Label(self.window, text="Note: Assignment date is recorded automatically.", 
                 font=("Segoe UI", 9, "italic"), bg="#f8f9fa", fg="#95a5a6").pack()

        self.load_combos()

    def load_combos(self):
        sessions = execute_query("SELECT SessionID, SessionDate FROM Session")
        if sessions:
            vals = []
            for s in sessions:
                txt = f"Session ID: {s[0]} | Date: {str(s[1]).split(' ')[0]}"
                vals.append(txt); self.sessions_map[txt] = s[0]
            self.session_combo['values'] = vals

        equips = execute_query("SELECT EquipmentID, EquipmentName FROM Equipment")
        if equips:
            vals = []
            for e in equips:
                self.equip_map[e[1]] = e[0]; vals.append(e[1])
            self.equip_combo['values'] = vals

        pros = execute_query("SELECT ProfessionalID, FullName FROM Professional")
        if pros:
            vals = []
            for p in pros:
                self.pro_map[p[1]] = p[0]; vals.append(p[1])
            self.pro_combo['values'] = vals

    def assign(self):
        s_id = self.sessions_map.get(self.session_combo.get())
        e_id = self.equip_map.get(self.equip_combo.get())
        p_id = self.pro_map.get(self.pro_combo.get())
        r_cond = self.return_entry.get()

        if not all([s_id, e_id, p_id]):
            messagebox.showwarning("Warning", "Please select all required fields!")
            return

        query = "INSERT INTO Equipment_Assignment (SessionID, EquipmentID, ProfessionalID, ReturnCondition, AssignmentDate) VALUES (?, ?, ?, ?, GETDATE())"
        if execute_query(query, (s_id, e_id, p_id, r_cond), fetch=False):
            messagebox.showinfo("Success", "Equipment Assigned Successfully!")
            self.return_entry.delete(0, tk.END)
            for c in [self.session_combo, self.equip_combo, self.pro_combo]: c.set('')