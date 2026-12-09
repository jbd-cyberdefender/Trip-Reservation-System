'''
Admin portal: login, dashboard (seating chart, total sales, reservations), delete, logout.
Registered in app.py with: app.register_blueprint(admin_bp)
'''
from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from models import db, Admin, Reservation   # rename if Dami's models use different names
from utils import build_seating_chart, calculate_total_sales

admin_bp = Blueprint("admin", __name__)


def login_required(view):
    """Send anyone who isn't logged in back to the login page."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "admin" not in session:
            flash("Please log in first.")
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapper


@admin_bp.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please enter both a username and a password.")
            return render_template("admin_login.html")

        admin = Admin.query.filter_by(username=username, password=password).first()
        if admin:
            session["admin"] = admin.username
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.")
    return render_template("admin_login.html")


@admin_bp.route("/admin")
@login_required
def dashboard():
    reservations = Reservation.query.order_by(Reservation.seatRow, Reservation.seatColumn).all()
    return render_template(
        "admin.html",
        chart=build_seating_chart(reservations),
        total_sales=calculate_total_sales(reservations),
        reservations=reservations,
    )


@admin_bp.route("/admin/delete/<int:res_id>", methods=["POST"])
@login_required
def delete_reservation(res_id):
    reservation = db.get_or_404(Reservation, res_id)
    db.session.delete(reservation)
    db.session.commit()
    flash(f"Deleted reservation for {reservation.passengerName}.")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/admin/logout")
def logout():
    session.pop("admin", None)
    flash("You have been logged out.")
    return redirect("/")
