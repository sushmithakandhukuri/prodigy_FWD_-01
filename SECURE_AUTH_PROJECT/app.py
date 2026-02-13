from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secure_secret_key_123"

# ================= DATABASE =================
def get_db():
    return sqlite3.connect("users.db")


# ---------- Users Table ----------
def create_user_table():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()


# ---------- Employees Table ----------
def create_employee_table():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            department TEXT,
            salary INTEGER
        )
    """)
    conn.commit()
    conn.close()


create_user_table()
create_employee_table()

# ================= AUTHENTICATION =================

# ---------- Register ----------
@app.route("/", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, password)
            )
            conn.commit()
        except:
            return "Email already exists"
        finally:
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("dashboard"))
        else:
            return "Invalid email or password"

    return render_template("login.html")


# ---------- Dashboard ----------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", name=session["username"])


# ---------- Logout ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ================= TASK-02: EMPLOYEE CRUD =================

# ---------- View Employees (READ) ----------
@app.route("/employees")
def employees():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees")
    employees = cur.fetchall()
    conn.close()

    return render_template("employees.html", employees=employees)


# ---------- Add Employee (CREATE) ----------
@app.route("/add-employee", methods=["GET", "POST"])
def add_employee():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO employees (name, email, department, salary) VALUES (?, ?, ?, ?)",
            (name, email, department, salary)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("employees"))

    return render_template("add_employee.html")


# ---------- Edit Employee (UPDATE) ----------
@app.route("/edit-employee/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        cur.execute(
            "UPDATE employees SET name=?, email=?, department=?, salary=? WHERE id=?",
            (name, email, department, salary, id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("employees"))

    cur.execute("SELECT * FROM employees WHERE id=?", (id,))
    employee = cur.fetchone()
    conn.close()

    return render_template("edit_employee.html", employee=employee)


# ---------- Delete Employee (DELETE) ----------
@app.route("/delete-employee/<int:id>")
def delete_employee(id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("employees"))


# ================= RUN APP =================
if __name__ == "__main__":
    app.run(debug=True)
