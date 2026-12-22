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


if __name__ == "__main__":
    app.run(debug=True)