# LendFlow

LendFlow is a simple loan tracking web application. Use it to record the money you lend, track repayments, and see who still owes you and who is overdue.

> LendFlow is a **loan tracker**, not an expense tracker.

## Features

- Add, list and delete borrowers
- Give loans with amount, monthly interest rate, start date and due date
- Automatic **return amount** (principal + interest)
- Record payments and see the **balance left** on each loan
- Loans close automatically when fully paid (and can be reopened)
- Dashboard with total lent, total paid back, amount still to collect and overdue loans
- Search loans by borrower name and filter by status

## Tech Stack

- Python 3 and Flask
- MySQL
- HTML, CSS and a little JavaScript

## Project Structure

```
lendflow/
├── run.py            # Flask app: all routes
├── config.py         # database settings
├── schema.sql        # database and tables
├── requirements.txt
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── index.html        # dashboard
    ├── borrowers.html
    ├── loans.html
    ├── payments.html
    └── error.html
```

## Database

Three tables, created by `schema.sql`:

| Table | Purpose |
|-------|---------|
| `borrowers` | people who borrow money (name, phone, email) |
| `loans` | each loan (borrower, amount, monthly interest %, start and due date, status) |
| `payments` | each repayment made against a loan |

## Setup

1. Clone the repository
   ```
   git clone https://github.com/your-username/lendflow.git
   cd lendflow
   ```
2. Install the requirements
   ```
   pip install -r requirements.txt
   ```
3. Create the database and tables
   ```
   mysql -u root -p < schema.sql
   ```
4. Set your MySQL password, either with an environment variable
   ```
   export DB_PASSWORD=your_password        # Windows cmd: set DB_PASSWORD=your_password
   ```
   or by editing the default in `config.py` (do not commit your real password).
5. Run the app
   ```
   python run.py
   ```
6. Open http://127.0.0.1:5000 in your browser.

## How the return amount is calculated

Simple interest at a monthly rate:

```
return amount = amount + (amount x interest% / 100 x months)
months = days between start date and due date / 30
```

Example: 5,000 at 2% per month for 90 days gives 5,000 + 300 = 5,300.

## Future Improvements

- User login
- Export loans to CSV
- Email or SMS reminders for due dates
- Charts on the dashboard

## License

MIT