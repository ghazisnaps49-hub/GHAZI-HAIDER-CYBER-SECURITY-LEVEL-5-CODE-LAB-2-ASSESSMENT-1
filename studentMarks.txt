import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, font as tkfont

FILENAME = os.path.join("resources", "studentMarks.txt")
if not os.path.exists(FILENAME):
    FILENAME = "studentMarks.txt"

# ---------- theme ----------
BG = "#0b1220"
SIDEBAR = "#101a2f"
CARD = "#16223a"
CARD_ALT = "#1a2845"
BORDER = "#26334f"
ACCENT = "#6366f1"
ACCENT_HI = "#818cf8"
TEXT = "#e8ecf8"
MUTED = "#8b97b5"
GRADE_COLORS = {
    "A": "#34d399",
    "B": "#38bdf8",
    "C": "#fbbf24",
    "D": "#fb923c",
    "F": "#f87171",
}


def pick_font(root):
    available = set(tkfont.families(root))
    for name in ("Segoe UI", "SF Pro Text", "Helvetica Neue", "Inter",
                 "Roboto", "DejaVu Sans", "Helvetica"):
        if name in available:
            return name
    return "TkDefaultFont"


class Student:
    def __init__(self, code, name, c1, c2, c3, exam):
        self.code = code
        self.name = name
        self.marks = [c1, c2, c3]
        self.exam = exam

    @property
    def coursework(self):
        return sum(self.marks)

    @property
    def percentage(self):
        return (self.coursework + self.exam) / 160 * 100

    @property
    def total(self):
        return self.coursework + self.exam

    @property
    def grade(self):
        p = self.percentage
        if p >= 70:
            return "A"
        elif p >= 60:
            return "B"
        elif p >= 50:
            return "C"
        elif p >= 40:
            return "D"
        return "F"

    def details(self):
        return (
            f"Name:              {self.name}\n"
            f"Student Number:    {self.code}\n"
            f"Coursework Total:  {self.coursework}/60\n"
            f"Exam Mark:         {self.exam}/100\n"
            f"Overall Percent:   {self.percentage:.1f}%\n"
            f"Grade:             {self.grade}\n"
        )

    def to_line(self):
        m = self.marks
        return f"{self.code},{self.name},{m[0]},{m[1]},{m[2]},{self.exam}"


def load_students():
    students = []
    try:
        with open(FILENAME, "r") as f:
            f.readline()  # first line = number of students
            for line in f:
                parts = [p.strip() for p in line.strip().split(",")]
                if len(parts) != 6:
                    continue
                try:
                    students.append(Student(
                        int(parts[0]), parts[1],
                        int(parts[2]), int(parts[3]), int(parts[4]),
                        int(parts[5])))
                except ValueError:
                    continue
    except FileNotFoundError:
        messagebox.showerror("Error", f"Could not find {FILENAME}")
    return students


def save_students(students):
    with open(FILENAME, "w") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            f.write(s.to_line() + "\n")


class StudentManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Manager")
        self.root.geometry("1180x700")
        self.root.minsize(1000, 620)
        self.root.configure(bg=BG)
        self.font = pick_font(root)
        self.students = load_students()
        self.displayed = []
        self.sort_reverse = {}

        self.setup_style()
        self.build_sidebar()
        self.build_main()
        self.view_all()

    # ---------- styling ----------
    def setup_style(self):
        st = ttk.Style(self.root)
        st.theme_use("clam")
        f = self.font

        st.configure("Treeview", background=CARD, fieldbackground=CARD,
                     foreground=TEXT, rowheight=38, borderwidth=0,
                     font=(f, 10))
        st.map("Treeview", background=[("selected", ACCENT)],
               foreground=[("selected", "#ffffff")])
        st.configure("Treeview.Heading", background=SIDEBAR, foreground=MUTED,
                     font=(f, 9, "bold"), relief="flat", padding=(10, 10),
                     borderwidth=0)
        st.map("Treeview.Heading", background=[("active", CARD_ALT)])
        st.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

        st.configure("Vertical.TScrollbar", background=BORDER, troughcolor=CARD,
                     bordercolor=CARD, arrowcolor=MUTED, relief="flat")
        st.map("Vertical.TScrollbar", background=[("active", ACCENT)])

        st.configure("Grade.Horizontal.TProgressbar", troughcolor=BORDER,
                     background=ACCENT, bordercolor=BORDER,
                     lightcolor=ACCENT, darkcolor=ACCENT, thickness=10)

        st.configure("Accent.TButton", background=ACCENT, foreground="white",
                     font=(f, 10, "bold"), padding=(16, 8), borderwidth=0,
                     focusthickness=0)
        st.map("Accent.TButton", background=[("active", ACCENT_HI)])
        st.configure("Field.TButton", background=CARD_ALT, foreground=TEXT,
                     font=(f, 10), padding=(14, 9), borderwidth=0,
                     focusthickness=0)
        st.map("Field.TButton", background=[("active", ACCENT)])

        st.configure("Dark.TRadiobutton", background=BG, foreground=TEXT,
                     font=(f, 10), indicatorcolor=CARD_ALT, focuscolor=BG)
        st.map("Dark.TRadiobutton", background=[("active", BG)],
               indicatorcolor=[("selected", ACCENT)])

    # ---------- layout ----------
    def build_sidebar(self):
        side = tk.Frame(self.root, bg=SIDEBAR, width=260)
        side.pack(side=tk.LEFT, fill=tk.Y)
        side.pack_propagate(False)

        brand = tk.Frame(side, bg=SIDEBAR)
        brand.pack(fill=tk.X, padx=22, pady=(28, 22))
        tk.Label(brand, text="Student Manager", bg=SIDEBAR, fg=TEXT,
                 font=(self.font, 16, "bold")).pack(anchor=tk.W)
        tk.Label(brand, text="Marks & records dashboard", bg=SIDEBAR,
                 fg=MUTED, font=(self.font, 9)).pack(anchor=tk.W, pady=(2, 0))

        self.section(side, "BROWSE")
        self.nav_button(side, "View all records", self.view_all)
        self.nav_button(side, "View individual record", self.view_one)
        self.nav_button(side, "Highest total score", self.show_highest)
        self.nav_button(side, "Lowest total score", self.show_lowest)
        self.nav_button(side, "Sort records", self.sort_records)

        self.section(side, "MANAGE")
        self.nav_button(side, "Add a record", self.add_student)
        self.nav_button(side, "Update a record", self.update_student)
        self.nav_button(side, "Delete a record", self.delete_student,
                        danger=True)

    def section(self, parent, text):
        tk.Label(parent, text=text, bg=SIDEBAR, fg=MUTED,
                 font=(self.font, 8, "bold")).pack(anchor=tk.W, padx=24,
                                                   pady=(16, 6))

    def nav_button(self, parent, text, command, danger=False):
        hover = "#3b1d2a" if danger else CARD_ALT
        btn = tk.Button(parent, text=text, command=command, anchor=tk.W,
                        bg=SIDEBAR, fg="#fca5a5" if danger else TEXT,
                        activebackground=hover, activeforeground=TEXT,
                        relief=tk.FLAT, bd=0, padx=18, pady=10,
                        font=(self.font, 10), cursor="hand2",
                        highlightthickness=0)
        btn.pack(fill=tk.X, padx=12, pady=1)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=SIDEBAR))

    def build_main(self):
        main = tk.Frame(self.root, bg=BG)
        main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=28, pady=24)

        head = tk.Frame(main, bg=BG)
        head.pack(fill=tk.X)
        self.title_lbl = tk.Label(head, text="", bg=BG, fg=TEXT,
                                  font=(self.font, 20, "bold"))
        self.title_lbl.pack(side=tk.LEFT)
        self.sub_lbl = tk.Label(head, text="", bg=BG, fg=MUTED,
                                font=(self.font, 10))
        self.sub_lbl.pack(side=tk.LEFT, padx=14, pady=(8, 0))

        # stat cards
        cards = tk.Frame(main, bg=BG)
        cards.pack(fill=tk.X, pady=(18, 16))
        self.stat_vals = {}
        for i, (key, label) in enumerate([
                ("count", "STUDENTS"), ("avg", "CLASS AVERAGE"),
                ("top", "TOP PERFORMER"), ("low", "LOWEST SCORE")]):
            card = tk.Frame(cards, bg=CARD, highlightthickness=1,
                            highlightbackground=BORDER)
            card.grid(row=0, column=i, sticky="nsew",
                      padx=(0 if i == 0 else 12, 0))
            cards.columnconfigure(i, weight=1, uniform="stat")
            tk.Label(card, text=label, bg=CARD, fg=MUTED,
                     font=(self.font, 8, "bold")).pack(anchor=tk.W, padx=16,
                                                       pady=(14, 2))
            val = tk.Label(card, text="-", bg=CARD, fg=TEXT,
                           font=(self.font, 17, "bold"))
            val.pack(anchor=tk.W, padx=16)
            sub = tk.Label(card, text="", bg=CARD, fg=MUTED,
                           font=(self.font, 9))
            sub.pack(anchor=tk.W, padx=16, pady=(0, 14))
            self.stat_vals[key] = (val, sub)

        # table
        table_card = tk.Frame(main, bg=CARD, highlightthickness=1,
                              highlightbackground=BORDER)
        table_card.pack(fill=tk.BOTH, expand=True)
        cols = ("code", "name", "cw", "exam", "pct", "grade")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings",
                                 selectmode="browse")
        spec = [("code", "STUDENT NO.", 110, "w"), ("name", "NAME", 230, "w"),
                ("cw", "COURSEWORK /60", 130, "center"),
                ("exam", "EXAM /100", 100, "center"),
                ("pct", "OVERALL %", 100, "center"),
                ("grade", "GRADE", 80, "center")]
        for c, text, width, anchor in spec:
            self.tree.heading(c, text=text, anchor=anchor if anchor != "w" else tk.W,
                              command=lambda c=c: self.sort_by_column(c))
            self.tree.column(c, width=width, anchor=anchor)
        sb = ttk.Scrollbar(table_card, orient=tk.VERTICAL,
                           command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.tag_configure("even", background=CARD)
        self.tree.tag_configure("odd", background=CARD_ALT)
        for g, colour in GRADE_COLORS.items():
            self.tree.tag_configure(g, foreground=colour)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # detail strip
        self.detail = tk.Frame(main, bg=CARD, highlightthickness=1,
                               highlightbackground=BORDER)
        self.detail.pack(fill=tk.X, pady=(16, 0))
        self.detail_name = tk.Label(self.detail, text="", bg=CARD, fg=TEXT,
                                    font=(self.font, 13, "bold"))
        self.detail_name.grid(row=0, column=0, sticky="w", padx=18,
                              pady=(14, 0))
        self.detail_meta = tk.Label(self.detail, text="", bg=CARD, fg=MUTED,
                                    font=(self.font, 9))
        self.detail_meta.grid(row=1, column=0, sticky="w", padx=18,
                              pady=(0, 14))
        self.bar = ttk.Progressbar(self.detail, style="Grade.Horizontal.TProgressbar",
                                   maximum=100, length=320)
        self.bar.grid(row=0, column=1, rowspan=2, padx=18, sticky="ew")
        self.detail.columnconfigure(1, weight=1)
        self.badge = tk.Label(self.detail, text="", bg=CARD, fg="#0b1220",
                              font=(self.font, 16, "bold"), width=3)
        self.badge.grid(row=0, column=2, rowspan=2, padx=18, pady=12)

        self.status = tk.Label(main, text="", bg=BG, fg=MUTED, anchor=tk.W,
                               font=(self.font, 9))
        self.status.pack(fill=tk.X, pady=(10, 0))
        self.clear_detail()

    # ---------- helpers ----------
    def set_status(self, text):
        self.status.config(text=text)

    def clear_detail(self):
        self.detail_name.config(text="Select a record to see details")
        self.detail_meta.config(text="")
        self.bar["value"] = 0
        self.badge.config(text="", bg=CARD)

    def on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        s = next((x for x in self.students if str(x.code) == sel[0]), None)
        if not s:
            return
        self.detail_name.config(text=s.name)
        self.detail_meta.config(
            text=f"No. {s.code}   |   Coursework {s.coursework}/60   |   "
                 f"Exam {s.exam}/100   |   Overall {s.percentage:.1f}%")
        self.bar["value"] = s.percentage
        self.badge.config(text=s.grade, bg=GRADE_COLORS[s.grade])

    def update_stats(self):
        n = len(self.students)
        self.stat_vals["count"][0].config(text=str(n))
        self.stat_vals["count"][1].config(text="records loaded")
        if not n:
            for k in ("avg", "top", "low"):
                self.stat_vals[k][0].config(text="-")
                self.stat_vals[k][1].config(text="")
            return
        avg = sum(s.percentage for s in self.students) / n
        top = max(self.students, key=lambda s: s.total)
        low = min(self.students, key=lambda s: s.total)
        self.stat_vals["avg"][0].config(text=f"{avg:.1f}%")
        self.stat_vals["avg"][1].config(text="across all students")
        self.stat_vals["top"][0].config(text=top.name)
        self.stat_vals["top"][1].config(text=f"{top.total}/160  ({top.percentage:.1f}%)")
        self.stat_vals["low"][0].config(text=low.name)
        self.stat_vals["low"][1].config(text=f"{low.total}/160  ({low.percentage:.1f}%)")

    def render(self, title, students, subtitle=None, select=None):
        self.displayed = list(students)
        self.title_lbl.config(text=title)
        self.sub_lbl.config(text=subtitle if subtitle is not None
                            else f"{len(students)} record(s)")
        self.tree.delete(*self.tree.get_children())
        for i, s in enumerate(students):
            self.tree.insert("", tk.END, iid=str(s.code), values=(
                s.code, s.name, s.coursework, s.exam,
                f"{s.percentage:.1f}%", s.grade),
                tags=("even" if i % 2 == 0 else "odd", s.grade))
        self.update_stats()
        self.clear_detail()
        target = select if select is not None else (students[0] if len(students) == 1 else None)
        if target is not None and self.tree.exists(str(target.code)):
            self.tree.selection_set(str(target.code))
            self.tree.see(str(target.code))
        if not students:
            self.set_status("No student records found.")

    def sort_by_column(self, col):
        keys = {
            "code": lambda s: s.code,
            "name": lambda s: s.name.lower(),
            "cw": lambda s: s.coursework,
            "exam": lambda s: s.exam,
            "pct": lambda s: s.percentage,
            "grade": lambda s: s.percentage,
        }
        rev = not self.sort_reverse.get(col, True)
        self.sort_reverse[col] = rev
        if col == "grade":
            rev = not rev  # grade A should come first when ascending
        self.render(self.title_lbl.cget("text"),
                    sorted(self.displayed, key=keys[col], reverse=rev),
                    subtitle=self.sub_lbl.cget("text"))

    def find_student(self, query):
        query = query.strip().lower()
        for s in self.students:
            if str(s.code) == query or s.name.lower() == query:
                return s
        return None

    def ask_student(self, action):
        query = simpledialog.askstring(
            action, "Enter student number or full name:", parent=self.root)
        if query is None:
            return None
        student = self.find_student(query)
        if student is None:
            messagebox.showwarning("Not found", "No matching student found.")
        return student

    def popup(self, title):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG)
        win.transient(self.root)
        win.resizable(False, False)
        return win

    def finish_popup(self, win):
        win.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - win.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - win.winfo_height()) // 2
        win.geometry(f"+{x}+{y}")
        win.wait_visibility()
        win.grab_set()

    # ---------- core menu items ----------
    def view_all(self):
        self.render("All records", self.students)
        self.set_status("Tip: click a column heading to sort, or a row to see details.")

    def view_one(self):
        s = self.ask_student("View Student")
        if s:
            self.render("Student record", [s], subtitle=s.name)
            self.set_status(f"Showing record for {s.name}.")

    def show_highest(self):
        if self.students:
            s = max(self.students, key=lambda s: s.total)
            self.render("Highest total score", [s], subtitle=f"{s.total}/160")
            self.set_status(f"{s.name} has the highest total score.")

    def show_lowest(self):
        if self.students:
            s = min(self.students, key=lambda s: s.total)
            self.render("Lowest total score", [s], subtitle=f"{s.total}/160")
            self.set_status(f"{s.name} has the lowest total score.")

    # ---------- extension ----------
    def sort_records(self):
        win = self.popup("Sort Records")
        key = tk.StringVar(value="name")
        order = tk.StringVar(value="asc")
        labels = {"name": "Name", "code": "Student number",
                  "percentage": "Overall percentage"}

        body = tk.Frame(win, bg=BG, padx=26, pady=22)
        body.pack()
        tk.Label(body, text="Sort by", bg=BG, fg=MUTED,
                 font=(self.font, 9, "bold")).pack(anchor=tk.W)
        for val, text in labels.items():
            ttk.Radiobutton(body, text=text, variable=key, value=val,
                            style="Dark.TRadiobutton").pack(anchor=tk.W, pady=3)
        tk.Label(body, text="Order", bg=BG, fg=MUTED,
                 font=(self.font, 9, "bold")).pack(anchor=tk.W, pady=(14, 0))
        for val, text in [("asc", "Ascending"), ("desc", "Descending")]:
            ttk.Radiobutton(body, text=text, variable=order, value=val,
                            style="Dark.TRadiobutton").pack(anchor=tk.W, pady=3)

        def apply():
            k = key.get()
            sorted_list = sorted(
                self.students,
                key=lambda s: s.name.lower() if k == "name" else getattr(s, k),
                reverse=(order.get() == "desc"))
            direction = "descending" if order.get() == "desc" else "ascending"
            self.render("Sorted records", sorted_list,
                        subtitle=f"by {labels[k].lower()}, {direction}")
            win.destroy()

        ttk.Button(body, text="Apply sort", style="Accent.TButton",
                   command=apply).pack(fill=tk.X, pady=(18, 0))
        self.finish_popup(win)

    def add_student(self):
        code = simpledialog.askinteger("Add Student", "Student number (1000-9999):",
                                       parent=self.root, minvalue=1000, maxvalue=9999)
        if code is None:
            return
        if any(s.code == code for s in self.students):
            messagebox.showwarning("Duplicate", "That student number already exists.")
            return
        name = simpledialog.askstring("Add Student", "Student name:", parent=self.root)
        if not name or not name.strip() or "," in name:
            messagebox.showwarning("Invalid", "Enter a name without commas.")
            return
        marks = []
        for i in range(1, 4):
            m = simpledialog.askinteger("Add Student", f"Coursework mark {i} (0-20):",
                                        parent=self.root, minvalue=0, maxvalue=20)
            if m is None:
                return
            marks.append(m)
        exam = simpledialog.askinteger("Add Student", "Exam mark (0-100):",
                                       parent=self.root, minvalue=0, maxvalue=100)
        if exam is None:
            return
        new = Student(code, name.strip(), *marks, exam)
        self.students.append(new)
        save_students(self.students)
        self.render("All records", self.students, select=new)
        self.set_status(f"Added {new.name}.")

    def delete_student(self):
        s = self.ask_student("Delete Student")
        if s and messagebox.askyesno("Confirm", f"Delete {s.name} ({s.code})?"):
            self.students.remove(s)
            save_students(self.students)
            self.render("All records", self.students)
            self.set_status(f"Deleted record for {s.name}.")

    def update_student(self):
        s = self.ask_student("Update Student")
        if not s:
            return
        win = self.popup(f"Update {s.name}")
        body = tk.Frame(win, bg=BG, padx=26, pady=22)
        body.pack()
        tk.Label(body, text="Choose item to update", bg=BG, fg=TEXT,
                 font=(self.font, 12, "bold")).pack(anchor=tk.W, pady=(0, 2))
        tk.Label(body, text=s.name, bg=BG, fg=MUTED,
                 font=(self.font, 9)).pack(anchor=tk.W, pady=(0, 12))
        fields = [("Name", "name"), ("Student number", "code"),
                  ("Coursework 1", 0), ("Coursework 2", 1),
                  ("Coursework 3", 2), ("Exam mark", "exam")]
        for text, field in fields:
            ttk.Button(body, text=text, width=26, style="Field.TButton",
                       command=lambda f=field: self.update_field(s, f, win)
                       ).pack(pady=3, fill=tk.X)
        self.finish_popup(win)

    def update_field(self, s, field, win):
        if field == "name":
            val = simpledialog.askstring("Update", "New name:", parent=win)
            if not val or not val.strip() or "," in val:
                return
            s.name = val.strip()
        elif field == "code":
            val = simpledialog.askinteger("Update", "New number (1000-9999):",
                                          parent=win, minvalue=1000, maxvalue=9999)
            if val is None:
                return
            if any(o.code == val and o is not s for o in self.students):
                messagebox.showwarning("Duplicate", "That number is already in use.")
                return
            s.code = val
        elif field == "exam":
            val = simpledialog.askinteger("Update", "New exam mark (0-100):",
                                          parent=win, minvalue=0, maxvalue=100)
            if val is None:
                return
            s.exam = val
        else:
            val = simpledialog.askinteger("Update", "New coursework mark (0-20):",
                                          parent=win, minvalue=0, maxvalue=20)
            if val is None:
                return
            s.marks[field] = val
        save_students(self.students)
        win.destroy()
        self.render("All records", self.students, select=s)
        self.set_status(f"Updated record for {s.name}.")


if __name__ == "__main__":
    root = tk.Tk()
    StudentManagerApp(root)
    root.mainloop()