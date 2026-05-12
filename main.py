import tkinter as tk
from tkinter import ttk, messagebox

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Media Production Hub - Dashboard")
        self.root.geometry("850x750")
        self.root.configure(bg="#f0f2f5")

        # --- Header ---
        header = tk.Frame(root, bg="#1a237e", pady=30)
        header.pack(fill=tk.X)
        tk.Label(header, text="🎬 PRODUCTION HUB", font=("Segoe UI", 28, "bold"), bg="#1a237e", fg="white").pack()

        # --- Center Container ---
        center_frame = tk.Frame(root, bg="#f0f2f5")
        center_frame.pack(expand=True)

        # --- Buttons Grid ---
        btn_frame = tk.Frame(center_frame, bg="#f0f2f5")
        btn_frame.pack()

        buttons = [
            ("👥 Professionals", self.manage_professionals),
            ("🛠️ Equipment", self.manage_equipment),
            ("🏢 Studios", self.manage_studios),
            ("📅 Sessions", self.manage_sessions),
            ("📂 Projects", self.manage_projects),
            ("🏷️ Skills", self.manage_skills),
            ("🏢 Wings", self.manage_wings),
            ("🔗 Assignments", self.manage_assignments),
            ("🤝 Session Pros", self.manage_session_professionals)
        ]

        for i, (text, cmd) in enumerate(buttons):
            btn = tk.Button(btn_frame, text=text, command=cmd, 
                            font=("Segoe UI", 11, "bold"),
                            bg="white", fg="#1a237e", 
                            width=18, height=2,
                            relief=tk.FLAT, cursor="hand2", 
                            bd=0, highlightbackground="#dcdde1", highlightthickness=1)
            btn.grid(row=i//3, column=i%3, padx=15, pady=15)
            
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#e8eaf6"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="white"))

        # --- Analytics Button ---
        tk.Frame(center_frame, height=30, bg="#f0f2f5").pack()
        
        query_btn = tk.Button(center_frame, 
                              text="📊 VIEW SYSTEM ANALYTICS & QUERIES", 
                              command=self.show_queries, 
                              font=("Segoe UI", 13, "bold"), 
                              bg="#2e7d32", fg="white",
                              width=45, height=2, 
                              relief=tk.FLAT, cursor="hand2")
        query_btn.pack(pady=10)

    def show_queries(self):
        try:
            from inquiry_queries import InquiryWindow
            InquiryWindow(self.root)
        except ImportError:
            messagebox.showwarning("File Missing", "  (inquiry_queries.py) !")

    def manage_equipment(self):
        from crud_equipment import EquipmentWindow
        EquipmentWindow(self.root)

    def manage_professionals(self):
        from crud_professionals import ProfessionalsWindow
        ProfessionalsWindow(self.root)

    def manage_skills(self):
        from crud_skills import SkillsWindow
        SkillsWindow(self.root)

    def manage_wings(self):
        from crud_wings import WingsWindow
        WingsWindow(self.root)

    def manage_studios(self):
        from crud_studios import StudiosWindow
        StudiosWindow(self.root)

    def manage_session_professionals(self):
        from crud_session_professional import SessionProfessionalWindow
        SessionProfessionalWindow(self.root)

    def manage_projects(self):
        from crud_projects import ProjectsWindow
        ProjectsWindow(self.root)

    def manage_sessions(self):
        from crud_sessions import SessionsWindow
        SessionsWindow(self.root)

    def manage_assignments(self):
        from equipment_assignment import AssignmentWindow
        AssignmentWindow(self.root)

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()