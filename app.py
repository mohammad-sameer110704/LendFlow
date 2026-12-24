from flask import Flask, render_template, request, redirect, flash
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
    return render_template("index.html")


@app.route("/dbtest")
def dbtest():
    db = get_db()
    cur = db.cursor()
    cur.execute("SHOW TABLES")
    tables = [t[0] for t in cur.fetchall()]
    db.close()
    return "Connected! Tables: " + ", ".join(tables)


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
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT id, name FROM borrowers ORDER BY name")
    borrowers = cur.fetchall()
    cur.execute(
        "SELECT loans.*, borrowers.name AS borrower_name, "
        "ROUND(loans.amount + loans.amount * loans.interest_rate / 100 "
        "* DATEDIFF(loans.due_date, loans.start_date) / 30, 2) AS return_amount, "
        "(SELECT COALESCE(SUM(amount), 0) FROM payments "
        " WHERE payments.loan_id = loans.id) AS paid "
        "FROM loans JOIN borrowers ON loans.borrower_id = borrowers.id "
        "ORDER BY loans.id DESC"
    )
    rows = cur.fetchall()
    db.close()
    return render_template("loans.html", loans=rows, borrowers=borrowers)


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

if __name__ == "__main__":
    app.run(debug=True)