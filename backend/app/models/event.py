from app import db

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.Date, nullable=False)
    location = db.Column(db.String(100), nullable=False)

    capacity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, default=0.0)  # 🔥 MUST EXIST

    bookings = db.relationship("Booking", backref="event", lazy=True)