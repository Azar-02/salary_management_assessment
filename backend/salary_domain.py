"""Salary rules and SQLite persistence for the assessment demo."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from contextlib import contextmanager
import re
import os

DB_PATH = Path(os.environ.get("SALARY_DB_PATH", Path(__file__).with_name("salary_management.db")))
COUNTRIES = [
    ("United States", "US", "USD"), ("India", "IN", "INR"),
    ("United Kingdom", "GB", "GBP"), ("Germany", "DE", "EUR"),
    ("Canada", "CA", "CAD"), ("Australia", "AU", "AUD"),
    ("Singapore", "SG", "SGD"), ("Japan", "JP", "JPY"),
]
DEPARTMENTS = ["Engineering", "Product", "People", "Finance", "Sales", "Marketing", "Operations", "Support"]
CURRENCIES = {"USD", "INR", "GBP", "EUR", "CAD", "AUD", "SGD", "JPY"}


def connect(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


@contextmanager
def session(db_path: str | Path = DB_PATH):
    """Commit or roll back a unit of work and always release the file handle."""
    con = connect(db_path)
    try:
        with con:
            yield con
    finally:
        con.close()


def initialize(db_path: str | Path = DB_PATH) -> None:
    with session(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS employees (
          id INTEGER PRIMARY KEY,
          employee_code TEXT NOT NULL UNIQUE,
          full_name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE,
          country TEXT NOT NULL,
          department TEXT NOT NULL,
          status TEXT NOT NULL CHECK(status IN ('Active', 'On leave', 'Inactive'))
        );
        CREATE TABLE IF NOT EXISTS salary_changes (
          id INTEGER PRIMARY KEY,
          employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
          annual_amount REAL NOT NULL CHECK(annual_amount > 0),
          currency TEXT NOT NULL CHECK(length(currency) = 3),
          effective_date TEXT NOT NULL,
          entered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          UNIQUE(employee_id, effective_date)
        );
        CREATE INDEX IF NOT EXISTS idx_employees_country_department ON employees(country, department);
        CREATE INDEX IF NOT EXISTS idx_employees_name ON employees(full_name);
        CREATE INDEX IF NOT EXISTS idx_salary_employee_date ON salary_changes(employee_id, effective_date DESC);
        """)


def validate_salary(amount: object, currency: object, effective_date: object) -> tuple[float, str, str]:
    try:
        numeric = float(amount)
    except (TypeError, ValueError):
        raise ValueError("Salary amount must be a number")
    if numeric <= 0 or numeric > 100_000_000 or numeric != numeric:
        raise ValueError("Salary amount must be greater than 0 and at most 100,000,000")
    code = str(currency or "").upper()
    if code not in CURRENCIES:
        raise ValueError("Currency must be one of the supported ISO codes")
    try:
        effective = date.fromisoformat(str(effective_date))
    except (TypeError, ValueError):
        raise ValueError("Effective date must be a valid date in YYYY-MM-DD format")
    return round(numeric, 2), code, effective.isoformat()


def seed_employees(db_path: str | Path = DB_PATH, count: int = 10_000) -> int:
    """Insert a stable synthetic workforce only when the database is empty."""
    import random
    from datetime import timedelta

    first_names = ["Avery", "Jordan", "Morgan", "Riley", "Casey", "Taylor", "Quinn", "Cameron", "Reese", "Alex", "Sam", "Jamie", "Drew", "Robin", "Skyler", "Parker"]
    last_names = ["Bennett", "Sharma", "Chen", "Patel", "Kim", "Garcia", "Wilson", "Khan", "Brown", "Singh", "Miller", "Davis", "Nguyen", "Clark", "Lopez", "Turner"]
    rng = random.Random(20261218)
    today = date.today()
    with session(db_path) as con:
        if con.execute("SELECT EXISTS(SELECT 1 FROM employees)").fetchone()[0]:
            return con.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        employees = []
        salaries = []
        for i in range(1, count + 1):
            middle_initial = chr(ord("A") + (i % 26))
            full_name = f"{rng.choice(first_names)} {rng.choice(last_names)} {middle_initial}."
            country, country_code, currency = rng.choice(COUNTRIES)
            department = rng.choice(DEPARTMENTS)
            status = "Inactive" if i % 23 == 0 else ("On leave" if i % 31 == 0 else "Active")
            employees.append((i, f"AC-{i:05d}", full_name, f"employee{i:05d}@acme.example", country, department, status))
            baseline = {"USD": 82000, "INR": 1450000, "GBP": 63000, "EUR": 71000, "CAD": 97000, "AUD": 108000, "SGD": 98000, "JPY": 8600000}[currency]
            amount = round(baseline * rng.uniform(0.72, 1.48), 2)
            effective = today - timedelta(days=365 + (i % 540))
            salaries.append((i, amount, currency, effective.isoformat()))
        con.executemany("INSERT INTO employees VALUES(?, ?, ?, ?, ?, ?, ?)", employees)
        con.executemany("INSERT INTO salary_changes(employee_id, annual_amount, currency, effective_date) VALUES(?, ?, ?, ?)", salaries)
        return len(employees)


def current_salary_clause() -> str:
    return """LEFT JOIN salary_changes s ON s.id = (
      SELECT s2.id FROM salary_changes s2
      WHERE s2.employee_id = e.id AND s2.effective_date <= date('now')
      ORDER BY s2.effective_date DESC, s2.id DESC LIMIT 1
    )"""


