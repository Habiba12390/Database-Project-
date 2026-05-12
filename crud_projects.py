import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class ProjectsWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Projects Management")
        self.window.geometry("900x700")
        self.window.configure(bg="#f8f9fa")

        self.selected_id = None

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=35, background="white")
        style.configure("Treeview.Heading", background="#1e272e", foreground="white", font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[('selected', '#3498db')])

        # --- 🔝 Header ---
        header = tk.Frame(self.window, bg="#1e272e", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="📂 PROJECTS MANAGEMENT", font=("Segoe UI", 20, "bold"), bg="#1e272e", fg="white").pack()

        # --- 📝 Input Frame ---
        frame = tk.Frame(self.window, bg="#f8f9fa", pady=20)
        frame.pack(fill=tk.X, padx=40)

        # Row 0: Title & Budget
        tk.Label(frame, text="Project Title:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        self.title_entry = ttk.Entry(frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=10)

        tk.Label(frame, text="Budget:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=0, column=2, sticky="w", padx=(20,0))
        self.budget_entry = ttk.Entry(frame, width=30)
        self.budget_entry.grid(row=0, column=3, padx=10)

        tk.Label(frame, text="Deadline:", bg="#f8f9fa", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=15)
        self.deadline_entry = ttk.Entry(frame, width=30)
        self.deadline_entry.grid(row=1, column=1, padx=10)

        # --- 🔘 Action Buttons (Modern Style) ---
        btn_frame = tk.Frame(self.window, bg="#f8f9fa")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="➕ Add Project", command=self.add, 
                  bg="#2ecc71", fg="white", font=("Segoe UI", 10, "bold"), 
                  width=15, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=10)

        tk.Button(btn_frame, text="🔄 Update", command=self.update, 
                  bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"), 
                  width=15, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=10)

        tk.Button(btn_frame, text="🗑️ Delete", command=self.delete, 
                  bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"), 
                  width=15, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=10)

        # --- 📊 Table (Treeview) ---
        self.tree = ttk.Treeview(self.window, columns=("ID", "Title", "Budget", "Deadline"), show="headings")
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Project Title")
        self.tree.heading("Budget", text="Budget ($)")
        self.tree.heading("Deadline", text="Deadline Date")
        
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Title", width=300)
        self.tree.column("Budget", width=150, anchor="center")
        self.tree.column("Deadline", width=150, anchor="center")

        self.tree.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        self.tree.bind("<ButtonRelease-1>", self.select)

        self.load_data()

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        query = "SELECT ProjectID, Title, Budget, Deadline FROM Project"
        rows = execute_query(query)
        if rows:
            for r in rows:
                r_list = list(r)
                r_list[3] = str(r_list[3]).split(' ')[0]
                self.tree.insert("", tk.END, values=r_list)

    def select(self, e):
        item = self.tree.selection()
        if item:
            data = self.tree.item(item[0])["values"]
            self.selected_id = data[0]
            self.title_entry.delete(0, tk.END); self.title_entry.insert(0, data[1])
            self.budget_entry.delete(0, tk.END); self.budget_entry.insert(0, data[2])
            self.deadline_entry.delete(0, tk.END); self.deadline_entry.insert(0, data[3])

    def add(self):
        title = self.title_entry.get()
        budget = self.budget_entry.get()
        deadline = self.deadline_entry.get()

        if not title or not budget or not deadline:
            messagebox.showwarning("Warning", "Please fill all fields!")
            return

        query = "INSERT INTO Project (Title, Budget, Deadline) VALUES (?, ?, ?)"
        if execute_query(query, (title, budget, deadline), fetch=False):
            self.load_data()
            messagebox.showinfo("Success", "Project added!")
            self.clear_fields()

    def update(self):
        if not self.selected_id: return
        query = "UPDATE Project SET Title=?, Budget=?, Deadline=? WHERE ProjectID=?"
        params = (self.title_entry.get(), self.budget_entry.get(), self.deadline_entry.get(), self.selected_id)
        if execute_query(query, params, fetch=False):
            self.load_data()
            messagebox.showinfo("Success", "Project updated")

    def delete(self):
        if not self.selected_id: return
        if messagebox.askyesno("Confirm", "Delete this project?"):
            if execute_query("DELETE FROM Project WHERE ProjectID=?", (self.selected_id,), fetch=False):
                self.load_data()
                self.selected_id = None
                self.clear_fields()
            else:
                messagebox.showerror("Error", "Cannot delete: Project is linked to sessions.")

    def clear_fields(self):
        self.title_entry.delete(0, tk.END)
        self.budget_entry.delete(0, tk.END)
        self.deadline_entry.delete(0, tk.END)
        self.selected_id = None