import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class SessionsWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Sessions Management System")
        self.window.geometry("1000x750")
        self.window.configure(bg="#f8f9fa")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=35, background="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background="#1e272e", foreground="white")
        style.map("Treeview", background=[('selected', '#3498db')])

        # Header
        header = tk.Frame(self.window, bg="#1e272e", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="📅 PRODUCTION SESSIONS", font=("Segoe UI", 20, "bold"), bg="#1e272e", fg="white").pack()

        # Input Frame (Form)
        form_frame = tk.LabelFrame(self.window, text=" Session Details ", font=("Segoe UI", 10, "bold"), 
                                   bg="#f8f9fa", pady=15, padx=20)
        form_frame.pack(fill=tk.X, padx=40, pady=10)

        # Row 1: Project & Studio
        tk.Label(form_frame, text="Project:", bg="#f8f9fa").grid(row=0, column=0, sticky="w")
        self.project_combo = ttk.Combobox(form_frame, state="readonly", width=25)
        self.project_combo.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Studio:", bg="#f8f9fa").grid(row=0, column=2, sticky="w", padx=(20,0))
        self.studio_combo = ttk.Combobox(form_frame, state="readonly", width=25)
        self.studio_combo.grid(row=0, column=3, padx=10, pady=5)

        # Row 2: Date, Start, End
        tk.Label(form_frame, text="Date:", bg="#f8f9fa").grid(row=1, column=0, sticky="w", pady=10)
        self.date_entry = ttk.Entry(form_frame, width=28)
        self.date_entry.grid(row=1, column=1, padx=10)

        tk.Label(form_frame, text="Time (Start/End):", bg="#f8f9fa").grid(row=1, column=2, sticky="w", padx=(20,0))
        time_frame = tk.Frame(form_frame, bg="#f8f9fa")
        time_frame.grid(row=1, column=3, sticky="w")
        
        self.start_entry = ttk.Entry(time_frame, width=12)
        self.start_entry.pack(side=tk.LEFT, padx=(10, 5))
        tk.Label(time_frame, text="to", bg="#f8f9fa").pack(side=tk.LEFT)
        self.end_entry = ttk.Entry(time_frame, width=12)
        self.end_entry.pack(side=tk.LEFT, padx=5)

        # Buttons Row
        btn_frame = tk.Frame(self.window, bg="#f8f9fa")
        btn_frame.pack(pady=10)

        btns = [
            ("➕ Add Session", self.add_session, "#2ecc71"),
            ("🔄 Update", self.update_session, "#3498db"),
            ("🗑️ Delete", self.delete_session, "#e74c3c")
        ]

        for text, cmd, color in btns:
            tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white", 
                      font=("Segoe UI", 10, "bold"), width=15, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=10)

        # Table
        self.tree = ttk.Treeview(self.window, columns=("ID", "Project", "Studio", "Date", "Start", "End"), show="headings")
        headings = ["ID", "Project Title", "Studio Name", "Date", "Start Time", "End Time"]
        for col, head in zip(self.tree["columns"], headings):
            self.tree.heading(col, text=head)
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)

        self.tree.bind("<ButtonRelease-1>", self.select_row)
        self.selected_id = None
        self.projects_map = {}
        self.studios_map = {}
        self.load_dropdowns()
        self.load_sessions()

    def load_dropdowns(self):
        projects = execute_query("SELECT ProjectID, Title FROM Project")
        if projects:
            p_values = []
            for p in projects:
                name = str(p[1]).strip("'\" ")
                p_values.append(name); self.projects_map[name] = p[0]
            self.project_combo["values"] = p_values

        studios = execute_query("SELECT StudioID, StudioName FROM Studio")
        if studios:
            s_values = []
            for s in studios:
                name = str(s[1]).strip("'\" ")
                s_values.append(name); self.studios_map[name] = s[0]
            self.studio_combo["values"] = s_values

    def load_sessions(self):
        self.tree.delete(*self.tree.get_children())
        query = """
        SELECT se.SessionID, p.Title, st.StudioName, se.SessionDate, se.StartTime, se.EndTime
        FROM Session se
        JOIN Project p ON se.ProjectID = p.ProjectID
        JOIN Studio st ON se.StudioID = st.StudioID
        """
        rows = execute_query(query)
        if rows:
            for r in rows:
                clean_row = [str(item).strip("'() ") for item in r]
                self.tree.insert("", tk.END, values=clean_row)

    def select_row(self, event):
        item = self.tree.selection()
        if not item: return
        data = self.tree.item(item[0], "values")
        self.selected_id = int(str(data[0]).strip("'(), "))
        self.project_combo.set(str(data[1]).strip("'\" "))
        self.studio_combo.set(str(data[2]).strip("'\" "))
        self.date_entry.delete(0, tk.END); self.date_entry.insert(0, data[3])
        self.start_entry.delete(0, tk.END); self.start_entry.insert(0, data[4])
        self.end_entry.delete(0, tk.END); self.end_entry.insert(0, data[5])

    def add_session(self):
        p_id = self.projects_map.get(self.project_combo.get())
        s_id = self.studios_map.get(self.studio_combo.get())
        if not p_id or not s_id: return messagebox.showwarning("Warning", "Select Project and Studio")
        
        query = "INSERT INTO Session (ProjectID, StudioID, SessionDate, StartTime, EndTime) VALUES (?, ?, ?, ?, ?)"
        values = (p_id, s_id, self.date_entry.get(), self.start_entry.get(), self.end_entry.get())
        if execute_query(query, values, fetch=False):
            self.load_sessions(); messagebox.showinfo("Success", "Session added")

    def update_session(self):
        if not self.selected_id: return
        p_id = self.projects_map.get(self.project_combo.get())
        s_id = self.studios_map.get(self.studio_combo.get())
        query = "UPDATE Session SET ProjectID=?, StudioID=?, SessionDate=?, StartTime=?, EndTime=? WHERE SessionID=?"
        values = (p_id, s_id, self.date_entry.get(), self.start_entry.get(), self.end_entry.get(), self.selected_id)
        if execute_query(query, values, fetch=False):
            self.load_sessions(); messagebox.showinfo("Success", "Session updated")

    def delete_session(self):
        if not self.selected_id: return
        if messagebox.askyesno("Confirm", "Delete this session?"):
            if execute_query("DELETE FROM Session WHERE SessionID=?", (self.selected_id,), fetch=False):
                self.load_sessions(); self.selected_id = None