def employee_page(db_path: str | Path = DB_PATH, *, search: str = "", country: str = "", department: str = "", status: str = "", page: int = 1, page_size: int = 25) -> dict:
    page = max(1, int(page))
    page_size = min(100, max(1, int(page_size)))
    clauses, args = [], []
    if search.strip():
        needle = f"%{search.strip()}%"
        clauses.append("(e.full_name LIKE ? OR e.employee_code LIKE ? OR e.email LIKE ?)")
        args.extend([needle, needle, needle])
    for col, value in (("country", country), ("department", department), ("status", status)):
        if value:
            clauses.append(f"e.{col} = ?")
            args.append(value)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with session(db_path) as con:
        total = con.execute("SELECT COUNT(*) FROM employees e" + where, args).fetchone()[0]
        rows = con.execute("SELECT e.*, s.annual_amount, s.currency, s.effective_date "
                            "FROM employees e " + current_salary_clause() + where +
                            " ORDER BY e.id LIMIT ? OFFSET ?",
                            [*args, page_size, (page - 1) * page_size]).fetchall()
        return {"items": [dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}


def get_employee(db_path: str | Path, employee_id: int) -> dict | None:
    with session(db_path) as con:
        row = con.execute("SELECT e.*, s.annual_amount, s.currency, s.effective_date FROM employees e " + current_salary_clause() + " WHERE e.id=?", (employee_id,)).fetchone()
        if row is None:
            return None
        employee = dict(row)
        employee["history"] = [dict(x) for x in con.execute("SELECT id, annual_amount, currency, effective_date, entered_at FROM salary_changes WHERE employee_id=? ORDER BY effective_date DESC, id DESC", (employee_id,))]
        return employee


def add_salary_change(db_path: str | Path, employee_id: int, amount: object, currency: object, effective_date: object) -> dict:
    value, code, effective = validate_salary(amount, currency, effective_date)
    with session(db_path) as con:
        if not con.execute("SELECT 1 FROM employees WHERE id=?", (employee_id,)).fetchone():
            raise LookupError("Employee not found")
        try:
            cur = con.execute("INSERT INTO salary_changes(employee_id, annual_amount, currency, effective_date) VALUES(?, ?, ?, ?)", (employee_id, value, code, effective))
        except sqlite3.IntegrityError as exc:
            raise ValueError("A salary change already exists for this employee on that date") from exc
        row = con.execute("SELECT id, annual_amount, currency, effective_date, entered_at FROM salary_changes WHERE id=?", (cur.lastrowid,)).fetchone()
        return dict(row)


def create_employee(db_path: str | Path, full_name: object, email: object, country: object, department: object, amount: object, currency: object, effective_date: object) -> dict:
    name = " ".join(str(full_name or "").split())
    email_value = str(email or "").strip().lower()
    country_value = str(country or "").strip()
    department_value = str(department or "").strip()
    if len(name) < 2 or len(name) > 120:
        raise ValueError("Employee name must be between 2 and 120 characters")
    if len(email_value) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email_value):
        raise ValueError("Enter a valid employee email address")
    if country_value not in {row[0] for row in COUNTRIES}:
        raise ValueError("Select a supported country")
    if department_value not in DEPARTMENTS:
        raise ValueError("Select a supported department")
    value, code, effective = validate_salary(amount, currency, effective_date)
    with session(db_path) as con:
        employee_id = con.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM employees").fetchone()[0]
        employee_code = f"AC-{employee_id:05d}"
        try:
            con.execute("INSERT INTO employees(id, employee_code, full_name, email, country, department, status) VALUES(?, ?, ?, ?, ?, ?, 'Active')", (employee_id, employee_code, name, email_value, country_value, department_value))
            con.execute("INSERT INTO salary_changes(employee_id, annual_amount, currency, effective_date) VALUES(?, ?, ?, ?)", (employee_id, value, code, effective))
        except sqlite3.IntegrityError as exc:
            if "email" in str(exc).lower():
                raise ValueError("An employee with this email already exists") from exc
            raise ValueError("Could not create employee. Please check the employee details.") from exc
        return {"id": employee_id, "employee_code": employee_code, "full_name": name, "email": email_value, "country": country_value, "department": department_value, "status": "Active", "annual_amount": value, "currency": code, "effective_date": effective}


def summary(db_path: str | Path = DB_PATH) -> dict:
    with session(db_path) as con:
        total = con.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        active = con.execute("SELECT COUNT(*) FROM employees WHERE status='Active'").fetchone()[0]
        rows = con.execute("SELECT e.country, e.department, s.currency, COUNT(*) AS headcount, ROUND(AVG(s.annual_amount), 2) AS average_salary "
                           "FROM employees e " + current_salary_clause() + " WHERE s.id IS NOT NULL "
                           "GROUP BY e.country, e.department, s.currency ORDER BY e.country, e.department, s.currency").fetchall()
        currencies = con.execute("SELECT s.currency, SUM(s.annual_amount) AS total_salary, COUNT(*) AS headcount FROM employees e " + current_salary_clause() + " WHERE s.id IS NOT NULL GROUP BY s.currency ORDER BY s.currency").fetchall()
        countries = con.execute("SELECT e.country, COUNT(*) AS headcount FROM employees e GROUP BY e.country ORDER BY headcount DESC, e.country").fetchall()
        departments = con.execute("SELECT e.department, COUNT(*) AS headcount FROM employees e GROUP BY e.department ORDER BY headcount DESC, e.department").fetchall()
        return {"total_employees": total, "active_employees": active, "groups": [dict(x) for x in rows], "currencies": [dict(x) for x in currencies], "by_country": [dict(x) for x in countries], "by_department": [dict(x) for x in departments]}
