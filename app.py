import os
import time
import sqlite3
from flask import Flask, request, redirect, render_template_string

try:
    import pymysql
except ImportError:
    pymysql = None

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "123456")
DB_NAME = os.getenv("DB_NAME", "appdb")
SQLITE_PATH = os.getenv("SQLITE_PATH", "users.db")
_db_ready = False

def get_conn():
    if DB_HOST and pymysql is not None:
        return pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        ), "mysql"
    conn = sqlite3.connect(SQLITE_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn, "sqlite"

def ensure_db():
    global _db_ready
    if _db_ready:
        return
    last_err = None
    for _ in range(20):
        try:
            conn, engine = get_conn()
            cur = conn.cursor()
            if engine == "mysql":
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS `user` ("
                    "id INT AUTO_INCREMENT PRIMARY KEY, "
                    "name VARCHAR(100) NOT NULL)"
                )
                cur.execute("SELECT COUNT(*) AS cnt FROM `user`")
                if cur.fetchone()["cnt"] == 0:
                    cur.executemany(
                        "INSERT INTO `user` (name) VALUES (%s)",
                        [("Tran Manh Tuan",), ("Nguyen Van A",)],
                    )
            else:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS user ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "name TEXT NOT NULL)"
                )
                cur.execute("SELECT COUNT(*) AS cnt FROM user")
                if cur.fetchone()["cnt"] == 0:
                    cur.executemany(
                        "INSERT INTO user (name) VALUES (?)",
                        [("Tran Manh Tuan",), ("Nguyen Van A",)],
                    )
                conn.commit()
            cur.close()
            conn.close()
            _db_ready = True
            return
        except Exception as e:
            last_err = e
            time.sleep(2)
    raise last_err

HTML = """<!DOCTYPE html>
<html lang="vi">
<head><meta charset="UTF-8"><title>de03 - DH52302229</title></head>
<body style="font-family:Arial;margin:30px">
  <h1>Web CI/CD & Docker (de03)</h1>
  <p><b>Ho ten ca2:</b> Tran Manh Tuan | <b>Lop:</b> D23_TH07 | <b>MSSV:</b> DH52302229</p>
  <p><b>DB:</b> {{ engine }} | <b>Table:</b> user(id, name) | <b>Branch:</b> feature/add-users</p>
  <form method="post" action="/add" style="margin-bottom:15px">
    <input type="text" name="name" placeholder="Nhap ten user..." required>
    <button type="submit">Them user</button>
  </form>
  <table border="1" cellpadding="8" cellspacing="0">
    <tr><th>ID</th><th>Name</th></tr>
    {% for u in users %}
    <tr><td>{{ u['id'] }}</td><td>{{ u['name'] }}</td></tr>
    {% endfor %}
  </table>
</body>
</html>"""

@app.route("/")
def index():
    ensure_db()
    conn, engine = get_conn()
    cur = conn.cursor()
    tbl = "`user`" if engine == "mysql" else "user"
    cur.execute(f"SELECT id, name FROM {tbl} ORDER BY id")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(HTML, users=users, engine=engine.upper())

@app.route("/add", methods=["POST"])
def add_user():
    ensure_db()
    name = request.form.get("name", "").strip()
    if name:
        conn, engine = get_conn()
        cur = conn.cursor()
        if engine == "mysql":
            cur.execute("INSERT INTO `user` (name) VALUES (%s)", (name,))
        else:
            cur.execute("INSERT INTO user (name) VALUES (?)", (name,))
            conn.commit()
        cur.close()
        conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))