from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from app import db
from app.models.event import Event
from datetime import datetime
from app.models.booking import Booking


event_bp = Blueprint("event", __name__)

# ---------------- CREATE EVENT (Admin Only) ----------------
@event_bp.route("/events", methods=["POST"])
@jwt_required()
def create_event():

    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admins only!"}), 403

    data = request.get_json()

    new_event = Event(
        title=data.get("title"),
        description=data.get("description"),
        date=datetime.strptime(data.get("date"), "%Y-%m-%d").date(),
        location=data.get("location"),
        capacity=data.get("capacity"),
        price=data.get("price", 0.0)  # 🔥 IMPORTANT
    )

    db.session.add(new_event)
    db.session.commit()

    return jsonify({"message": "Event created successfully"}), 201

# ---------------- GET ALL EVENTS (Public) ----------------
@event_bp.route("/events", methods=["GET"])
def get_events():

    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 5, type=int)
    search = request.args.get("search", "", type=str)

    query = Event.query

    # Search
    if search:
        query = query.filter(
            (Event.title.ilike(f"%{search}%")) |
            (Event.location.ilike(f"%{search}%"))
        )

    pagination = query.paginate(page=page, per_page=limit, error_out=False)
    events = pagination.items

    output = []  # 🔥 FIX 1

    for event in events:  # 🔥 FIX 2
        output.append({
            "id": event.id,
            "title": event.title,
            "location": event.location,
            "date": event.date.strftime("%Y-%m-%d"),
            "capacity": event.capacity,
            "price": event.price
        })

    return jsonify({
        "page": page,
        "limit": limit,
        "total_records": pagination.total,
        "total_pages": pagination.pages,
        "events": output
    })
# ---------------- ADMIN DASHBOARD ----------------
@event_bp.route("/admin/dashboard", methods=["GET"])
@jwt_required()
def admin_dashboard():

    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admins only!"}), 403

    from app.models.user import User
    from app.models.booking import Booking

    total_users = User.query.count()
    total_events = Event.query.count()
    total_bookings = Booking.query.count()

    events = Event.query.all()

    total_remaining = 0
    total_revenue = 0
    most_popular_event = None
    top_earning_event = None

    max_bookings = 0
    max_revenue = 0

    revenue_breakdown = []

    for event in events:

        booking_count = len(event.bookings)
        revenue = booking_count * event.price

        remaining = max(event.capacity - booking_count, 0)

        total_remaining += remaining
        total_revenue += revenue

        # Most Popular Event
        if booking_count > max_bookings:
            max_bookings = booking_count
            most_popular_event = event.title

        # Top Earning Event
        if revenue > max_revenue:
            max_revenue = revenue
            top_earning_event = event.title

        revenue_breakdown.append({
            "event_id": event.id,
            "title": event.title,
            "bookings": booking_count,
            "revenue": revenue
        })

    return jsonify({
        "total_users": total_users,
        "total_events": total_events,
        "total_bookings": total_bookings,
        "total_remaining_seats": total_remaining,
        "total_revenue": total_revenue,
        "most_popular_event": most_popular_event,
        "top_earning_event": top_earning_event,
        "revenue_per_event": revenue_breakdown
    })
# ---------------- DELETE EVENT (Admin Only) ----------------
@event_bp.route("/events/<int:event_id>", methods=["DELETE"])
@jwt_required()
def delete_event(event_id):
    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admins only!"}), 403

    event = Event.query.get(event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    db.session.delete(event)
    db.session.commit()

    return jsonify({"message": "Event deleted successfully"})

# ---------------- EVENT AVAILABILITY ----------------
@event_bp.route("/events/<int:event_id>/availability", methods=["GET"])
def event_availability(event_id):
    event = Event.query.get(event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    total_bookings = Booking.query.filter_by(event_id=event_id).count()
    remaining = max(event.capacity - total_bookings, 0)

    return jsonify({
        "event_id": event.id,
        "title": event.title,
        "capacity": event.capacity,
        "booked": total_bookings,
        "remaining": remaining
    })