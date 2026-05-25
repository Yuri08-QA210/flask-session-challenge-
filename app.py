import os
from flask import Flask, request, session, render_template_string, redirect, url_for
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

SUPPORT_USER = os.getenv("SUPPORT_USER")
SUPPORT_PASS = os.getenv("SUPPORT_PASS")
ADMIN_OTP = os.getenv("ADMIN_OTP")

LOGIN_PAGE = '''
<div style="text-align: center; margin-top: 50px;">
    <h2>Challenge Login</h2>
    <form method="POST">
        Username: <input type="text" name="user"><br><br>
        Password: <input type="password" name="pass"><br><br>
        <input type="submit" value="Login">
    </form>
</div>
'''

OTP_PAGE = '''
<div style="text-align: center; margin-top: 50px;">
    <h3>Admin 2FA Verification</h3>
    <form method="POST" action="/verify-otp">
        Enter OTP: <input type="text" name="otp"><br><br>
        <input type="submit" value="Verify">
    </form>
</div>
'''

PANEL_PAGE = '''
<div style="text-align: center; margin-top: 50px;">
    <h3>Logged in as: {{ session.get("user") }}</h3>
    {% if session.get("is_admin") and session.get("otp_verified") %}
        <h1 style="color: green;">FLAG{y0ur_fl45k_s3ss10n_f0rg3ry_w4s_succ3ssful}</h1>
    {% elif session.get("user") == "support_staff" %}
        <p>Welcome to the Support Panel.</p>
        <p>System Logs: <a href="/view-log?file=app.log">View app.log</a></p>
    {% else %}
        <p style="color: red;">Access Denied: 2FA required for Admin.</p>
    {% endif %}
</div>
'''

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user")
        pwd = request.form.get("pass")
        
        if user == "admin" and pwd == "admin_secret_password_nobody_knows":
            session["user"] = "admin"
            session["is_admin"] = True
            session["otp_verified"] = False
            return redirect(url_for("otp"))
            
        elif user == SUPPORT_USER and pwd == SUPPORT_PASS:
            session["user"] = SUPPORT_USER
            session["is_admin"] = False
            session["otp_verified"] = False
            return redirect(url_for("panel"))
            
        return "Invalid username or password"
    return render_template_string(LOGIN_PAGE)

@app.route("/otp", methods=["GET"])
def otp():
    if not session.get("is_admin"):
        return redirect(url_for("login"))
    return render_template_string(OTP_PAGE)

@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    if not session.get("is_admin"):
        return redirect(url_for("login"))
    if request.form.get("otp") == ADMIN_OTP:
        session["otp_verified"] = True
        return redirect(url_for("panel"))
    return "Wrong OTP"

@app.route("/panel")
def panel():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template_string(PANEL_PAGE)

@app.route("/view-log")
def view_log():
    if session.get("user") != SUPPORT_USER:
        return "403 Forbidden", 403
        
    filename = request.args.get("file", "")
    if not filename:
        return "Missing file parameter", 400
        
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.normpath(os.path.join(base_dir, "logs", filename))
        
        with open(file_path, "r") as f:
            return f.read(), 200, {'Content-Type': 'text/plain; charset=utf-8'}
    except Exception:
        return "File not found", 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)