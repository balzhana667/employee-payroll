"""Қызметкерлердің жұмыс уақытын есепке алу және еңбекақы есептеу жүйесі (Tkinter + SQLite)."""
import tkinter as tk
from tkinter import ttk, messagebox

import database as db


def fmt(n):
    return f"{n:,}".replace(",", " ")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Жұмыс уақыты және еңбекақы есебі")
        self.geometry("980x620")
        self.minsize(860, 540)
        ttk.Style(self).theme_use("clam")

        ttk.Label(
            self, text="Қызметкерлердің жұмыс уақыты мен еңбекақысын есепке алу жүйесі",
            font=("Segoe UI", 15, "bold"),
        ).pack(pady=(12, 6))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tab_emp = ttk.Frame(nb)
        self.tab_work = ttk.Frame(nb)
        self.tab_salary = ttk.Frame(nb)
        nb.add(self.tab_emp, text="  Қызметкерлер  ")
        nb.add(self.tab_work, text="  Жұмыс уақыты  ")
        nb.add(self.tab_salary, text="  Еңбекақы  ")

        self.build_employees_tab()
        self.build_work_tab()
        self.build_salary_tab()
        self.refresh_employees()
        self.refresh_work()

    # ---------- көмекші ----------
    @staticmethod
    def make_tree(parent, columns, widths):
        frame = ttk.Frame(parent)
        tree = ttk.Treeview(frame, columns=[c for c, _ in columns], show="headings")
        for (key, title), w in zip(columns, widths):
            tree.heading(key, text=title)
            tree.column(key, width=w, anchor="center" if key not in ("full_name", "name") else "w")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tree

    @staticmethod
    def field(parent, label, row, col, width=20, var=None):
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky="w", padx=6, pady=3)
        e = ttk.Entry(parent, width=width, textvariable=var)
        e.grid(row=row + 1, column=col, sticky="w", padx=6, pady=(0, 4))
        return e

    # ---------- 1. Қызметкерлер ----------
    def build_employees_tab(self):
        form = ttk.LabelFrame(self.tab_emp, text="Жаңа қызметкер")
        form.pack(fill="x", padx=10, pady=10)
        self.e_name = self.field(form, "Аты-жөні", 0, 0, 26)
        self.e_pos = self.field(form, "Лауазымы", 0, 1, 18)
        self.e_dep = self.field(form, "Бөлімі", 0, 2, 14)
        self.e_date = self.field(form, "Қабылданған күні (ЖЖЖЖ-АА-КК)", 0, 3, 16)
        self.e_rate = self.field(form, "Сағаттық ақы (₸)", 0, 4, 10)
        ttk.Button(form, text="Қызметкерді қосу", command=self.add_employee).grid(
            row=1, column=5, padx=10)

        cols = [("id", "ID"), ("full_name", "Аты-жөні"), ("pos", "Лауазымы"),
                ("dep", "Бөлім"), ("date", "Қабылданған күні"), ("rate", "Сағаттық ақы")]
        frame, self.tree_emp = self.make_tree(self.tab_emp, cols, [50, 220, 160, 120, 150, 110])
        frame.pack(fill="both", expand=True, padx=10)

        bar = ttk.Frame(self.tab_emp)
        bar.pack(fill="x", padx=10, pady=8)
        ttk.Label(bar, text="Жаңа сағаттық ақы:").pack(side="left")
        self.new_rate = ttk.Entry(bar, width=10)
        self.new_rate.pack(side="left", padx=6)
        ttk.Button(bar, text="Ақыны өзгерту", command=self.change_rate).pack(side="left")
        ttk.Button(bar, text="Таңдалғанды жою", command=self.remove_employee).pack(side="right")

    def refresh_employees(self):
        self.tree_emp.delete(*self.tree_emp.get_children())
        for r in db.get_employees():
            self.tree_emp.insert("", "end", values=r)
        names = [f"{r[0]} - {r[1]}" for r in db.get_employees()]
        if hasattr(self, "cmb_emp"):
            self.cmb_emp["values"] = names

    def add_employee(self):
        name, pos, dep = self.e_name.get().strip(), self.e_pos.get().strip(), self.e_dep.get().strip()
        date, rate = self.e_date.get().strip(), self.e_rate.get().strip()
        if not name or not rate.isdigit():
            messagebox.showwarning("Қате", "Аты-жөнін және сағаттық ақыны (сан) дұрыс енгізіңіз.")
            return
        db.add_employee(name, pos, dep, date, int(rate))
        for e in (self.e_name, self.e_pos, self.e_dep, self.e_date, self.e_rate):
            e.delete(0, "end")
        self.refresh_employees()

    def selected_employee_id(self):
        sel = self.tree_emp.selection()
        if not sel:
            messagebox.showinfo("Ескерту", "Алдымен кестеден қызметкерді таңдаңыз.")
            return None
        return int(self.tree_emp.item(sel[0])["values"][0])

    def change_rate(self):
        emp_id = self.selected_employee_id()
        if emp_id is None:
            return
        if not self.new_rate.get().strip().isdigit():
            messagebox.showwarning("Қате", "Жаңа ақыны сан түрінде енгізіңіз.")
            return
        db.update_rate(emp_id, int(self.new_rate.get()))
        self.new_rate.delete(0, "end")
        self.refresh_employees()

    def remove_employee(self):
        emp_id = self.selected_employee_id()
        if emp_id is None:
            return
        if messagebox.askyesno("Растау", "Қызметкер және оның барлық жазбалары жойылады. Жалғастырасыз ба?"):
            db.delete_employee(emp_id)
            self.refresh_employees()
            self.refresh_work()

    # ---------- 2. Жұмыс уақыты ----------
    def build_work_tab(self):
        form = ttk.LabelFrame(self.tab_work, text="Жұмыс уақытын тіркеу")
        form.pack(fill="x", padx=10, pady=10)
        ttk.Label(form, text="Қызметкер").grid(row=0, column=0, sticky="w", padx=6, pady=3)
        self.cmb_emp = ttk.Combobox(form, width=28, state="readonly")
        self.cmb_emp.grid(row=1, column=0, padx=6, pady=(0, 4))
        self.w_date = self.field(form, "Күні (ЖЖЖЖ-АА-КК)", 0, 1, 14)
        self.w_start = self.field(form, "Басталуы (СС:ММ)", 0, 2, 10)
        self.w_end = self.field(form, "Аяқталуы (СС:ММ)", 0, 3, 10)
        self.w_hours = self.field(form, "Сағат саны", 0, 4, 8)
        ttk.Button(form, text="Сағатты есептеу", command=self.auto_hours).grid(row=1, column=5, padx=6)
        ttk.Button(form, text="Жұмыс уақытын тіркеу", command=self.add_work).grid(row=1, column=6, padx=6)

        cols = [("id", "№"), ("name", "Қызметкер"), ("date", "Күні"),
                ("start", "Басталуы"), ("end", "Аяқталуы"), ("hours", "Сағат")]
        frame, self.tree_work = self.make_tree(self.tab_work, cols, [50, 240, 130, 110, 110, 80])
        frame.pack(fill="both", expand=True, padx=10)
        bar = ttk.Frame(self.tab_work)
        bar.pack(fill="x", padx=10, pady=8)
        ttk.Button(bar, text="Таңдалған жазбаны жою", command=self.remove_work).pack(side="right")

    def refresh_work(self):
        self.tree_work.delete(*self.tree_work.get_children())
        for r in db.get_work_time():
            self.tree_work.insert("", "end", values=r)
        self.cmb_emp["values"] = [f"{r[0]} - {r[1]}" for r in db.get_employees()]

    def auto_hours(self):
        try:
            h = db.calc_hours(self.w_start.get().strip(), self.w_end.get().strip())
        except ValueError as e:
            messagebox.showwarning("Қате", f"Уақытты СС:ММ форматында енгізіңіз.\n{e}")
            return
        self.w_hours.delete(0, "end")
        self.w_hours.insert(0, str(h))

    def add_work(self):
        if not self.cmb_emp.get():
            messagebox.showwarning("Қате", "Қызметкерді таңдаңыз.")
            return
        if not self.w_hours.get().strip():
            self.auto_hours()
        try:
            db.add_work_time(
                int(self.cmb_emp.get().split(" - ")[0]), self.w_date.get().strip(),
                self.w_start.get().strip(), self.w_end.get().strip(), int(self.w_hours.get()),
            )
        except ValueError:
            messagebox.showwarning("Қате", "Күнді ЖЖЖЖ-АА-КК форматында, сағатты сан түрінде енгізіңіз.")
            return
        self.refresh_work()

    def remove_work(self):
        sel = self.tree_work.selection()
        if sel:
            db.delete_work_time(int(self.tree_work.item(sel[0])["values"][0]))
            self.refresh_work()

    # ---------- 3. Еңбекақы ----------
    def build_salary_tab(self):
        form = ttk.LabelFrame(self.tab_salary, text="Еңбекақыны есептеу")
        form.pack(fill="x", padx=10, pady=10)
        ttk.Label(form, text="Ай (ЖЖЖЖ-АА, мысалы 2026-11):").pack(side="left", padx=6, pady=8)
        self.s_month = ttk.Entry(form, width=12)
        self.s_month.pack(side="left")
        ttk.Button(form, text="Жалақыны есептеу", command=self.calc_salary).pack(side="left", padx=10)
        ttk.Label(self.tab_salary,
                  text="Жалпы жалақы = Жалпы жұмыс сағаты × Сағаттық төлемақы",
                  font=("Segoe UI", 10, "italic")).pack(anchor="w", padx=12)

        cols = [("name", "Қызметкер"), ("hours", "Жұмыс сағаты"),
                ("rate", "Сағаттық ақы (₸)"), ("salary", "Есептелген жалақы (₸)")]
        frame, self.tree_sal = self.make_tree(self.tab_salary, cols, [260, 140, 160, 200])
        frame.pack(fill="both", expand=True, padx=10, pady=8)
        self.total_var = tk.StringVar(value="Жалпы сома: —")
        ttk.Label(self.tab_salary, textvariable=self.total_var,
                  font=("Segoe UI", 13, "bold")).pack(anchor="e", padx=14, pady=(0, 10))

    def calc_salary(self):
        try:
            rows, total = db.calculate_salary(self.s_month.get().strip())
        except ValueError:
            messagebox.showwarning("Қате", "Айды ЖЖЖЖ-АА форматында енгізіңіз. Мысалы: 2026-11")
            return
        self.tree_sal.delete(*self.tree_sal.get_children())
        for name, hours, rate, salary in rows:
            self.tree_sal.insert("", "end", values=(name, hours, fmt(rate), fmt(salary)))
        if not rows:
            messagebox.showinfo("Нәтиже", "Бұл ай бойынша жұмыс уақыты тіркелмеген.")
        self.total_var.set(f"Барлық қызметкерлерге жалпы сома: {fmt(total)} теңге")


if __name__ == "__main__":
    db.init_db()
    App().mainloop()
