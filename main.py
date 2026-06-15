"""Hotel Management System entry point."""

import sys


def _verify_database() -> None:
    """Fail fast with a clear message when MySQL is unreachable."""
    try:
        from database.connection import get_db

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
    except Exception as exc:
        print(
            "Database connection failed. Check MySQL is running and .env settings.\n"
            f"Details: {exc}",
            file=sys.stderr,
        )
        sys.exit(1)


def main() -> None:
    _verify_database()
    try:
        from ui.app import HotelApp

        app = HotelApp()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    except Exception as exc:
        print(f"Failed to start application: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
