from flask import Flask, render_template, request, redirect, flash
from datetime import date
import mysql.connector
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def get_db():
    return mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )


@app.route("/")
def home():
    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS c FROM borrowers")
    borrower_count = cur.fetchone()["c"]

    cur.execute(
        "SELECT loans.id, loans.amount, loans.status, loans.due_date, "
        "borrowers.name AS borrower_name, "
        "ROUND(loans.amount + loans.amount * loans.interest_rate / 100 "
        "* DATEDIFF(loans.due_date, loans.start_date) / 30, 2) AS return_amount, "
        "(SELECT COALESCE(SUM(amount), 0) FROM payments "
        " WHERE payments.loan_id = loans.id) AS paid "
        "FROM loans JOIN borrowers ON loans.borrower_id = borrowers.id"
    )
    loan_rows = cur.fetchall()
    db.close()

    total_lent = sum(l["amount"] for l in loan_rows)
    total_paid = sum(l["paid"] for l in loan_rows)
    active_loans = [l for l in loan_rows if l["status"] == "active"]
    outstanding = sum(l["return_amount"] - l["paid"] for l in active_loans)

    overdue = []
    for l in active_loans:
        balance = l["return_amount"] - l["paid"]
        if l["due_date"] < date.today() and balance > 0:
            l["balance"] = balance
            l["days_late"] = (date.today() - l["due_date"]).days
            overdue.append(l)

    return render_template(
        "index.html",
        borrower_count=borrower_count,
        active_count=len(active_loans),
        total_lent=total_lent,
        total_paid=total_paid,
        outstanding=outstanding,
        overdue=overdue,
    )


@app.route("/dbtest")
def dbtest():
    db = get_db()
    cur = db.cursor()
    cur.execute("SHOW TABLES")
    tables = [t[0] for t in cur.fetchall()]
    db.close()
    return "Connected! Tables: " + ", ".join(tables)

@app.route("/signup")
def signup():
    pass

@app.route("/signup")
def signup():
    pass

# ---------- Borrowers ----------

@app.route("/borrowers")
def borrowers():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM borrowers ORDER BY id DESC")
    rows = cur.fetchall()
    db.close()
    return render_template("borrowers.html", borrowers=rows)


@app.route("/borrowers/add", methods=["POST"])
def add_borrower():
    name = request.form["name"].strip()
    phone = request.form["phone"].strip()
    email = request.form["email"].strip()
    if not name:
        flash("Name is required.")
        return redirect("/borrowers")
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO borrowers (name, phone, email) VALUES (%s, %s, %s)",
        (name, phone, email),
    )
    db.commit()
    db.close()
    flash("Borrower added.")
    return redirect("/borrowers")


@app.route("/borrowers/delete/<int:id>", methods=["POST"])
def delete_borrower(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM borrowers WHERE id = %s", (id,))
    db.commit()
    db.close()
    flash("Borrower deleted.")
    return redirect("/borrowers")

@app.route("/loans")
def loans():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT id, name FROM borrowers ORDER BY name")
    borrowers = cur.fetchall()

    sql = (
        "SELECT loans.*, borrowers.name AS borrower_name, "
        "ROUND(loans.amount + loans.amount * loans.interest_rate / 100 "
        "* DATEDIFF(loans.due_date, loans.start_date) / 30, 2) AS return_amount, "
        "(SELECT COALESCE(SUM(amount), 0) FROM payments "
        " WHERE payments.loan_id = loans.id) AS paid "
        "FROM loans JOIN borrowers ON loans.borrower_id = borrowers.id "
        "WHERE borrowers.name LIKE %s"
    )
    params = ["%" + q + "%"]
    if status in ("active", "closed"):
        sql += " AND loans.status = %s"
        params.append(status)
    sql += " ORDER BY loans.id DESC"

    cur.execute(sql, params)
    rows = cur.fetchall()
    db.close()
    return render_template("loans.html", loans=rows, borrowers=borrowers,
                           q=q, status=status)


@app.route("/loans/add", methods=["POST"])
def add_loan():
    borrower_id = request.form["borrower_id"]
    amount = float(request.form["amount"])
    rate = float(request.form["interest_rate"] or 0)
    start_date = request.form["start_date"]
    due_date = request.form["due_date"]
    notes = request.form["notes"].strip()

    if amount <= 0:
        flash("Amount must be more than 0.")
        return redirect("/loans")
    if due_date < start_date:
        flash("Due date cannot be before the start date.")
        return redirect("/loans")

    db = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO loans (borrower_id, amount, interest_rate, start_date, due_date, notes) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (borrower_id, amount, rate, start_date, due_date, notes),
    )
    db.commit()
    db.close()
    flash("Loan added.")
    return redirect("/loans")


