import tempfile
import unittest
from pathlib import Path

from backend import salary_domain as domain


class SalaryDomainTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Path(self.temp_dir.name) / "test.db"
        domain.initialize(self.db)
        with domain.session(self.db) as con:
            con.execute("INSERT INTO employees VALUES(1, 'AC-00001', 'Avery Bennett', 'avery@example.test', 'India', 'Engineering', 'Active')")
            con.execute("INSERT INTO employees VALUES(2, 'AC-00002', 'Jordan Sharma', 'jordan@example.test', 'Canada', 'Finance', 'Active')")
        domain.add_salary_change(self.db, 1, 1_200_000, "INR", "2024-01-01")
        domain.add_salary_change(self.db, 2, 90_000, "CAD", "2024-01-01")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_salary_validation_normalizes_currency_and_rejects_invalid_values(self):
        self.assertEqual(domain.validate_salary("75000.129", "usd", "2025-04-01"), (75000.13, "USD", "2025-04-01"))
        for amount, currency, effective in [(0, "USD", "2025-01-01"), (-10, "USD", "2025-01-01"), ("nope", "USD", "2025-01-01"), (10, "XYZ", "2025-01-01"), (10, "USD", "2025-02-30")]:
            with self.subTest(amount=amount, currency=currency, effective=effective), self.assertRaises(ValueError):
                domain.validate_salary(amount, currency, effective)

    def test_salary_change_is_retained_and_duplicate_effective_dates_are_rejected(self):
        change = domain.add_salary_change(self.db, 1, 1_300_000, "INR", "2025-01-01")
        employee = domain.get_employee(self.db, 1)
        self.assertEqual(change["currency"], "INR")
        self.assertEqual(len(employee["history"]), 2)
        self.assertEqual(employee["annual_amount"], 1_300_000)
        with self.assertRaisesRegex(ValueError, "already exists"):
            domain.add_salary_change(self.db, 1, 1_350_000, "INR", "2025-01-01")

    def test_future_salary_does_not_replace_current_salary_early(self):
        domain.add_salary_change(self.db, 1, 1_500_000, "INR", "2999-01-01")
        self.assertEqual(domain.get_employee(self.db, 1)["annual_amount"], 1_200_000)

    def test_employee_search_and_country_filters_paginate(self):
        page = domain.employee_page(self.db, search="Avery", country="India", page_size=1)
        self.assertEqual(page["total"], 1)
        self.assertEqual(page["items"][0]["employee_code"], "AC-00001")
        empty = domain.employee_page(self.db, country="Japan")
        self.assertEqual((empty["total"], empty["items"]), (0, []))

    def test_summary_keeps_currency_totals_separate(self):
        result = domain.summary(self.db)
        self.assertEqual(result["total_employees"], 2)
        self.assertEqual({row["currency"] for row in result["currencies"]}, {"CAD", "INR"})
        self.assertEqual(sum(row["headcount"] for row in result["currencies"]), 2)

    def test_employee_creation_assigns_code_and_initial_salary_atomically(self):
        created = domain.create_employee(self.db, "  Taylor   Patel ", "TAYLOR@example.test", "India", "People", 1_100_000, "INR", "2025-01-01")
        self.assertEqual(created["employee_code"], "AC-00003")
        self.assertEqual(created["email"], "taylor@example.test")
        self.assertEqual(domain.get_employee(self.db, created["id"])["history"][0]["annual_amount"], 1_100_000)
        self.assertEqual(domain.summary(self.db)["total_employees"], 3)

    def test_duplicate_employee_email_and_bad_country_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "email already exists"):
            domain.create_employee(self.db, "Taylor Patel", "avery@example.test", "India", "People", 1_100_000, "INR", "2025-01-01")
        self.assertEqual(domain.summary(self.db)["total_employees"], 2)
        with self.assertRaisesRegex(ValueError, "supported country"):
            domain.create_employee(self.db, "Taylor Patel", "taylor@example.test", "Atlantis", "People", 1_100_000, "INR", "2025-01-01")

    def test_seed_has_exact_count_and_is_idempotent(self):
        seeded_db = Path(self.temp_dir.name) / "seed.db"
        domain.initialize(seeded_db)
        self.assertEqual(domain.seed_employees(seeded_db), 10_000)
        self.assertEqual(domain.seed_employees(seeded_db), 10_000)
        result = domain.employee_page(seeded_db, page=400, page_size=25)
        self.assertEqual(result["total"], 10_000)
        self.assertEqual(result["page"], 400)
        self.assertEqual(len(result["items"]), 25)


if __name__ == "__main__":
    unittest.main()
