# Loan Tracker

A simple web application to track loans you have given, the interest on them, and the payments received. Built with Flask and SQLite.

> This is a loan tracking application, not an expense tracker.

## Features

- Add and manage borrowers
- Create loans with amount, interest rate, start date and due date
- Record payments against each loan
- See remaining balance for every loan
- Loans close automatically when fully paid
- Dashboard with total lent, total received and overdue loans

## Tech Stack

- Python 3
- Flask
- SQL
- HTML, CSS (Jinja2 templates)

## Project Structure

```
loan-tracker/
├── run.py          # routes and database logic
├── config.py       # app settings
├── static/         # CSS
└── templates/      # HTML pages
```

## Database

| Table | Description |
|---|---|
| borrowers | name, phone, address |
| loans | borrower, principal, interest rate, total payable, dates, status |
| payments | loan, amount, date, note |

Interest is calculated as simple interest:
`total payable = principal + (principal × rate × years / 100)`

## Getting Started

1. Clone the repository
   ```
   git clone https://github.com/your-username/loan-tracker.git
   cd loan-tracker
   ```
2. Install Flask
   ```
   pip install flask
   ```
3. Run the app
   ```
   python run.py
   ```
4. Open http://127.0.0.1:5000 in your browser

The database file `loan.db` is created automatically on first run.

## Usage

1. Add a borrower
2. Create a loan for that borrower
3. Open the loan to record payments
4. Check the dashboard for totals and overdue loans

## Future Improvements

- Login system
- Export loans to CSV
- Payment reminders
- Compound interest option

## License

MIT