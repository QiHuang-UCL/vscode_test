import calendar
import random
import tkinter as tk
from datetime import date
from tkinter import ttk


class TodoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Neon Orbit Todo")
        self.root.geometry("960x620")
        self.root.minsize(820, 520)
        self.colors = {
            "bg_root": "#060a14",
            "bg_shell": "#0a1222",
            "bg_card": "#0d1a2f",
            "bg_panel": "#0a1a26",
            "text_main": "#d9f6ff",
            "text_sub": "#79a4b8",
            "cyan": "#35f2ff",
            "cyan_dim": "#13354b",
            "blue": "#2f6fff",
            "purple": "#b14dff",
            "input_bg": "#071424",
            "input_border": "#1a3b58",
            "list_bg": "#081726",
            "list_border": "#1b3f61",
            "day_bg": "#0b1f31",
            "day_fg": "#82e6ff",
            "day_empty": "#0c1624",
            "day_empty_fg": "#37536e",
            "day_has": "#2b1f4a",
            "day_has_fg": "#e0c7ff",
            "day_sel": "#22d7ff",
            "day_sel_fg": "#00121f",
        }
        self.root.configure(bg=self.colors["bg_root"])

        self.selected_date = date.today()
        self.display_year = self.selected_date.year
        self.display_month = self.selected_date.month
        self.todos_by_date: dict[str, list[str]] = {}
        self.day_buttons: list[tk.Button] = []

        self.stars: list[dict[str, float]] = []
        self.scan_offset = 0

        self._build_background()
        self._build_style()
        self._build_ui()
        self._refresh_calendar()
        self._render_todo_list()
        self._animate_background()

    def _build_background(self) -> None:
        self.bg_canvas = tk.Canvas(
            self.root,
            bd=0,
            highlightthickness=0,
            relief="flat",
            bg=self.colors["bg_root"],
        )
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        for _ in range(85):
            self.stars.append(
                {
                    "x": random.uniform(0, 960),
                    "y": random.uniform(0, 620),
                    "r": random.uniform(1.8, 4.6),
                    "speed": random.uniform(0.15, 0.55),
                }
            )

        self.root.bind("<Configure>", self._on_resize, add="+")

    def _on_resize(self, _event: tk.Event) -> None:
        width = max(self.root.winfo_width(), 1)
        height = max(self.root.winfo_height(), 1)
        self.bg_canvas.configure(width=width, height=height)

        for star in self.stars:
            if star["x"] > width:
                star["x"] = random.uniform(0, width)
            if star["y"] > height:
                star["y"] = random.uniform(0, height)

    def _animate_background(self) -> None:
        width = max(self.root.winfo_width(), 1)
        height = max(self.root.winfo_height(), 1)

        self.bg_canvas.delete("all")
        self.bg_canvas.create_rectangle(0, 0, width, height, fill=self.colors["bg_root"], outline="")

        self.scan_offset = (self.scan_offset + 2) % 48
        y = -self.scan_offset
        while y < height:
            self.bg_canvas.create_line(0, y, width, y, fill="#0e1d33")
            y += 24

        for star in self.stars:
            sx = star["x"]
            sy = star["y"]
            radius = star["r"]

            self.bg_canvas.create_oval(
                sx - radius * 2.2,
                sy - radius * 2.2,
                sx + radius * 2.2,
                sy + radius * 2.2,
                fill="#0f3b5f",
                outline="",
            )
            self.bg_canvas.create_oval(
                sx - radius,
                sy - radius,
                sx + radius,
                sy + radius,
                fill="#8afaff",
                outline="",
            )

            star["y"] = sy + star["speed"]
            if star["y"] > height + 2:
                star["y"] = -2.0
                star["x"] = random.uniform(0, width)

        self.root.after(45, self._animate_background)

    def _build_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Shell.TFrame", background=self.colors["bg_shell"])
        style.configure("Card.TFrame", background=self.colors["bg_card"], relief="flat")
        style.configure("Panel.TFrame", background=self.colors["bg_panel"], relief="flat")

        style.configure(
            "Title.TLabel",
            background=self.colors["bg_card"],
            foreground=self.colors["cyan"],
            font=("Consolas", 24, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.colors["bg_card"],
            foreground=self.colors["text_sub"],
            font=("Consolas", 11),
        )
        style.configure(
            "Section.TLabel",
            background=self.colors["bg_panel"],
            foreground=self.colors["cyan"],
            font=("Consolas", 12, "bold"),
        )

        style.configure(
            "Input.TEntry",
            fieldbackground=self.colors["input_bg"],
            foreground=self.colors["text_main"],
            bordercolor=self.colors["input_border"],
            lightcolor=self.colors["input_border"],
            darkcolor=self.colors["input_border"],
            padding=10,
            insertcolor=self.colors["cyan"],
            relief="solid",
            borderwidth=1,
        )

        style.configure(
            "Add.TButton",
            font=("Consolas", 11, "bold"),
            foreground="#00121f",
            background=self.colors["cyan"],
            borderwidth=0,
            focusthickness=0,
            padding=(18, 10),
        )
        style.map(
            "Add.TButton",
            background=[("active", "#89f8ff"), ("pressed", "#1ebcd6")],
        )

        style.configure(
            "Nav.TButton",
            font=("Consolas", 10, "bold"),
            foreground=self.colors["cyan"],
            background=self.colors["cyan_dim"],
            borderwidth=0,
            padding=(10, 6),
        )
        style.map(
            "Nav.TButton",
            background=[("active", "#1a415c"), ("pressed", "#0e2f45")],
        )

        style.configure(
            "Hint.TLabel",
            background=self.colors["bg_card"],
            foreground=self.colors["text_sub"],
            font=("Consolas", 10),
        )

    def _build_ui(self) -> None:
        shell = ttk.Frame(self.root, style="Shell.TFrame", padding=24)
        shell.place(relx=0.5, rely=0.5, relwidth=0.96, relheight=0.94, anchor="center")

        card = ttk.Frame(shell, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="NEON ORBIT // TODO GRID", style="Title.TLabel").pack(anchor="w")
        ttk.Label(card, text="按日期管理待办，点击日历查看当天任务", style="Subtitle.TLabel").pack(
            anchor="w", pady=(2, 16)
        )

        content = ttk.Frame(card, style="Card.TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content, style="Card.TFrame", padding=(0, 0, 12, 0))
        left.grid(row=0, column=0, sticky="nsew")

        self.date_title_var = tk.StringVar()
        ttk.Label(left, textvariable=self.date_title_var, style="Subtitle.TLabel").pack(anchor="w", pady=(0, 10))

        input_row = ttk.Frame(left, style="Card.TFrame")
        input_row.pack(fill="x")

        self.todo_var = tk.StringVar()
        self.entry = ttk.Entry(input_row, textvariable=self.todo_var, style="Input.TEntry")
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.focus_set()

        ttk.Button(input_row, text="+ 添加", style="Add.TButton", command=self.add_todo).pack(side="left", padx=(12, 0))

        self.message_var = tk.StringVar(value="输入待办后添加到当前选中日期")
        ttk.Label(left, textvariable=self.message_var, style="Hint.TLabel").pack(anchor="w", pady=(10, 10))

        self.listbox = tk.Listbox(
            left,
            bg=self.colors["list_bg"],
            fg=self.colors["text_main"],
            font=("Consolas", 12),
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["list_border"],
            selectbackground=self.colors["blue"],
            selectforeground="#ffffff",
            activestyle="none",
        )
        self.listbox.pack(fill="both", expand=True)

        right = ttk.Frame(content, style="Panel.TFrame", padding=14)
        right.grid(row=0, column=1, sticky="nsew")

        cal_head = ttk.Frame(right, style="Panel.TFrame")
        cal_head.pack(fill="x", pady=(0, 8))

        ttk.Button(cal_head, text="<", style="Nav.TButton", command=self._prev_month).pack(side="left")

        self.month_var = tk.StringVar()
        ttk.Label(cal_head, textvariable=self.month_var, style="Section.TLabel").pack(side="left", padx=10)

        ttk.Button(cal_head, text=">", style="Nav.TButton", command=self._next_month).pack(side="left")

        ttk.Button(cal_head, text="今天", style="Nav.TButton", command=self._go_today).pack(side="right")

        week_frame = ttk.Frame(right, style="Panel.TFrame")
        week_frame.pack(fill="x", pady=(0, 4))
        week_names = ["一", "二", "三", "四", "五", "六", "日"]
        for idx, text in enumerate(week_names):
            lbl = tk.Label(
                week_frame,
                text=text,
                bg=self.colors["bg_panel"],
                fg=self.colors["text_sub"],
                font=("Consolas", 10, "bold"),
            )
            lbl.grid(row=0, column=idx, sticky="nsew", padx=1)
            week_frame.columnconfigure(idx, weight=1)

        self.days_frame = ttk.Frame(right, style="Panel.TFrame")
        self.days_frame.pack(fill="both", expand=True)

        for r in range(6):
            self.days_frame.rowconfigure(r, weight=1)
            for c in range(7):
                if r == 0:
                    self.days_frame.columnconfigure(c, weight=1)
                btn = tk.Button(
                    self.days_frame,
                    text="",
                    bd=1,
                    relief="solid",
                    font=("Consolas", 10),
                    bg=self.colors["day_bg"],
                    fg=self.colors["day_fg"],
                    activebackground=self.colors["cyan_dim"],
                    activeforeground=self.colors["cyan"],
                    highlightthickness=1,
                    highlightbackground=self.colors["input_border"],
                    command=lambda: None,
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                self.day_buttons.append(btn)

        self.entry.bind("<Return>", lambda _event: self.add_todo())

    def _date_key(self, value: date) -> str:
        return value.isoformat()

    def _set_display_month(self, year: int, month: int) -> None:
        self.display_year = year
        self.display_month = month
        self._refresh_calendar()

    def _prev_month(self) -> None:
        month = self.display_month - 1
        year = self.display_year
        if month == 0:
            month = 12
            year -= 1
        self._set_display_month(year, month)

    def _next_month(self) -> None:
        month = self.display_month + 1
        year = self.display_year
        if month == 13:
            month = 1
            year += 1
        self._set_display_month(year, month)

    def _go_today(self) -> None:
        today = date.today()
        self.selected_date = today
        self.display_year = today.year
        self.display_month = today.month
        self._refresh_calendar()
        self._render_todo_list()

    def _refresh_calendar(self) -> None:
        self.month_var.set(f"{self.display_year}年 {self.display_month:02d}月")

        cal = calendar.Calendar(firstweekday=0)
        month_matrix = cal.monthdayscalendar(self.display_year, self.display_month)
        while len(month_matrix) < 6:
            month_matrix.append([0] * 7)

        for idx, btn in enumerate(self.day_buttons):
            row = idx // 7
            col = idx % 7
            day_number = month_matrix[row][col]

            if day_number == 0:
                btn.configure(
                    text="",
                    state="disabled",
                    bg=self.colors["day_empty"],
                    fg=self.colors["day_empty_fg"],
                    command=lambda: None,
                )
                continue

            day_date = date(self.display_year, self.display_month, day_number)
            day_key = self._date_key(day_date)
            has_todo = bool(self.todos_by_date.get(day_key))
            is_selected = day_date == self.selected_date

            bg = self.colors["day_bg"]
            fg = self.colors["day_fg"]
            if has_todo:
                bg = self.colors["day_has"]
                fg = self.colors["day_has_fg"]
            if is_selected:
                bg = self.colors["day_sel"]
                fg = self.colors["day_sel_fg"]

            btn.configure(
                text=str(day_number),
                state="normal",
                bg=bg,
                fg=fg,
                command=lambda d=day_date: self.select_date(d),
            )

    def select_date(self, picked: date) -> None:
        self.selected_date = picked
        self.display_year = picked.year
        self.display_month = picked.month
        self._refresh_calendar()
        self._render_todo_list()

    def _render_todo_list(self) -> None:
        self.listbox.delete(0, tk.END)

        key = self._date_key(self.selected_date)
        todos = self.todos_by_date.get(key, [])

        for text in todos:
            self.listbox.insert(tk.END, f"• {text}")

        self.date_title_var.set(f"当前日期：{self.selected_date.strftime('%Y-%m-%d')}")
        self.message_var.set(f"这一天共有 {len(todos)} 条待办")

    def add_todo(self) -> None:
        raw_text = self.todo_var.get().strip()
        if not raw_text:
            self.message_var.set("请输入内容后再添加")
            return

        key = self._date_key(self.selected_date)
        if key not in self.todos_by_date:
            self.todos_by_date[key] = []

        self.todos_by_date[key].append(raw_text)
        self.todo_var.set("")
        self._refresh_calendar()
        self._render_todo_list()
        self.message_var.set(f"已添加到 {self.selected_date.strftime('%Y-%m-%d')}：{raw_text}")


def main() -> None:
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
