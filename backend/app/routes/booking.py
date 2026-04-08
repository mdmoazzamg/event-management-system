from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models.booking import Booking
from app.models.event import Event

booking_bp = Blueprint("booking", __name__)

# ---------------- BOOK EVENT ----------------
@booking_bp.route("/book/<int:event_id>", methods=["POST"])
@jwt_required()
def book_event(event_id):

    user_id = int(get_jwt_identity())

    # Find event
    event = Event.query.get(event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    # Capacity check
    total_bookings = Booking.query.filter_by(event_id=event_id).count()
    if total_bookings >= event.capacity:
        return jsonify({"error": "Event is full"}), 400

    # Duplicate booking check
    existing = Booking.query.filter_by(
        user_id=user_id,
        event_id=event_id
    ).first()

    if existing:
        return jsonify({"error": "Already booked this event"}), 400

    # Create booking
    new_booking = Booking(
        user_id=user_id,
        event_id=event_id
    )

    db.session.add(new_booking)
    db.session.commit()

    return jsonify({
        "message": "Event booked successfully",
        "event": event.title,
        "price": event.price,
        "qr_token": new_booking.checkin_token
    }), 201
# ---------------- MY BOOKINGS ----------------
@booking_bp.route("/my-bookings", methods=["GET"])
@jwt_required()
def my_bookings():

    user_id = int(get_jwt_identity())

    bookings = Booking.query.filter_by(user_id=user_id).all()

    output = []
    for booking in bookings:
        output.append({
            "booking_id": booking.id,
            "event_title": booking.event.title,
            "event_location": booking.event.location,
            "event_date": booking.event.date.strftime("%Y-%m-%d"),
            "price": booking.event.price
        })

    return jsonify(output)


# ---------------- ALL BOOKINGS (Admin Only) ----------------
@booking_bp.route("/all-bookings", methods=["GET"])
@jwt_required()
def all_bookings():

    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admins only!"}), 403

    bookings = Booking.query.all()

    output = []
    for booking in bookings:
        output.append({
            "booking_id": booking.id,
            "user_id": booking.user_id,
            "event_title": booking.event.title,
            "price": booking.event.price
        })

    return jsonify(output)


# ---------------- CANCEL BOOKING ----------------
@booking_bp.route("/cancel/<int:booking_id>", methods=["DELETE"])
@jwt_required()
def cancel_booking(booking_id):

    user_id = int(get_jwt_identity())
    claims = get_jwt()

    booking = Booking.query.get(booking_id)

    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    # Owner or Admin
    if booking.user_id != user_id and claims.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 403

    db.session.delete(booking)
    db.session.commit()

    return jsonify({
        "message": "Booking cancelled successfully",
        "event": booking.event.title
    }), 200

from flask import request

@booking_bp.route("/checkin", methods=["POST"])
def checkin():

    data = request.get_json()
    token = data.get("token")

    booking = Booking.query.filter_by(checkin_token=token).first()

    if not booking:
        return jsonify({"error": "Invalid QR Code"}), 404

    if booking.is_checked_in:
        return jsonify({"error": "QR already used"}), 400

    booking.is_checked_in = True
    db.session.commit()

    return jsonify({
    "message": "Event booked successfully",
    "qr_token": new_booking.checkin_token
}), 201