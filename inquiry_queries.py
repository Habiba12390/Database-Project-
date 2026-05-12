import tkinter as tk
from tkinter import ttk, messagebox
from database import execute_query

class InquiryWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("System Analytics & Insights")
        self.window.geometry("900x700")
        self.window.configure(bg="#f1f2f6")

        # Header
        header = tk.Frame(self.window, bg="#27ae60", pady=20)
        header.pack(fill=tk.X)
        tk.Label(header, text="📊 SYSTEM DATA INSIGHTS", font=("Segoe UI", 18, "bold"), bg="#27ae60", fg="white").pack()

        # Selection Frame
        top_frame = tk.LabelFrame(self.window, text=" Quick Reports ", font=("Segoe UI", 10, "bold"), bg="#f1f2f6", padx=20, pady=15)
        top_frame.pack(fill=tk.X, padx=30, pady=20)

        # 1. Professionals in Session
        tk.Label(top_frame, text="Search Pros by Session ID:", bg="#f1f2f6").grid(row=0, column=0, sticky="w")
        self.session_id_entry = ttk.Entry(top_frame, width=15)
        self.session_id_entry.grid(row=0, column=1, padx=10)
        tk.Button(top_frame, text="🔍 Find", command=self.run_pros_in_session, bg="#2980b9", fg="white", relief=tk.FLAT).grid(row=0, column=2)

        # 2. Studio Sessions
        tk.Label(top_frame, text="Sessions by Studio ID:", bg="#f1f2f6").grid(row=1, column=0, sticky="w", pady=15)
        self.studio_id_entry = ttk.Entry(top_frame, width=15)
        self.studio_id_entry.grid(row=1, column=1, padx=10)
        tk.Button(top_frame, text="🔍 Find", command=self.run_sessions_in_studio, bg="#2980b9", fg="white", relief=tk.FLAT).grid(row=1, column=2)

        # 3. Analytics Buttons
        btn_box = tk.Frame(self.window, bg="#f1f2f6")
        btn_box.pack(pady=10)

        tk.Button(btn_box, text="🏆 Most Active Professional", command=self.run_most_active, 
                  bg="#8e44ad", fg="white", font=("Segoe UI", 10, "bold"), padx=15, relief=tk.FLAT).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_box, text="🚫 Empty Studios", command=self.run_empty_studios, 
                  bg="#d35400", fg="white", font=("Segoe UI", 10, "bold"), padx=15, relief=tk.FLAT).pack(side=tk.LEFT, padx=10)

        # Results Area
        self.tree = ttk.Treeview(self.window, show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

    # --- Logic Implementations (Based on your code) ---

    def clear_tree(self, columns):
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
        for item in self.tree.get_children():
            self.tree.delete(item)

    def run_pros_in_session(self):
        sid = self.session_id_entry.get()
        if not sid: return
        self.clear_tree(("Professional Name",))
        query = """
            SELECT p.FullName
            FROM Session_Professional sp
            JOIN Professional p ON sp.ProfessionalID=p.ProfessionalID
            WHERE sp.SessionID=?
        """
        results = execute_query(query, (sid,))
        if results:
            for r in results: self.tree.insert("", tk.END, values=(r[0],))
        else:
            messagebox.showinfo("No Data", "No professionals found for this session.")

    def run_sessions_in_studio(self):
        stid = self.studio_id_entry.get()
        if not stid: return
        self.clear_tree(("Session Date",))
        query = "SELECT SessionDate FROM Session WHERE StudioID=?"
        results = execute_query(query, (stid,))
        if results:
            for r in results: 
                date_val = str(r[0]).split(' ')[0] # Clean date format
                self.tree.insert("", tk.END, values=(date_val,))
        else:
            messagebox.showinfo("No Data", "No sessions found for this studio.")

    def run_most_active(self):
        self.clear_tree(("Professional Name", "Session Count"))
        query = """
            SELECT TOP 1 p.FullName, COUNT(*) as cnt
            FROM Session_Professional sp
            JOIN Professional p ON sp.ProfessionalID=p.ProfessionalID
            GROUP BY p.FullName
            ORDER BY cnt DESC
        """
        results = execute_query(query)
        if results:
            for r in results: self.tree.insert("", tk.END, values=r)

    def run_empty_studios(self):
        self.clear_tree(("Unused Studio Names",))
        query = """
            SELECT StudioName FROM Studio
            WHERE StudioID NOT IN (SELECT DISTINCT StudioID FROM Session)
        """
        results = execute_query(query)
        if results:
            for r in results: self.tree.insert("", tk.END, values=(r[0],))
        else:
            messagebox.showinfo("Info", "All studios have sessions recorded.")