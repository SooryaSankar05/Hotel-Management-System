# Hotel Management System

A Python + MySQL hotel management application with a modern CustomTkinter GUI for booking, check-in/out, room service, search, updates, and cancellations.

## Features

- **Dashboard** — Live room occupancy and active booking overview
- **Booking** — Search vacant rooms by type/option and create reservations
- **Check-In / Check-Out** — Guest lifecycle management with validation
- **Room Service** — Time-aware food menu and order placement
- **Search / Update / Cancel** — Manage existing bookings

## Project Structure

```
├── main.py                 # Application entry point
├── database/               # Connection management & SQL schema
├── models/                 # Data models (Guest, Room, Food)
├── services/               # Business logic layer
├── ui/                     # CustomTkinter GUI
├── utils/                  # Config, validators, helpers
└── tests/                  # Integration tests
```

## Requirements

- Python 3.10+
- MySQL Server 8.0+

## Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd "Hotel Mangement"
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the database**

   Copy `.env.example` to `.env` and set your MySQL credentials:

   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=hotel
   DB_PORT=3306
   ```

5. **Initialize the database**

   ```bash
   mysql -u root -p < database/schema.sql
   python database/migrate_statuses.py   # if upgrading from legacy data
   ```

## Running the Application

```bash
python main.py
```

## Running Tests

```bash
python -m unittest tests.test_services -v
```

## Security Improvements

- Parameterized SQL queries (no string concatenation)
- Credentials loaded from environment variables via `.env`
- Input validation on all user-facing forms
- Centralized database connection management with transactions

## Legacy Code

Original console-based modules are preserved in `legacy/` for reference.

## License

Educational / academic project.
