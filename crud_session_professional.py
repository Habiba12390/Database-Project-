import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class SessionProfessionalWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Session Assignments Management")
        self.window.geometry("1000x700")
        self.window.configure(bg="#f8f9fa")

        self.sessions_map = {}
        self.pro_map = {}

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=35, background="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background="#1e272e", foreground="white")
        style.map("Treeview", background=[('selected', '#3498db')])

        header = tk.Frame(self.window, bg="#1e272e", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="🤝 SESSION PROFESSIONAL ASSIGNMENT", 
                 font=("Segoe UI", 20, "bold"), bg="#1e272e", fg="white").pack()

        form_frame = tk.LabelFrame(self.window, text=" Assign New Role ", font=("Segoe UI", 10, "bold"),
                                   bg="#f8f9fa", fg="#1e272e", padx=20, pady=20)
        form_frame.pack(fill=tk.X, padx=40, pady=20)

        # Row 0: Select Session & Select Professional
        tk.Label(form_frame, text="Select Session:", bg="#f8f9fa").grid(row=0, column=0, sticky="w", pady=5)
        self.session_combo = ttk.Combobox(form_frame, state="readonly", width=30)
        self.session_combo.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Select Professional:", bg="#f8f9fa").grid(row=0, column=2, sticky="w", pady=5, padx=(20,0))
        self.pro_combo = ttk.Combobox(form_frame, state="readonly", width=30)
        self.pro_combo.grid(row=0, column=3, padx=10, pady=5)

        tk.Label(form_frame, text="Assign Role:", bg="#f8f9fa").grid(row=1, column=0, sticky="w", pady=15)
        self.role_entry = ttk.Entry(form_frame, width=33)
        self.role_entry.grid(row=1, column=1, padx=10, pady=5)
        tk.Label(form_frame, text="(e.g. Director, Editor, Sound Engineer)", 
                 font=("Segoe UI", 8, "italic"), bg="#f8f9fa", fg="#7f8c8d").grid(row=1, column=2, columnspan=2, sticky="w")

        btn_frame = tk.Frame(self.window, bg="#f8f9fa")
        btn_frame.pack(pady=5)
        
        tk.Button(btn_frame, text="➕ Assign Professional", command=self.assign,
                  bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"), 
                  width=25, relief=tk.FLAT, cursor="hand2").pack()

        # --- 📊 Table (Treeview) ---
        table_container = tk.Frame(self.window, bg="white")
        table_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)

        self.tree = ttk.Treeview(table_container, 
                                 columns=("Session", "Professional", "Role"), 
                                 show="headings")
        
        self.tree.heading("Session", text="📅 Session Date")
        self.tree.heading("Professional", text="👤 Professional Name")
        self.tree.heading("Role", text="🛠️ Assigned Role")

        self.tree.column("Session", width=200, anchor="center")
        self.tree.column("Professional", width=300, anchor="w")
        self.tree.column("Role", width=200, anchor="center")

        self.tree.pack(fill=tk.BOTH, expand=True)

        self.load_data()
        self.load_table()

    def load_data(self):
        sessions = execute_query("SELECT SessionID, SessionDate FROM Session")
        pros = execute_query("SELECT ProfessionalID, FullName FROM Professional")

        if sessions:
            session_list = []
            for s in sessions:
                s_date = str(s[1]).split(" ")[0]
                key = f"ID: {s[0]} | Date: {s_date}"
                session_list.append(key)
                self.sessions_map[key] = s[0]
            self.session_combo["values"] = session_list

        if pros:
            pro_list = [str(p[1]).strip() for p in pros]
            self.pro_combo["values"] = pro_list
            for p in pros:
                self.pro_map[str(p[1]).strip()] = p[0]

    def assign(self):
        session_key = self.session_combo.get()
        pro_name = self.pro_combo.get()
        role_val = self.role_entry.get().strip()

        if not session_key or not pro_name or not role_val:
            messagebox.showwarning("Warning", "Please fill all fields including Role!")
            return

        session_id = self.sessions_map[session_key]
        pro_id = self.pro_map[pro_name]

        query = "INSERT INTO Session_Professional (SessionID, ProfessionalID, Role) VALUES (?, ?, ?)"
        result = execute_query(query, (session_id, pro_id, role_val), fetch=False)

        if result:
            messagebox.showinfo("Success", "Professional assigned successfully!")
            self.role_entry.delete(0, tk.END)
            self.load_table() 
        else:
            messagebox.showerror("Error", "Failed to assign!")

    def load_table(self):
        self.tree.delete(*self.tree.get_children())
        query = """
        SELECT s.SessionDate, p.FullName, sp.Role
        FROM Session_Professional sp
        JOIN Session s ON sp.SessionID = s.SessionID
        JOIN Professional p ON sp.ProfessionalID = p.ProfessionalID
        """
        rows = execute_query(query)
        if rows:
            for r in rows:
                clean_date = str(r[0]).split(" ")[0]
                clean_name = str(r[1]).strip()
                clean_role = str(r[2]).strip()
                self.tree.insert("", tk.END, values=(clean_date, clean_name, clean_role))