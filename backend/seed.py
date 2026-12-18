"""Initialize the local assessment database with reproducible demo data."""
from backend import salary_domain as domain


if __name__ == "__main__":
    domain.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    domain.initialize()
    count = domain.seed_employees()
    print(f"Database ready: {count:,} synthetic employees in {domain.DB_PATH}")
