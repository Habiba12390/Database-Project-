import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query


class SkillsWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Skills Management")
        self.window.geometry("700x500")
        self.window.configure(bg="#ecf0f1")
        
      
        title = tk.Label(
            self.window,
            text="Skills Management",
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
            text="Skill Name:",
            font=("Arial", 11, "bold"),
            bg="#ecf0f1"
        ).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.skill_name_entry = tk.Entry(input_frame, width=30, font=("Arial", 11))
        self.skill_name_entry.grid(row=0, column=1, pady=5, padx=10)
        
      
        button_frame = tk.Frame(input_frame, bg="#ecf0f1")
        button_frame.grid(row=0, column=2, padx=10)
        
        tk.Button(
            button_frame,
            text="➕ Add",
            command=self.add_skill,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            width=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=3)
        
        tk.Button(
            button_frame,
            text="✏️ Update",
            command=self.update_skill,
            bg="#f39c12",
            fg="white",
            font=("Arial", 10, "bold"),
            width=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=3)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            command=self.delete_skill,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            width=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=3)
        
        
     
        table_frame = tk.Frame(self.window, bg="#ecf0f1")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        

        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
       
        self.tree = ttk.Treeview(
            table_frame,
            columns=("ID", "Skill Name"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=15
        )
        scrollbar.config(command=self.tree.yview)
        
       
        self.tree.heading("ID", text="Skill ID")
        self.tree.heading("Skill Name", text="Skill Name")
        
        self.tree.column("ID", width=100, anchor=tk.CENTER)
        self.tree.column("Skill Name", width=400, anchor=tk.W)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
      
        self.tree.bind("<ButtonRelease-1>", self.on_select)
        
        self.load_skills()
        
        self.selected_id = None
    
    
    def load_skills(self):
     
        for item in self.tree.get_children():
            self.tree.delete(item)
        
    
        query = "SELECT SkillID, SkillName FROM Skill ORDER BY SkillID"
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
            self.skill_name_entry.delete(0, tk.END)
            self.skill_name_entry.insert(0, values[1])
    
    
    def add_skill(self):
        skill_name = self.skill_name_entry.get().strip()
        
        if not skill_name:
            messagebox.showwarning("Warning", "Please enter skill name!")
            return
        
        query = "INSERT INTO Skill (SkillName) VALUES (?)"
        result = execute_query(query, params=(skill_name,), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Skill added successfully!")
            self.skill_name_entry.delete(0, tk.END)
            self.load_skills()
        else:
            messagebox.showerror("Error", "Failed to add skill!")
    
    
    def update_skill(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a skill to update!")
            return
        
        skill_name = self.skill_name_entry.get().strip()
        
        if not skill_name:
            messagebox.showwarning("Warning", "Please enter skill name!")
            return
        
        query = "UPDATE Skill SET SkillName = ? WHERE SkillID = ?"
        result = execute_query(query, params=(skill_name, self.selected_id), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Skill updated successfully!")
            self.skill_name_entry.delete(0, tk.END)
            self.selected_id = None
            self.load_skills()
        else:
            messagebox.showerror("Error", "Failed to update skill!")
    
    
    def delete_skill(self):
        if not self.selected_id:
            messagebox.showwarning("Warning", "Please select a skill to delete!")
            return
        
       
        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this skill?"
        )
        
        if not confirm:
            return
        
        query = "DELETE FROM Skill WHERE SkillID = ?"
        result = execute_query(query, params=(self.selected_id,), fetch=False)
        
        if result:
            messagebox.showinfo("Success", "Skill deleted successfully!")
            self.skill_name_entry.delete(0, tk.END)
            self.selected_id = None
            self.load_skills()
        else:
            messagebox.showerror("Error", "Failed to delete skill! (may be used by professionals)")