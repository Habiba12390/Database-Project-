import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query


class ProfessionalsWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Professionals Management")
        self.window.geometry("900x600")
        self.window.configure(bg="#ecf0f1")
        
 
        title = tk.Label(
            self.window,
            text="Professionals Management",
            font=("Arial", 18, "bold"),
            bg="#34495e",
            fg="white",
            pady=15
        )
        title.pack(fill=tk.X)
        
        input_frame = tk.Frame(self.window, bg="#ecf0f1", pady=20)
        input_frame.pack(fill=tk.X, padx=20)
        

        tk.Label(
            input_frame,
            text="Skill:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        
        self.skill_var = tk.StringVar()
        self.skill_combo = ttk.Combobox(
            input_frame,
            textvariable=self.skill_var,
            state="readonly",
            width=20,
            font=("Arial", 10)
        )
        self.skill_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Full Name
        tk.Label(
            input_frame,
            text="Full Name:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=0, column=2, sticky=tk.W, pady=5, padx=5)
        
        self.name_entry = tk.Entry(input_frame, width=25, font=("Arial", 10))
        self.name_entry.grid(row=0, column=3, pady=5, padx=5)
        
        # Email
        tk.Label(
            input_frame,
            text="Email:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        
        self.email_entry = tk.Entry(input_frame, width=25, font=("Arial", 10))
        self.email_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Phone
        tk.Label(
            input_frame,
            text="Phone:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=1, column=2, sticky=tk.W, pady=5, padx=5)
        
        self.phone_entry = tk.Entry(input_frame, width=25, font=("Arial", 10))
        self.phone_entry.grid(row=1, column=3, pady=5, padx=5)
        
        # الأزرار
        button_frame = tk.Frame(self.window, bg="#ecf0f1", pady=10)
        button_frame.pack()
        
        tk.Button(
            button_frame,
            text="➕ Add",
            command=self.add_professional,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="✏️ Update",
            command=self.update_professional,
            bg="#f39c12",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            command=self.delete_professional,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
        
    
        table_frame = tk.Frame(self.window, bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Skill", "Name", "Email", "Phone"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=12
        )
        scrollbar.config(command=self.tree.yview)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Skill", text="Skill")
        self.tree.heading("Name", text="Full Name")
        self.tree.heading("Email", text="Email")
        self.tree.heading("Phone", text="Phone")
        
        self.tree.column("ID", width=50, anchor=tk.CENTER)
        self.tree.column("Skill", width=150, anchor=tk.W)
        self.tree.column("Name", width=200, anchor=tk.W)
        self.tree.column("Email", width=200, anchor=tk.W)
        self.tree.column("Phone", width=120, anchor=tk.CENTER)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.tree.bind("<ButtonRelease-1>", self.on_select)
        
        self.selected_id = None
        self.skill_ids = {}
        
        self.load_skills()
        self.load_professionals()
    
    
    def load_skills(self):
        query = "SELECT SkillID, SkillName FROM Skill ORDER BY SkillName"
        rows = execute_query(query, fetch=True)
        
        if rows:
            skill_names = []
            for row in rows:
                skill_id, skill_name = row
                self.skill_ids[skill_name] = skill_id
                skill_names.append(skill_name)
            
            self.skill_combo['values'] = skill_names
    
    
    def load_professionals(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        query = """
        SELECT p.ProfessionalID, s.SkillName, p.FullName, p.Email, p.Phone
        FROM Professional p
        JOIN Skill s ON p.SkillID = s.SkillID
        ORDER BY p.ProfessionalID
        """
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
            self.skill_var.set(values[1])
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[2])
            self.email_entry.delete(0, tk.END)
            self.email_entry.insert(0, values[3])
            self.phone_entry.delete(0, tk.END)
            self.phone_entry.insert(0, values[4])
    
    
    def add_professional(self):
        skill_name = self.skill_var.get()
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        if not skill_name or not name:
            messagebox.showwarning("Warning", "Please fill Skill and Name!")
            return
        
        skill_id = self.skill_ids.get(skill_name)
        
        query = "INSERT INTO Professional (SkillID, FullName, Email, Phone) VALUES (?, ?, ?, ?)"
        result = execute_query(query, params=(skill_id, name, email, phone), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Professional added successfully!")
            self.clear_fields()
            self.load_professionals()
        else:
            messagebox.showerror("Error", "Failed to add professional!")
    
    
    def update_professional(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a professional to update!")
            return
        
        skill_name = self.skill_var.get()
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        if not skill_name or not name:
            messagebox.showwarning("Warning", "Please fill Skill and Name!")
            return
        
        skill_id = self.skill_ids.get(skill_name)
        
        query = "UPDATE Professional SET SkillID=?, FullName=?, Email=?, Phone=? WHERE ProfessionalID=?"
        result = execute_query(query, params=(skill_id, name, email, phone, self.selected_id), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Professional updated successfully!")
            self.clear_fields()
            self.load_professionals()
        else:
            messagebox.showerror("Error", "Failed to update professional!")
    
    
    def delete_professional(self):
        """حذف Professional"""
        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a professional to delete!")
            return
        
        confirm = messagebox.askyesno("Confirm", "Delete this professional?")
        if not confirm:
            return
        
        query = "DELETE FROM Professional WHERE ProfessionalID=?"
        result = execute_query(query, params=(self.selected_id,), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Professional deleted successfully!")
            self.clear_fields()
            self.load_professionals()
        else:
            messagebox.showerror("Error", "Failed to delete! (may be used in sessions)")
    
    
    def clear_fields(self):
        self.skill_var.set("")
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.selected_id = None