@app.route("/loans/close/<int:id>", methods=["POST"])
def close_loan(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE loans SET status = 'closed' WHERE id = %s", (id,))
    db.commit()
    db.close()
    flash("Loan marked as closed.")
    return redirect("/loans")


@app.route("/loans/delete/<int:id>", methods=["POST"])
def delete_loan(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM loans WHERE id = %s", (id,))
    db.commit()
    db.close()
    flash("Loan deleted.")
    return redirect("/loans")

@app.route("/loans/<int:loan_id>/payments")
def payments(loan_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "SELECT loans.*, borrowers.name AS borrower_name, "
        "ROUND(loans.amount + loans.amount * loans.interest_rate / 100 "
        "* DATEDIFF(loans.due_date, loans.start_date) / 30, 2) AS return_amount "
        "FROM loans JOIN borrowers ON loans.borrower_id = borrowers.id "
        "WHERE loans.id = %s",
        (loan_id,),
    )
    loan = cur.fetchone()
    if not loan:
        db.close()
        flash("Loan not found.")
        return redirect("/loans")

    cur.execute(
        "SELECT * FROM payments WHERE loan_id = %s ORDER BY payment_date DESC, id DESC",
        (loan_id,),
    )
    rows = cur.fetchall()
    db.close()

    paid = sum(p["amount"] for p in rows)
    balance = loan["return_amount"] - paid
    return render_template("payments.html", loan=loan, payments=rows,
                           paid=paid, balance=balance)


@app.route("/loans/<int:loan_id>/payments/add", methods=["POST"])
def add_payment(loan_id):
    amount = float(request.form["amount"])
    payment_date = request.form["payment_date"]
    if amount <= 0:
        flash("Payment must be more than 0.")
        return redirect(f"/loans/{loan_id}/payments")

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "INSERT INTO payments (loan_id, amount, payment_date) VALUES (%s, %s, %s)",
        (loan_id, amount, payment_date),
    )

    # close the loan automatically when it is fully paid
    cur.execute(
        "SELECT ROUND(amount + amount * interest_rate / 100 "
        "* DATEDIFF(due_date, start_date) / 30, 2) AS return_amount "
        "FROM loans WHERE id = %s",
        (loan_id,),
    )
    return_amount = cur.fetchone()["return_amount"]
    cur.execute(
        "SELECT COALESCE(SUM(amount), 0) AS paid FROM payments WHERE loan_id = %s",
        (loan_id,),
    )
    paid = cur.fetchone()["paid"]
    if paid >= return_amount:
        cur.execute("UPDATE loans SET status = 'closed' WHERE id = %s", (loan_id,))
        flash("Payment added. Loan fully paid and closed.")
    else:
        flash("Payment added.")

    db.commit()
    db.close()
    return redirect(f"/loans/{loan_id}/payments")


@app.route("/payments/delete/<int:id>", methods=["POST"])
def delete_payment(id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT loan_id FROM payments WHERE id = %s", (id,))
    row = cur.fetchone()
    if not row:
        db.close()
        return redirect("/loans")
    loan_id = row["loan_id"]
    cur.execute("DELETE FROM payments WHERE id = %s", (id,))
    db.commit()
    db.close()
    flash("Payment deleted.")
    return redirect(f"/loans/{loan_id}/payments")

@app.route("/loans/reopen/<int:id>", methods=["POST"])
def reopen_loan(id):
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE loans SET status = 'active' WHERE id = %s", (id,))
    db.commit()
    db.close()
    flash("Loan reopened.")
    return redirect("/loans")


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", message="Page not found."), 404


@app.errorhandler(mysql.connector.Error)
def database_error(e):
    return render_template(
        "error.html",
        message="Database error. Check that MySQL is running and config.py is correct.",
    ), 500

if __name__ == "__main__":
    app.run(debug=True)