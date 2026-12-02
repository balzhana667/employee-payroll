"""SQLite деректер базасымен жұмыс (Employees, WorkTime, Salary)."""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("payroll.db")

SEED_EMPLOYEES = [
    (1, "Айдана Сәрсенова", "Бағдарламашы", "IT", "2025-09-01", 1500),
    (2, "Данияр Қасымов", "Жүйелік әкімші", "IT", "2024-03-15", 1800),
    (3, "Мадина Әлиева", "Бухгалтер", "Қаржы", "2025-01-10", 1700),
    (4, "Ерлан Нұрланов", "Техник", "Қолдау", "2023-11-20", 1600),
    (5, "Аружан Мұратова", "Дизайнер", "IT", "2024-06-12", 1900),
    (6, "Нұрсұлтан Әбілов", "Менеджер", "Басқару", "2023-08-05", 2000),
    (7, "Әсел Бекова", "HR маманы", "Кадр бөлімі", "2025-02-18", 1650),
    (8, "Әлихан Омаров", "Аналитик", "IT", "2024-10-21", 2100),
    (9, "Жанар Төлегенова", "Экономист", "Қаржы", "2023-12-11", 1750),
    (10, "Бауыржан Иманов", "Инженер", "Қолдау", "2024-04-09", 1850),
]


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(seed=True):
    """Кестелерді құру және (бос болса) бастапқы деректерді енгізу."""
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS Employees (
            employee_id INTEGER PRIMARY KEY,
            full_name   TEXT NOT NULL,
            position    TEXT,
            department  TEXT,
            hire_date   TEXT,
            hourly_rate INTEGER
        );
        CREATE TABLE IF NOT EXISTS WorkTime (
            work_id     INTEGER PRIMARY KEY,
            employee_id INTEGER,
            work_date   TEXT,
            start_time  TEXT,
            end_time    TEXT,
            hours       INTEGER,
            FOREIGN KEY (employee_id) REFERENCES Employees(employee_id)
        );
        CREATE TABLE IF NOT EXISTS Salary (
            salary_id    INTEGER PRIMARY KEY,
            employee_id  INTEGER,
            month        TEXT,
            total_hours  INTEGER,
            hourly_rate  INTEGER,
            total_salary INTEGER,
            FOREIGN KEY (employee_id) REFERENCES Employees(employee_id)
        );
        """)
        if seed and conn.execute("SELECT COUNT(*) FROM Employees").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO Employees VALUES (?, ?, ?, ?, ?, ?)", SEED_EMPLOYEES
            )


# ---------- Қызметкерлер ----------
def get_employees():
    with connect() as conn:
        return conn.execute(
            "SELECT employee_id, full_name, position, department, hire_date, hourly_rate "
            "FROM Employees ORDER BY employee_id"
        ).fetchall()


def add_employee(full_name, position, department, hire_date, hourly_rate):
    with connect() as conn:
        conn.execute(
            "INSERT INTO Employees (full_name, position, department, hire_date, hourly_rate) "
            "VALUES (?, ?, ?, ?, ?)",
            (full_name, position, department, hire_date, hourly_rate),
        )


def update_rate(employee_id, hourly_rate):
    with connect() as conn:
        conn.execute(
            "UPDATE Employees SET hourly_rate = ? WHERE employee_id = ?",
            (hourly_rate, employee_id),
        )


def delete_employee(employee_id):
    """Қызметкерді және оған байланысты жазбаларды жою."""
    with connect() as conn:
        conn.execute("DELETE FROM WorkTime WHERE employee_id = ?", (employee_id,))
        conn.execute("DELETE FROM Salary WHERE employee_id = ?", (employee_id,))
        conn.execute("DELETE FROM Employees WHERE employee_id = ?", (employee_id,))


# ---------- Жұмыс уақыты ----------
def calc_hours(start_time, end_time, lunch=1):
    """HH:MM форматындағы уақыттан жұмыс сағатын есептеу (түскі үзіліс шегеріледі)."""
    fmt = "%H:%M"
    delta = datetime.strptime(end_time, fmt) - datetime.strptime(start_time, fmt)
    hours = delta.total_seconds() / 3600
    if hours <= 0:
        raise ValueError("Аяқталу уақыты басталу уақытынан кейін болуы керек")
    if hours > 5:
        hours -= lunch
    return round(hours)


def add_work_time(employee_id, work_date, start_time, end_time, hours):
    datetime.strptime(work_date, "%Y-%m-%d")  # форматты тексеру
    with connect() as conn:
        conn.execute(
            "INSERT INTO WorkTime (employee_id, work_date, start_time, end_time, hours) "
            "VALUES (?, ?, ?, ?, ?)",
            (employee_id, work_date, start_time, end_time, hours),
        )


def get_work_time():
    with connect() as conn:
        return conn.execute(
            "SELECT w.work_id, e.full_name, w.work_date, w.start_time, w.end_time, w.hours "
            "FROM WorkTime w JOIN Employees e ON e.employee_id = w.employee_id "
            "ORDER BY w.work_date DESC, w.work_id DESC"
        ).fetchall()


def delete_work_time(work_id):
    with connect() as conn:
        conn.execute("DELETE FROM WorkTime WHERE work_id = ?", (work_id,))


# ---------- Еңбекақы ----------
def calculate_salary(month):
    """Таңдалған ай (YYYY-MM) бойынша жалақыны есептеп, Salary кестесіне сақтау.

    Жалпы жалақы = Жалпы жұмыс сағаты × Сағаттық төлемақы
    Қайтарады: ([(аты-жөні, сағат, ставка, жалақы), ...], жалпы сома)
    """
    datetime.strptime(month, "%Y-%m")  # форматты тексеру
    with connect() as conn:
        rows = conn.execute(
            "SELECT e.employee_id, e.full_name, SUM(w.hours), e.hourly_rate "
            "FROM Employees e JOIN WorkTime w ON w.employee_id = e.employee_id "
            "WHERE substr(w.work_date, 1, 7) = ? "
            "GROUP BY e.employee_id ORDER BY e.employee_id",
            (month,),
        ).fetchall()
        conn.execute("DELETE FROM Salary WHERE month = ?", (month,))  # қайталанбауы үшін
        result, total = [], 0
        for emp_id, name, hours, rate in rows:
            salary = hours * rate
            conn.execute(
                "INSERT INTO Salary (employee_id, month, total_hours, hourly_rate, total_salary) "
                "VALUES (?, ?, ?, ?, ?)",
                (emp_id, month, hours, rate, salary),
            )
            result.append((name, hours, rate, salary))
            total += salary
    return result, total
