"""Tkinter GUI for the Student class diagram: python gui.py"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from student_system import Grade
from student_system.api import ApiError, StudentService, create_demo_service

SEMESTERS = ["2026-2027 Fall", "2026-2027 Spring", "2027-2028 Fall", "2027-2028 Spring"]

CANVAS = "#f4f5f7"
CARD = "#ffffff"
PANEL = "#f8fafc"
BORDER = "#e5e7eb"
LIGHT = "#f1f5f9"
SHADOW = "#e6e8ee"
TEXT = "#0f172a"
BODY = "#334155"
MUTED = "#64748b"
FAINT = "#94a3b8"
SPOT = "#18202c"
INDIGO = "#4f46e5"
INDIGO_DARK = "#4338ca"
INDIGO_SOFT = "#eef2ff"
EMERALD = "#059669"
ROSE = "#e11d48"
ROSE_DARK = "#be123c"
AMBER = "#d97706"
VIOLET = "#7c3aed"
SKY = "#0284c7"
FONT = "Segoe UI"

BUTTONS = {
    "primary": (INDIGO, "white", INDIGO, INDIGO_DARK),
    "danger_solid": (ROSE, "white", ROSE, ROSE_DARK),
    "success": ("#ecfdf5", "#047857", "#a7f3d0", "#d1fae5"),
    "danger": ("#fff1f2", ROSE_DARK, "#fecdd3", "#ffe4e6"),
    "outline": (CARD, BODY, BORDER, LIGHT),
    "nav": (CARD, "#475569", CARD, LIGHT),
    "nav_active": (SPOT, "white", SPOT, SPOT),
}


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(points, smooth=True, **kw)


def make_gradient(width: int, height: int, step: int = 8) -> tk.PhotoImage:
    base = (244, 245, 247)
    glows = [((0.12, 0.0), (99, 102, 241), 0.22, 0.55),
             ((0.88, 0.08), (16, 185, 129), 0.20, 0.55)]
    diagonal = (width ** 2 + height ** 2) ** 0.5
    columns, rows = width // step + 1, height // step + 1
    image = tk.PhotoImage(width=columns, height=rows)
    for row in range(rows):
        colors = []
        for column in range(columns):
            x, y = column * step, row * step
            rgb = list(base)
            for (fx, fy), glow, alpha, reach in glows:
                distance = ((x - fx * width) ** 2 + (y - fy * height) ** 2) ** 0.5
                a = alpha * max(0.0, 1 - distance / (reach * diagonal))
                rgb = [c * (1 - a) + g * a for c, g in zip(rgb, glow)]
            colors.append("#%02x%02x%02x" % tuple(round(c) for c in rgb))
        image.put("{" + " ".join(colors) + "}", to=(0, row))
    return image.zoom(step)


class Backdrop(tk.Canvas):

    def __init__(self, parent, app) -> None:
        super().__init__(parent, bg=CANVAS, highlightthickness=0, bd=0)
        self.app = app
        app.backdrops.append(self)
        self.bind("<Configure>", lambda _: self.paint())

    def paint(self) -> None:
        self.delete("backdrop")
        x, y = self.app.offset(self)
        self.create_image(-x, -y, image=self.app.gradient, anchor="nw", tags="backdrop")
        self.tag_lower("backdrop")


class Rounded(tk.Frame):

    def __init__(self, parent, fill=CARD, outline=BORDER, radius=18, padx=18, pady=18,
                 shadow=False):
        super().__init__(parent, bg=parent.cget("bg"))
        self.app = parent.app if isinstance(parent, Backdrop) else None
        if self.app:
            self.app.backdrops.append(self)
        self.fill, self.outline, self.radius = fill, outline, radius
        self.shadow = 3 if shadow else 0
        self.canvas = tk.Canvas(self, bg=parent.cget("bg"), highlightthickness=0, bd=0,
                                width=1, height=1)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.inner = tk.Frame(self, bg=fill)
        self.inner.pack(fill="both", expand=True, padx=padx, pady=(pady, pady + self.shadow))
        self.canvas.bind("<Configure>", lambda _: self.redraw())

    def redraw(self) -> None:
        canvas = self.canvas
        width, height = canvas.winfo_width(), canvas.winfo_height()
        bottom = height - self.shadow - 1
        canvas.delete("all")
        if self.app:
            x, y = self.app.offset(self)
            canvas.create_image(-x, -y, image=self.app.gradient, anchor="nw")
        if self.shadow:
            round_rect(canvas, 1, self.shadow + 1, width - 2, height - 1, self.radius,
                       fill=SHADOW, outline="")
        round_rect(canvas, 0, 0, width - 1, bottom, self.radius, fill=self.fill,
                   outline=self.outline)

    def set_outline(self, color: str) -> None:
        self.outline = color
        self.redraw()

    paint = redraw


class RoundButton(tk.Canvas):
    def __init__(self, parent, text, command, kind="primary", pill=False):
        self.font = tkfont.Font(family=FONT, size=9, weight="bold")
        width = self.font.measure(text) + 32
        height = self.font.metrics("linespace") + 16
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"),
                         highlightthickness=0, bd=0, cursor="hand2")
        self.text, self.command, self.kind, self.pill = text, command, kind, pill
        self.size = (width, height)
        self.draw()
        self.bind("<Enter>", lambda _: self.draw(hover=True))
        self.bind("<Leave>", lambda _: self.draw())
        self.bind("<Button-1>", lambda _: self.invoke())

    def draw(self, hover=False) -> None:
        fill, fg, outline, hover_fill = BUTTONS[self.kind]
        width, height = self.size
        self.delete("all")
        round_rect(self, 0, 0, width - 1, height - 1, height / 2 if self.pill else 10,
                   fill=hover_fill if hover else fill, outline=outline)
        self.create_text(width / 2, height / 2, text=self.text, fill=fg, font=self.font)

    def set_kind(self, kind: str) -> None:
        self.kind = kind
        self.draw()

    def invoke(self) -> None:
        self.command()


def label(parent, text="", size=10, weight="normal", color=BODY, **kw) -> tk.Label:
    bg = kw.pop("bg", parent.cget("bg"))
    return tk.Label(parent, text=text, bg=bg, fg=color,
                    font=(FONT, size, weight), **kw)


def apply_style(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 10), background=CANVAS, foreground=BODY)
    style.configure("Flat.TCombobox", fieldbackground="white", background="white",
                    bordercolor="white", lightcolor="white", darkcolor="white",
                    arrowcolor=MUTED, padding=3, foreground=TEXT)
    style.map("Flat.TCombobox", fieldbackground=[("readonly", "white")],
              selectbackground=[("readonly", "white")], selectforeground=[("readonly", TEXT)],
              background=[("active", "white")])
    style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=BODY,
                    rowheight=34, borderwidth=0, font=(FONT, 10))
    style.configure("Treeview.Heading", background=PANEL, foreground=FAINT, relief="flat",
                    borderwidth=0, font=(FONT, 8, "bold"), padding=8)
    style.map("Treeview.Heading", background=[("active", PANEL)])
    style.map("Treeview", background=[("selected", INDIGO_SOFT)],
              foreground=[("selected", TEXT)])
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure("Vertical.TScrollbar", background=LIGHT, troughcolor=CARD,
                    bordercolor=CARD, arrowcolor=FAINT, lightcolor=LIGHT, darkcolor=LIGHT)


class StudentApp:
    PAGES = ["Overview", "Courses", "Enrollments", "Transcript"]

    def __init__(self, root: tk.Tk, service: StudentService) -> None:
        self.root = root
        self.service = service
        self.confirm = messagebox.askyesno
        self.show_error = lambda title, message: self.set_status(message, error=True)
        self.current_page = None
        self.backdrops = []
        self._repaint_pending = False

        root.title("Student Management System")
        root.geometry("1320x800")
        root.minsize(1150, 680)
        root.configure(bg=CANVAS)
        apply_style(root)
        self.gradient = make_gradient(root.winfo_screenwidth(), root.winfo_screenheight())

        self.number, self.name, self.email = tk.StringVar(), tk.StringVar(), tk.StringVar()
        self.search = tk.StringVar()
        self.sort_by_gpa = False
        self.course = tk.StringVar()
        self.semester = tk.StringVar(value=SEMESTERS[0])
        self.grade = tk.StringVar()
        self.new_code, self.new_title = tk.StringVar(), tk.StringVar()
        self.new_credits = tk.StringVar(value="3")
        self.new_prerequisite = tk.StringVar(value="None")
        self.search.trace_add("write", lambda *_: self.refresh_students(self.selected_number()))

        shell = self.shell = Backdrop(root, self)
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(0, weight=1)
        shell.rowconfigure(1, weight=1)
        self._build_header(shell)

        pages = Backdrop(shell, self)
        pages.grid(row=1, column=0, sticky="nsew", padx=20, pady=(14, 0))
        pages.columnconfigure(0, weight=1)
        pages.rowconfigure(0, weight=1)
        self.pages = {
            "Overview": self._build_overview(pages),
            "Courses": self._build_courses_page(pages),
            "Enrollments": self._build_enrollments_page(pages),
            "Transcript": self._build_transcript_page(pages),
        }
        for frame in self.pages.values():
            frame.grid(row=0, column=0, sticky="nsew")

        status_bar = Rounded(shell, radius=14, padx=14, pady=6)
        status_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=(12, 14))
        self.status = label(status_bar.inner, "Ready", 9, color=MUTED, anchor="w")
        self.status.pack(fill="x")
        root.bind("<Configure>", lambda _: self.schedule_repaint(), add="+")
        root.bind_all("<Control-k>", lambda _: self.header_search.entry.focus_set())

        self.refresh_courses()
        self.refresh_students()
        self.show_page("Overview")


    def make_card(self, parent, title=None, subtitle=None, padx=22, pady=20) -> Rounded:
        card = Rounded(parent, radius=22, padx=padx, pady=pady, shadow=True)
        if title:
            label(card.inner, title, 12, "bold", TEXT).grid(row=0, column=0, sticky="w")
        if subtitle:
            label(card.inner, subtitle, 9, color=MUTED).grid(row=1, column=0, sticky="w",
                                                             pady=(0, 14))
        return card

    def make_entry(self, parent, var, width=16) -> Rounded:
        box = Rounded(parent, fill="white", outline=BORDER, radius=12, padx=11, pady=7)
        entry = tk.Entry(box.inner, textvariable=var, relief="flat", bd=0, bg="white", fg=TEXT,
                         font=(FONT, 10), insertbackground=TEXT, highlightthickness=0,
                         width=width)
        entry.pack(fill="x")
        entry.bind("<FocusIn>", lambda _: box.set_outline(INDIGO))
        entry.bind("<FocusOut>", lambda _: box.set_outline(BORDER))
        box.entry = entry
        return box

    def make_combo(self, parent, var, values, width=12) -> Rounded:
        box = Rounded(parent, fill="white", outline=BORDER, radius=12, padx=6, pady=4)
        combo = ttk.Combobox(box.inner, textvariable=var, values=values, state="readonly",
                             style="Flat.TCombobox", width=width)
        combo.pack(fill="x")
        box.combo = combo
        return box

    def make_table(self, parent, columns, height=5) -> tuple[Rounded, ttk.Treeview]:
        box = Rounded(parent, fill="white", outline=BORDER, radius=16, padx=6, pady=6)
        table = ttk.Treeview(box.inner, columns=[c[0] for c in columns], show="headings",
                             height=height)
        for key, text, width, anchor in columns:
            table.heading(key, text=text, anchor=anchor)
            table.column(key, width=width, minwidth=50, anchor=anchor)
        scroll = ttk.Scrollbar(box.inner, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scroll.set)
        table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        table.tag_configure("odd", background="#fbfcfd")
        for status, color in [("Passed", EMERALD), ("Failed", ROSE), ("Active", INDIGO)]:
            table.tag_configure(status, foreground=color)
        return box, table

    def labelled(self, parent, text, widget_box, row, column, padx=(0, 12)) -> None:
        label(parent, text, 8, "bold", MUTED).grid(row=row, column=column, sticky="w")
        widget_box.grid(row=row + 1, column=column, sticky="ew", padx=padx, pady=(4, 12))


    def _build_header(self, parent) -> None:
        header = Rounded(parent, radius=20, padx=14, pady=9, shadow=True)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 0))
        bar = header.inner

        logo = tk.Canvas(bar, width=36, height=36, bg=CARD, highlightthickness=0)
        round_rect(logo, 0, 0, 35, 35, 12, fill=SPOT, outline="")
        logo.create_text(18, 18, text="S", fill="white", font=(FONT, 11, "bold"))
        logo.pack(side="left")
        label(bar, "Student System", 11, "bold", TEXT, padx=10).pack(side="left")

        nav = tk.Frame(bar, bg=CARD)
        nav.pack(side="left", padx=24)
        self.nav = {}
        for page in self.PAGES:
            button = RoundButton(nav, page, lambda p=page: self.show_page(p), "nav", pill=True)
            button.pack(side="left", padx=2)
            self.nav[page] = button

        label(bar, "AII003 · Software Engineering", 8, "bold", INDIGO_DARK,
              bg=INDIGO_SOFT, padx=10, pady=4).pack(side="right")
        search_box = tk.Frame(bar, bg=CARD)
        search_box.pack(side="right", padx=12)
        self.header_search = self.make_entry(search_box, self.search, width=22)
        self.header_search.pack(side="left")
        label(search_box, "Ctrl+K", 8, color=FAINT, padx=8).pack(side="left")

    def _build_overview(self, parent) -> tk.Frame:
        page = Backdrop(parent, self)
        page.columnconfigure((0, 1), weight=1, uniform="half")
        page.rowconfigure(1, weight=1)

        kpis = Backdrop(page, self)
        kpis.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        self.stats, self.stat_notes, self.charts = {}, {}, {}
        for i, (key, caption, color) in enumerate([
            ("students", "Total Students", INDIGO), ("courses", "Total Courses", VIOLET),
            ("enrollments", "Total Enrollments", AMBER), ("gpa", "Average GPA", EMERALD),
        ]):
            tile = Rounded(kpis, radius=20, padx=18, pady=14, shadow=True)
            tile.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))
            kpis.columnconfigure(i, weight=1, uniform="kpi")
            chart = tk.Canvas(tile.inner, width=110, height=44, bg=CARD, highlightthickness=0)
            chart.pack(side="right", anchor="s")
            label(tile.inner, caption, 9, color=MUTED).pack(anchor="w")
            self.stats[key] = label(tile.inner, "0", 22, "bold", TEXT)
            self.stats[key].pack(anchor="w")
            self.stat_notes[key] = label(tile.inner, "", 8, color=MUTED)
            self.stat_notes[key].pack(anchor="w")
            self.charts[key] = (chart, color)
            self._make_clickable(tile, lambda k=key: self.on_kpi_click(k), color)

        self._build_students_card(page)
        self._build_detail_card(page)
        return page

    def _build_students_card(self, page) -> None:
        card = self.make_card(page)
        card.grid(row=1, column=0, sticky="nsew", padx=(0, 7))
        body = card.inner
        body.columnconfigure(0, weight=1)
        body.rowconfigure(4, weight=1)

        head = tk.Frame(body, bg=CARD)
        head.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        RoundButton(head, "+ New Student", self.new_student, "outline", pill=True).pack(
            side="right")
        label(head, "Students", 12, "bold", TEXT).pack(anchor="w")
        label(head, "Manage, add, update or remove student profiles", 9,
              color=MUTED).pack(anchor="w")

        form = Rounded(body, fill=PANEL, outline="#e9edf3", radius=16, padx=14, pady=12)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        inner = form.inner
        inner.columnconfigure((0, 1, 2), weight=1, uniform="field")
        self.number_box = self.make_entry(inner, self.number, 10)
        for col, (text, box) in enumerate([("STUDENT NUMBER", self.number_box),
                                           ("NAME", self.make_entry(inner, self.name, 10)),
                                           ("EMAIL", self.make_entry(inner, self.email, 10))]):
            self.labelled(inner, text, box, 0, col, padx=(0, 10 if col < 2 else 0))
        buttons = tk.Frame(inner, bg=PANEL)
        buttons.grid(row=2, column=0, columnspan=3, sticky="w")
        for text, kind, command in [("+ Add", "primary", self.add_student),
                                    ("Update", "outline", self.update_student),
                                    ("Delete", "danger_solid", self.delete_student),
                                    ("Clear", "outline", self.clear_form)]:
            RoundButton(buttons, text, command, kind).pack(side="left", padx=(0, 8))

        self.make_entry(body, self.search).grid(row=2, column=0, sticky="ew", pady=(0, 4))
        label(body, "Type above to filter by name or ID", 8, color=FAINT).grid(
            row=3, column=0, sticky="w", pady=(0, 8))
        box, self.students = self.make_table(body, [("number", "STUDENT ID", 95, "center"),
                                                    ("name", "NAME", 160, "w"),
                                                    ("gpa", "GPA", 60, "center"),
                                                    ("credits", "CREDITS", 70, "center"),
                                                    ("status", "STATUS", 105, "center")])
        box.grid(row=4, column=0, sticky="nsew")
        self.students.bind("<<TreeviewSelect>>", lambda _: self.on_select())

        foot = tk.Frame(body, bg=CARD)
        foot.grid(row=5, column=0, sticky="ew", pady=(10, 0))
        self.count_label = label(foot, "", 8, color=MUTED)
        self.count_label.pack(side="left")
        label(foot, "Data kept in memory", 8, color=FAINT).pack(side="right")

    def _build_detail_card(self, page) -> None:
        card = self.make_card(page)
        card.grid(row=1, column=1, sticky="nsew", padx=(7, 0))
        body = card.inner
        body.columnconfigure((0, 1, 2), weight=1, uniform="field")
        body.rowconfigure(5, weight=1)

        spot = Rounded(body, fill=SPOT, outline=SPOT, radius=18, padx=18, pady=14)
        spot.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 16))
        inner = spot.inner
        self.avatar = tk.Canvas(inner, width=50, height=50, bg=SPOT, highlightthickness=0)
        self.avatar.pack(side="left")
        self.ring = tk.Canvas(inner, width=62, height=62, bg=SPOT, highlightthickness=0)
        ring_text = tk.Frame(inner, bg=SPOT)
        ring_text.pack(side="right")
        label(ring_text, "GPA", 8, "bold", FAINT).pack(anchor="w")
        self.gpa_label = label(ring_text, "", 10, "bold", "#34d399")
        self.gpa_label.pack(anchor="w")
        self.ring.pack(side="right", padx=10)
        info = tk.Frame(inner, bg=SPOT, padx=14)
        info.pack(side="left", fill="x", expand=True)
        self.profile_name = label(info, "", 13, "bold", "white", anchor="w")
        self.profile_name.pack(fill="x")
        self.profile_info = label(info, "", 9, color="#cbd5e1", anchor="w")
        self.profile_info.pack(fill="x")

        course_box = self.make_combo(body, self.course, [])
        self.course_box = course_box.combo
        for col, (text, box) in enumerate([
            ("COURSE", course_box),
            ("SEMESTER", self.make_combo(body, self.semester, SEMESTERS)),
            ("GRADE", self.make_combo(body, self.grade, [g.name for g in Grade]))]):
            self.labelled(body, text, box, 1, col, padx=(0, 10 if col < 2 else 0))

        buttons = tk.Frame(body, bg=CARD)
        buttons.grid(row=3, column=0, columnspan=3, sticky="w", pady=(0, 16))
        for text, kind, command in [("+ Enroll Course", "primary", self.enroll),
                                    ("Assign Grade", "success", self.assign_grade),
                                    ("Drop Course", "danger", self.drop),
                                    ("View Transcript", "outline", self.open_transcript)]:
            RoundButton(buttons, text, command, kind).pack(side="left", padx=(0, 8))

        head = tk.Frame(body, bg=CARD)
        head.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        label(head, "Current Enrollments", 11, "bold", TEXT).pack(side="left")
        self.summary = label(head, "", 9, color=MUTED)
        self.summary.pack(side="right")
        box, self.enrollments = self.make_table(body, [("course", "COURSE", 160, "w"),
                                                       ("semester", "SEMESTER", 130, "center"),
                                                       ("grade", "GRADE", 60, "center"),
                                                       ("status", "STATUS", 80, "center")])
        box.grid(row=5, column=0, columnspan=3, sticky="nsew")
        self.enrollments.bind("<<TreeviewSelect>>", lambda _: self.on_enrollment_select())

    def _build_courses_page(self, parent) -> tk.Frame:
        page = Backdrop(parent, self)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        card = self.make_card(page, "Courses", "Add courses and set prerequisites")
        card.grid(row=0, column=0, sticky="nsew")
        body = card.inner
        body.columnconfigure(0, weight=1)
        body.rowconfigure(4, weight=1)

        form = Rounded(body, fill=PANEL, outline="#e9edf3", radius=16, padx=14, pady=12)
        form.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        inner = form.inner
        inner.columnconfigure((0, 1, 2, 3), weight=1, uniform="field")
        prerequisite = self.make_combo(inner, self.new_prerequisite, [])
        self.prerequisite_box = prerequisite.combo
        for col, (text, box) in enumerate([
            ("CODE", self.make_entry(inner, self.new_code, 10)),
            ("TITLE", self.make_entry(inner, self.new_title, 10)),
            ("CREDITS", self.make_combo(inner, self.new_credits, [str(n) for n in range(1, 9)])),
            ("PREREQUISITE", prerequisite)]):
            self.labelled(inner, text, box, 0, col, padx=(0, 10 if col < 3 else 0))
        RoundButton(inner, "+ Add Course", self.add_course, "primary").grid(
            row=2, column=0, sticky="w")

        box, self.courses = self.make_table(body, [("code", "CODE", 90, "center"),
                                                   ("title", "TITLE", 220, "w"),
                                                   ("credits", "CREDITS", 70, "center"),
                                                   ("capacity", "CAPACITY", 80, "center"),
                                                   ("prerequisites", "PREREQUISITES", 140,
                                                    "center"),
                                                   ("students", "ENROLLED", 80, "center")])
        box.grid(row=4, column=0, sticky="nsew")
        return page

    def _build_enrollments_page(self, parent) -> tk.Frame:
        page = Backdrop(parent, self)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        card = self.make_card(page, "All Enrollments", "Every course registration in the "
                                                       "department. Double-click a row to "
                                                       "open that student.")
        card.grid(row=0, column=0, sticky="nsew")
        card.inner.columnconfigure(0, weight=1)
        card.inner.rowconfigure(2, weight=1)
        box, self.all_enrollments = self.make_table(card.inner, [
            ("number", "STUDENT ID", 100, "center"), ("name", "NAME", 170, "w"),
            ("course", "COURSE", 200, "w"), ("semester", "SEMESTER", 140, "center"),
            ("grade", "GRADE", 70, "center"), ("status", "STATUS", 90, "center")])
        box.grid(row=2, column=0, sticky="nsew")
        self.all_enrollments.bind("<Double-1>", lambda _: self.open_enrollment_student())
        return page

    def _build_transcript_page(self, parent) -> tk.Frame:
        page = Backdrop(parent, self)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        card = self.make_card(page, "Transcript")
        card.grid(row=0, column=0, sticky="nsew")
        body = card.inner
        body.columnconfigure(0, weight=1)
        body.rowconfigure(2, weight=1)
        self.transcript_subtitle = label(body, "", 9, color=MUTED)
        self.transcript_subtitle.grid(row=1, column=0, sticky="w", pady=(0, 14))
        box = Rounded(body, fill=PANEL, outline=BORDER, radius=16, padx=18, pady=14)
        box.grid(row=2, column=0, sticky="nsew")
        self.transcript_text = tk.Text(box.inner, font=("Consolas", 11), bg=PANEL, fg=TEXT,
                                       relief="flat", bd=0, highlightthickness=0)
        self.transcript_text.pack(fill="both", expand=True)
        return page

    def _make_clickable(self, tile: Rounded, command, color) -> None:
        def bind_all(widget):
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", lambda _: command())
            widget.bind("<Enter>", lambda _: tile.set_outline(color))
            widget.bind("<Leave>", lambda _: tile.set_outline(BORDER))
            for child in widget.winfo_children():
                bind_all(child)
        bind_all(tile)


    def draw_bars(self, key, values) -> None:
        chart, color = self.charts[key]
        chart.delete("all")
        top = max(values, default=0) or 1
        width = 110 / max(len(values), 1)
        for i, value in enumerate(values):
            height = 6 + 36 * value / top
            round_rect(chart, i * width + 4, 44 - height, (i + 1) * width - 4, 43, 4,
                       fill=color if value else LIGHT, outline="")

    def draw_split(self, key, parts) -> None:
        chart, _ = self.charts[key]
        chart.delete("all")
        total = sum(n for n, _ in parts)
        x = 0
        round_rect(chart, 0, 18, 109, 30, 6, fill=LIGHT, outline="")
        for count, color in parts:
            if total and count:
                width = 110 * count / total
                chart.create_rectangle(x, 18, x + width, 30, fill=color, outline="")
                x += width

    def draw_progress(self, key, ratio) -> None:
        chart, color = self.charts[key]
        chart.delete("all")
        round_rect(chart, 0, 18, 109, 30, 6, fill=LIGHT, outline="")
        if ratio:
            round_rect(chart, 0, 18, max(12, 109 * ratio), 30, 6, fill=color, outline="")

    def draw_profile_graphics(self, initial, gpa) -> None:
        self.avatar.delete("all")
        round_rect(self.avatar, 0, 0, 49, 49, 16, fill="#2c3646", outline="")
        self.avatar.create_text(25, 25, text=initial, fill="white", font=(FONT, 15, "bold"))
        color = ("#34d399" if gpa is not None and gpa >= 3.5 else
                 "#818cf8" if gpa is not None and gpa >= 2.0 else
                 "#fb7185" if gpa is not None else FAINT)
        self.ring.delete("all")
        self.ring.create_oval(5, 5, 57, 57, outline="#2f3a4a", width=5)
        if gpa:
            self.ring.create_arc(5, 5, 57, 57, start=90, extent=-min(359.9, 360 * gpa / 4),
                                 style="arc", outline=color, width=5)
        self.ring.create_text(31, 31, text="--" if gpa is None else f"{gpa:.2f}", fill="white",
                              font=(FONT, 10, "bold"))
        text = ("Pending" if gpa is None else "Excellent" if gpa >= 3.5 else
                "Satisfactory" if gpa >= 2.0 else "At Risk")
        self.gpa_label.configure(text=text, fg=color)


    def show_page(self, name: str) -> None:
        for page, button in self.nav.items():
            button.set_kind("nav_active" if page == name else "nav")
        if name == "Enrollments":
            self.refresh_all_enrollments()
        if name == "Transcript":
            self.refresh_transcript()
        self.root.tk.call("raise", self.pages[name]._w)
        self.schedule_repaint()
        self.current_page = name

    def offset(self, widget) -> tuple[int, int]:
        return (widget.winfo_rootx() - self.shell.winfo_rootx(),
                widget.winfo_rooty() - self.shell.winfo_rooty())

    def schedule_repaint(self) -> None:
        if not self._repaint_pending:
            self._repaint_pending = True
            self.root.after(60, self.repaint)

    def repaint(self) -> None:
        self._repaint_pending = False
        for widget in self.backdrops:
            if widget.winfo_ismapped():
                widget.paint()

    def on_kpi_click(self, key: str) -> None:
        if key == "students":
            self.sort_by_gpa = False
            self.search.set("")
            self.show_page("Overview")
            self.set_status("Showing all students.")
        elif key == "courses":
            self.show_page("Courses")
        elif key == "enrollments":
            self.show_page("Enrollments")
        elif key == "gpa":
            self.sort_by_gpa = not self.sort_by_gpa
            self.refresh_students(self.selected_number())
            self.show_page("Overview")
            self.set_status("Students sorted by GPA (highest first)." if self.sort_by_gpa
                            else "Students shown in original order.")

    def set_status(self, message: str, error: bool = False) -> None:
        self.status.configure(text=("✖  " if error else "✔  ") + message,
                              fg=ROSE if error else EMERALD)
        if error:
            self.root.bell()

    def run(self, action, success: str) -> bool:
        try:
            action()
        except ApiError as error:
            self.show_error("Error", error.message)
            return False
        except ValueError as error:
            self.show_error("Error", str(error))
            return False
        self.set_status(success)
        return True

    def selected_number(self):
        selection = self.students.selection()
        return selection[0] if selection else None

    def selected_code(self) -> str:
        return self.course.get().split(" | ")[0]

    def require_student(self):
        number = self.selected_number()
        if number is None:
            self.show_error("Error", "Select a student first.")
        return number

    def new_student(self) -> None:
        self.clear_form()
        self.number_box.entry.focus_set()

    def add_student(self) -> None:
        data = {"student_number": self.number.get().strip(), "name": self.name.get().strip(),
                "email": self.email.get().strip()}
        if self.run(lambda: self.service.create_student(data),
                    f"Student {data['student_number']} added."):
            self.refresh_students(select=data["student_number"])

    def update_student(self) -> None:
        number = self.require_student()
        if number is None:
            return
        data = {"name": self.name.get().strip(), "email": self.email.get().strip()}
        if self.run(lambda: self.service.update_student(number, data),
                    f"Student {number} updated."):
            self.refresh_students(select=number)

    def delete_student(self) -> None:
        number = self.require_student()
        if number is None or not self.confirm("Delete", f"Delete student {number}?"):
            return
        if self.run(lambda: self.service.delete_student(number), f"Student {number} deleted."):
            self.clear_form()
            self.refresh_students()
            self.refresh_courses()

    def enroll(self) -> None:
        number = self.require_student()
        if number is None:
            return
        data = {"course": self.selected_code(), "semester": self.semester.get()}
        if self.run(lambda: self.service.enroll(number, data),
                    f"Enrolled in {data['course']} for {data['semester']}."):
            self.refresh_students(select=number)
            self.refresh_courses()

    def drop(self) -> None:
        number = self.require_student()
        if number is None:
            return
        code, semester = self.selected_code(), self.semester.get()
        if self.run(lambda: self.service.drop(number, code, semester), f"Dropped {code}."):
            self.refresh_students(select=number)
            self.refresh_courses()

    def assign_grade(self) -> None:
        number = self.require_student()
        if number is None:
            return
        code = self.selected_code()
        data = {"semester": self.semester.get(), "grade": self.grade.get()}
        if self.run(lambda: self.service.assign_grade(number, code, data),
                    f"Grade {data['grade']} assigned for {code}."):
            self.refresh_students(select=number)

    def open_transcript(self) -> None:
        if self.require_student() is not None:
            self.show_page("Transcript")

    def add_course(self) -> None:
        prerequisite = self.new_prerequisite.get().split(" | ")[0]
        data = {"code": self.new_code.get().strip(), "title": self.new_title.get().strip(),
                "credits": self.new_credits.get(),
                "prerequisites": [] if prerequisite == "None" else [prerequisite]}
        if self.run(lambda: self.service.create_course(data), f"Course {data['code']} added."):
            for var in (self.new_code, self.new_title):
                var.set("")
            self.new_prerequisite.set("None")
            self.refresh_courses()
            self.refresh_students(self.selected_number())

    def open_enrollment_student(self) -> None:
        selection = self.all_enrollments.selection()
        if selection:
            number = self.all_enrollments.item(selection[0], "values")[0]
            self.search.set("")
            self.refresh_students(select=number)
            self.show_page("Overview")

    @staticmethod
    def course_label(course) -> str:
        return f"{course.code} | {course.title}" if course.title else course.code

    @staticmethod
    def standing(student) -> str:
        gpa = student.calculate_gpa()
        if not student.enrollments:
            return "New"
        if gpa is not None and gpa < 2.0:
            return "Probation"
        if any(e.status.value == "Active" for e in student.enrollments):
            return "Active"
        return "Good standing"

    def refresh_courses(self) -> None:
        courses = self.service.department.courses
        labels = [self.course_label(c) for c in courses]
        self.course_box.configure(values=labels)
        self.prerequisite_box.configure(values=["None"] + labels)
        if not self.course.get() and labels:
            self.course.set(labels[0])
        self.courses.delete(*self.courses.get_children())
        for i, c in enumerate(courses):
            self.courses.insert("", "end", tags=("odd",) if i % 2 else (), values=(
                c.code, c.title or "-", c.credits, c.capacity,
                ", ".join(p.code for p in c.prerequisites) or "-", len(c.enrollments)))
        with_prerequisites = sum(1 for c in courses if c.prerequisites)
        self.stats["courses"].configure(text=len(courses))
        self.stat_notes["courses"].configure(text=f"{with_prerequisites} with prerequisites")
        self.draw_bars("courses", [len(c.enrollments) for c in courses])

    def refresh_all_enrollments(self) -> None:
        self.all_enrollments.delete(*self.all_enrollments.get_children())
        for s in self.service.department.students:
            for e in s.enrollments:
                self.all_enrollments.insert("", "end", tags=(e.status.value,), values=(
                    s.student_number, s.name, self.course_label(e.course), e.semester,
                    e.grade.name if e.grade else "-", e.status.value))

    def refresh_transcript(self) -> None:
        number = self.selected_number()
        self.transcript_text.configure(state="normal")
        self.transcript_text.delete("1.0", "end")
        if number is None:
            self.transcript_subtitle.configure(text="No student selected")
            self.transcript_text.insert("1.0", "Select a student on the Overview page first.")
        else:
            student = self.service.find_student(number)
            self.transcript_subtitle.configure(text=f"{student.name} ({student.student_number})")
            self.transcript_text.insert("1.0", student.transcript().render())
        self.transcript_text.configure(state="disabled")

    def refresh_students(self, select=None) -> None:
        query = self.search.get().strip().lower()
        students = self.service.department.students
        shown = [s for s in students
                 if query in s.name.lower() or query in s.student_number.lower()]
        if self.sort_by_gpa:
            shown.sort(key=lambda s: -1 if s.calculate_gpa() is None else s.calculate_gpa(),
                       reverse=True)
        self.students.delete(*self.students.get_children())
        for i, s in enumerate(shown):
            gpa = s.calculate_gpa()
            self.students.insert("", "end", iid=s.student_number, tags=("odd",) if i % 2 else (),
                                 values=(s.student_number, s.name,
                                         "--" if gpa is None else f"{gpa:.2f}",
                                         f"{s.earned_credits()} cr", self.standing(s)))
        if select and self.students.exists(select):
            self.students.selection_set(select)
            self.students.see(select)
        self.count_label.configure(text=f"{len(shown)} of {len(students)} students shown")
        self.refresh_stats()
        self.on_select()

    def refresh_stats(self) -> None:
        students = self.service.department.students
        standings = [self.standing(s) for s in students]
        enrollments = [e for s in students for e in s.enrollments]
        counts = {status: sum(1 for e in enrollments if e.status.value == status)
                  for status in ("Passed", "Active", "Failed")}
        gpas = [g for g in (s.calculate_gpa() for s in students) if g is not None]
        average = sum(gpas) / len(gpas) if gpas else None

        self.stats["students"].configure(text=len(students))
        self.stat_notes["students"].configure(
            text=f"{standings.count('Active')} active · {standings.count('Probation')} on probation")
        self.draw_bars("students", [standings.count(s) for s in
                                    ("New", "Active", "Good standing", "Probation")])
        self.stats["enrollments"].configure(text=len(enrollments))
        self.stat_notes["enrollments"].configure(
            text=f"{counts['Passed']} passed · {counts['Active']} active · "
                 f"{counts['Failed']} failed")
        self.draw_split("enrollments", [(counts["Passed"], EMERALD), (counts["Active"], INDIGO),
                                        (counts["Failed"], ROSE)])
        self.stats["gpa"].configure(text="--" if average is None else f"{average:.2f}")
        self.stat_notes["gpa"].configure(text="Out of 4.00")
        self.draw_progress("gpa", 0 if average is None else average / 4)

    def on_select(self) -> None:
        self.enrollments.delete(*self.enrollments.get_children())
        number = self.selected_number()
        if number is None:
            self.profile_name.configure(text="No student selected")
            self.profile_info.configure(text="Select a student from the list")
            self.draw_profile_graphics("?", None)
            self.summary.configure(text="")
            return
        student = self.service.find_student(number)
        self.number.set(student.student_number)
        self.name.set(student.name)
        self.email.set(student.email)
        gpa = student.calculate_gpa()
        gpa_text = "--" if gpa is None else f"{gpa:.2f}"
        self.profile_name.configure(text=student.name)
        self.profile_info.configure(text=f"ID: {student.student_number}  ·  {student.email}  ·  "
                                         f"{student.earned_credits()} credits earned")
        self.draw_profile_graphics(student.name[:1].upper(), gpa)
        self.summary.configure(text=f"Total credits: {student.earned_credits()}  ·  "
                                    f"Overall GPA: {gpa_text}")
        for e in student.enrollments:
            self.enrollments.insert("", "end", tags=(e.status.value,), values=(
                self.course_label(e.course), e.semester, e.grade.name if e.grade else "-",
                e.status.value))
        if self.current_page == "Transcript":
            self.refresh_transcript()

    def on_enrollment_select(self) -> None:
        selection = self.enrollments.selection()
        if selection:
            course, semester, *_ = self.enrollments.item(selection[0], "values")
            self.course.set(course)
            self.semester.set(semester)

    def clear_form(self) -> None:
        self.students.selection_remove(self.students.selection())
        for var in (self.number, self.name, self.email):
            var.set("")


CURRENT_COURSES = [("AII409", "Object-Oriented Programming II"), ("AII415", "Decision Making"),
                   ("AII463", "Image Processing"), ("COM490", "Engineering Design I"),
                   ("ENG202+THM202", "Akademik Yazma Becerileri")]


def add_sample_data(service: StudentService) -> None:
    fall, spring = SEMESTERS[0], SEMESTERS[1]
    for code, title in CURRENT_COURSES:
        service.create_course({"code": code, "title": title})
    for number, name, email in [("20221903", "Gülşah Gümüş", "student@example.com"),
                                ("20230417", "Chinedu Okafor", "chinedu@example.com"),
                                ("20230582", "Tendai Moyo", "tendai@example.com"),
                                ("20230761", "Omar Haddad", "omar@example.com"),
                                ("20240136", "Ayesha Malik", "ayesha@example.com")]:
        service.create_student({"student_number": number, "name": name, "email": email})
    for code in ["AII003"] + [code for code, _ in CURRENT_COURSES]:
        service.enroll("20221903", {"course": code, "semester": fall})
    for number, code, semester, grade in [
        ("20230417", "AII101", fall, "BA"), ("20230417", "AII102", spring, "AA"),
        ("20230417", "AII003", spring, None), ("20230582", "AII101", fall, "FF"),
        ("20230582", "AII003", fall, "CB"), ("20230761", "AII101", fall, "BB"),
        ("20230761", "AII003", fall, "AA"), ("20240136", "AII101", fall, None)]:
        service.enroll(number, {"course": code, "semester": semester})
        if grade:
            service.assign_grade(number, code, {"semester": semester, "grade": grade})


def main() -> None:
    root = tk.Tk()
    service = create_demo_service()
    add_sample_data(service)
    StudentApp(root, service)
    root.state("zoomed")
    root.mainloop()


if __name__ == "__main__":
    main()
