"""
PaySlip Portal - IDOR CTF Challenge
------------------------------------
An intentionally vulnerable Flask application for teaching
Insecure Direct Object Reference (IDOR) exploitation.

DO NOT deploy this application in a production environment.
It is designed for educational / CTF purposes only.
"""

import os

from flask import Flask, request, redirect, session, render_template, url_for

app = Flask(__name__)
# In a real deployment, set SECRET_KEY as an environment variable instead
# of hardcoding it. Falling back to a default here for local dev only.
app.secret_key = os.environ.get("SECRET_KEY", "super-secret-key-change-me")

# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------

users = {
    1: {"username": "jdoe",       "password": "pass123",       "role": "employee",  "payslip_id": 101},
    2: {"username": "asmith",     "password": "pass456",       "role": "employee",  "payslip_id": 102},
    3: {"username": "bwong",      "password": "pass789",       "role": "employee",  "payslip_id": 103},
    9: {"username": "cfo_wilson", "password": "S3cur3P@ss!",   "role": "executive", "payslip_id": 109},
}

# quick lookup: username -> user_id
username_to_id = {u["username"]: uid for uid, u in users.items()}

payslips = {
    101: {"owner_id": 1, "name": "John Doe",       "position": "Support Analyst",   "salary": "$52,000",  "flag": None},
    102: {"owner_id": 2, "name": "Alice Smith",    "position": "Marketing Coord.",  "salary": "$54,000",  "flag": None},
    103: {"owner_id": 3, "name": "Brian Wong",     "position": "Jr. Developer",     "salary": "$58,500",  "flag": None},
    109: {"owner_id": 9, "name": "R. Wilson",      "position": "Chief Financial Officer",
          "salary": "$310,000", "flag": "CTF{1d0r_5al4ry_l34k_2024}"},
}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        uid = username_to_id.get(username)
        if uid is not None and users[uid]["password"] == password:
            session["user_id"] = uid
            return redirect(url_for("dashboard"))
        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = users[session["user_id"]]
    return render_template("dashboard.html", user=user)


@app.route("/payslip/<int:payslip_id>")
def view_payslip(payslip_id):
    """
    VULNERABLE ENDPOINT
    --------------------
    This route checks that the user is *authenticated* but never
    verifies that the requested payslip actually *belongs* to the
    logged-in user. Any authenticated employee can view any other
    employee's (or executive's) payslip by simply changing the
    numeric ID in the URL.

    This is a textbook Insecure Direct Object Reference (IDOR).
    """
    if "user_id" not in session:
        return redirect(url_for("login"))

    payslip = payslips.get(payslip_id)
    if not payslip:
        return render_template("error.html", message="Payslip not found."), 404

    # --- THE BUG ---
    # No check here that payslip["owner_id"] == session["user_id"]!
    # A correct implementation would look like:
    #
    #   if payslip["owner_id"] != session["user_id"]:
    #       return render_template("error.html", message="Forbidden"), 403
    #
    # -----------------

    return render_template("payslip.html", data=payslip, payslip_id=payslip_id)


if __name__ == "__main__":
    # debug=True is convenient locally but must NEVER be enabled on a
    # publicly reachable instance -- it exposes the Werkzeug interactive
    # debugger, which allows remote code execution.
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode, host="0.0.0.0", port=5000)
