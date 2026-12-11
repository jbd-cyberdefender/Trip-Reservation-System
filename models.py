'''
SQLAlchemy models for the Trip Reservation System.
They map to the tables in data/reservations.db (see data/schema.sql).

Attribute names match the database column names exactly:
    Reservation: id, passengerName, seatRow, seatColumn, eTicketNumber, created
    Admin:       username (primary key), password

IMPORTANT: seatRow and seatColumn are stored starting at 0.
    seatRow 0-11  -> rows 1-12 on screen (add 1 when displaying)
    seatColumn 0-3 -> seats 1-4 on screen (add 1 when displaying)
'''
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

db = SQLAlchemy()


class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    passengerName = db.Column(db.Text, nullable=False)
    seatRow = db.Column(db.Integer, nullable=False)       # 0-11
    seatColumn = db.Column(db.Integer, nullable=False)    # 0-3
    eTicketNumber = db.Column(db.Text, nullable=False)
    created = db.Column(db.DateTime, nullable=False, server_default=func.current_timestamp())

    def __repr__(self):
        return f"<Reservation {self.id} {self.passengerName} row={self.seatRow} col={self.seatColumn}>"


class Admin(db.Model):
    __tablename__ = "admins"

    username = db.Column(db.Text, primary_key=True)
    password = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f"<Admin {self.username}>"
