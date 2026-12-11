'''
Trip Reservation System - main Flask app.

Run locally:   python3 app.py           (http://localhost:5001)
Run in Docker: docker compose up --build

Each feature lives in its own Blueprint file and is registered below,
so nobody has to edit the same routes in this file.
'''
import os

from flask import Flask, render_template

from models import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "data", "reservations.db"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")   # needed for admin login sessions
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"         # absolute path, so it never lands in instance/
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

if not os.path.exists(DB_PATH):
    raise FileNotFoundError(f"Database not found at {DB_PATH}. Put reservations.db in the data/ folder.")

db.init_app(app)


# ---- Blueprints -------------------------------------------------------------
# Admin portal (admin.py): /admin/login, /admin, /admin/delete/<id>, /admin/logout
try:
    from admin import admin_bp
    app.register_blueprint(admin_bp)
except ModuleNotFoundError as e:
    if e.name != "admin":      # a real error inside admin.py should still show up
        raise
    print("admin.py not found yet - admin portal pages are disabled until it is merged.")

# Reservations (reservations.py): should provide the /reserve page
try:
    from reservations import reservations_bp
    app.register_blueprint(reservations_bp)
except ModuleNotFoundError as e:
    if e.name != "reservations":
        raise
    print("reservations.py not found yet - the /reserve page is disabled until it is merged.")


# ---- Main menu ----------------------------------------------------------------
@app.route("/")
def index():
    '''B. Main menu: reserve a seat or log in as an administrator.'''
    return render_template("index.html")


@app.errorhandler(404)
def not_found(e):
    return render_template("message.html", title="Page not found",
                           message="That page doesn't exist."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("message.html", title="Something went wrong",
                           message="Please try again."), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))  # 5001 avoids macOS AirPlay on port 5000
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
