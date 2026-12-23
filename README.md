# Hotel Management System (Python + MySQL + CustomTkinter)

A desktop-based Hotel Management System developed using Python, MySQL, and CustomTkinter. The application provides a complete solution for hotel operations including room booking, guest management, check-in/check-out processing, room service management, and reservation administration through a modern graphical user interface.

## Features

### Guest Management

- Create and manage guest reservations
- Search guest records
- Update guest information
- Cancel reservations

### Room Management

- View room availability for chosen dates
- Filter rooms by type and category
- Real-time occupancy tracking
- Room status management

### Check-In / Check-Out

- Guest check-in processing
- Guest check-out processing
- Booking validation
- Occupancy updates

### Room Service

- Food menu management
- Time-based menu availability
- Orders saved and added to the check-out bill

### Dashboard

- Occupancy overview
- Active booking statistics
- Room availability summary

## Technology Stack

- Python 3.10+
- MySQL 8.0+
- CustomTkinter
- mysql-connector-python
- python-dotenv

## Architecture

The application follows a layered architecture:

```text
UI Layer (CustomTkinter)
          │
          ▼
Business Logic Layer (Services)
          │
          ▼
Database Layer
          │
          ▼
MySQL Database
```

### Project Structure

```text
Hotel-Management-System/
│
├── main.py
├── database/
│   ├── connection.py
│   ├── schema.sql
│   ├── migrate_statuses.py
│   └── upgrade_history.sql
│
├── models/
├── services/
├── ui/
├── utils/
├── tests/
│
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

## Installation

### Clone Repository

```bash
git clone https://github.com/<username>/<repository>.git
cd <repository>
```

### Create Virtual Environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Database Configuration

Create a `.env` file from `.env.example`.

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=hotel
DB_PORT=3306
```

## Database Setup

Create the database and its schema:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS hotel"
mysql -u root -p hotel < database/schema.sql
```

If upgrading an older database, close the app on every PC and back up first:

```bash
mysqldump -u root -p hotel > hotel_backup.sql
python database/migrate_statuses.py
mysql -u root -p hotel < database/upgrade_history.sql
```

In Windows PowerShell, `<` does not work, so run these commands in Command Prompt.
Then update the app on every PC before opening it again. Older versions delete bookings at check-out.

## Running the Application

```bash
python main.py
```

## Running Tests

The tests delete bookings, so they only run on a database whose name ends in `_test`.
Create it once:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS hotel_test"
mysql -u root -p hotel_test < database/schema.sql
```

Set `DB_NAME` for the current terminal only. It overrides `.env`, so leave `.env` unchanged.
Close the terminal when you are done, so the app does not start on the test database.

Windows (PowerShell):

```powershell
$env:DB_NAME="hotel_test"
python -m unittest -v
```

Linux/macOS:

```bash
DB_NAME=hotel_test python -m unittest -v
```

## Security Improvements

- Environment-based configuration
- Parameterized SQL queries
- Input validation
- Transaction management
- Centralized database connections

## Future Enhancements

- PDF receipt generation
- Reporting dashboard
- Data export functionality
- Room service order history
- Analytics and insights

## License

This project was developed for educational and academic purposes.
