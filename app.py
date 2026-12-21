from flask import Flask, render_template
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


if __name__ == "__main__":
    app.run(debug=True)