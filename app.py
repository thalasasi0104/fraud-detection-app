from flask import Flask, render_template, request, redirect, session
import random
import csv

app = Flask(__name__)
app.secret_key = "supersecretkey"

transactions = []

# ================= HOME =================
@app.route("/")
def home():
    return redirect("/login")


# ================= USER LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "user" and password == "1234":
            session.clear()
            session["user_logged_in"] = True
            return redirect("/dashboard")
        else:
            return "Invalid User Credentials"

    return render_template("login.html")


# ================= USER DASHBOARD =================
@app.route("/dashboard")
def dashboard():

    if not session.get("user_logged_in"):
        return redirect("/login")

    return render_template("dashboard.html")


# ================= ADD TRANSACTION =================
@app.route("/add_transaction", methods=["POST"])
def add_transaction():

    if not session.get("user_logged_in"):
        return redirect("/login")

    amount = float(request.form.get("amount"))
    account_number = request.form.get("account_number")
    device = request.form.get("device")
    location = request.form.get("location")

    status = "Fraud" if amount > 50000 else "Safe"

    transactions.append({
        "amount": amount,
        "account_number": account_number,
        "device": device,
        "location": location,
        "status": status
    })

    return render_template("dashboard.html", result=status)


# ================= ADMIN LOGIN =================
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin123":

            session.clear()
            otp = str(random.randint(100000, 999999))
            session["admin_otp"] = otp

            return redirect("/admin_otp")

        else:
            return "Invalid Admin Credentials"

    return render_template("admin_login.html")


# ================= ADMIN OTP PAGE =================
@app.route("/admin_otp", methods=["GET", "POST"])
def admin_otp():

    if "admin_otp" not in session:
        return redirect("/admin_login")

    if request.method == "POST":

        entered_otp = request.form.get("otp")

        if entered_otp == session.get("admin_otp"):
            session.pop("admin_otp")
            session["admin_logged_in"] = True
            return redirect("/admin")
        else:
            return render_template("admin_otp.html",
                                   otp=session.get("admin_otp"),
                                   error="Wrong OTP")

    return render_template("admin_otp.html",
                           otp=session.get("admin_otp"))


# ================= ADMIN DASHBOARD =================
@app.route("/admin")
def admin():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    return render_template("admin_dashboard.html",
                           transactions=transactions)


# ================= CSV UPLOAD =================
@app.route("/upload_csv", methods=["POST"])
def upload_csv():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    file = request.files["file"]

    if file:
        stream = file.stream.read().decode("UTF8").splitlines()
        csv_reader = csv.DictReader(stream)

        for row in csv_reader:
            amount = float(row["amount"])
            status = "Fraud" if amount > 50000 else "Safe"

            transactions.append({
                "amount": amount,
                "account_number": row["account_number"],
                "device": row["device"],
                "location": row["location"],
                "status": status
            })

    return redirect("/admin")


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)