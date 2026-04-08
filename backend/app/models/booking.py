from app import db
from datetime import datetime
import uuid

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # QR check-in fields
    checkin_token = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
        default=lambda: str(uuid.uuid4())
    )

    is_checked_in = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Booking User:{self.user_id} Event:{self.event_id}>"