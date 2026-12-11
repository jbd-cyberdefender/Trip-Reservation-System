'''
Reservations: the /reserve page (form + seating chart), reservation code, saving to the database.
Registered in app.py with: app.register_blueprint(reservations_bp)

Seats are stored starting at 0 (see models.py / utils.INDEX_OFFSET):
users pick rows 1-12 and seats 1-4, so we subtract 1 before saving.
'''
from flask import Blueprint, render_template, request, redirect, url_for, flash

from models import db, Reservation
from utils import INDEX_OFFSET, ROWS, SEATS_PER_ROW, get_cost_matrix, build_seating_chart

reservations_bp = Blueprint("reservations", __name__)

TICKET_KEY = "INFOTC4320"   # matches the pattern of the e-tickets already in the database


def create_reservation_code(first_name):
    '''H. Interleave the first name with INFOTC4320.
    e.g. Alice -> AIlNiFcOeTC4320, Bob -> BIoNbFOTC4320'''
    code = []
    for i in range(max(len(first_name), len(TICKET_KEY))):
        if i < len(first_name):
            code.append(first_name[i])
        if i < len(TICKET_KEY):
            code.append(TICKET_KEY[i])
    return "".join(code)


@reservations_bp.route("/reserve", methods=["GET", "POST"])
def reserve():
    '''E/F/H/I. Reservation form, seating chart, reservation code, insert into the database.'''
    form = {}
    if request.method == "POST":
        form = request.form
        first = form.get("first_name", "").strip()
        last = form.get("last_name", "").strip()

        # Form values are 1-based (what users see). -1 means missing or not a number.
        row_raw = form.get("seat_row", "")
        col_raw = form.get("seat_column", "")
        row = int(row_raw) - 1 if row_raw.isdigit() else -1
        col = int(col_raw) - 1 if col_raw.isdigit() else -1
        db_row = row + INDEX_OFFSET     # how the database stores it
        db_col = col + INDEX_OFFSET

        errors = []
        if not first or not last:
            errors.append("Please enter your first and last name.")
        if not (0 <= row < ROWS and 0 <= col < SEATS_PER_ROW):
            errors.append(f"Please choose a row from 1-{ROWS} and a seat from 1-{SEATS_PER_ROW}.")
        elif Reservation.query.filter_by(seatRow=db_row, seatColumn=db_col).first():
            errors.append(f"Row {row + 1}, Seat {col + 1} is already taken. Please choose another seat.")

        if errors:
            for e in errors:
                flash(e, "error")
        else:
            code = create_reservation_code(first)
            reservation = Reservation()
            reservation.passengerName = f"{first} {last}"
            reservation.seatRow = db_row
            reservation.seatColumn = db_col
            reservation.eTicketNumber = code          # shows up in the admin list
            db.session.add(reservation)
            db.session.commit()
            flash(f"Congratulations {first}! Row {row + 1}, Seat {col + 1} is now reserved. "
                  f"Your reservation code is: {code}", "success")
            return redirect(url_for("reservations.reserve"))

    reservations = Reservation.query.all()
    return render_template(
        "reserve.html",
        chart=build_seating_chart(reservations),
        cost_matrix=get_cost_matrix(),
        rows=ROWS,
        seats=SEATS_PER_ROW,
        form=form,
    )
