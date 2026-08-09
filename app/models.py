from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Record(db.Model):
    __tablename__ = "records"

    id = db.Column(db.Integer, primary_key=True)

    artist = db.Column(db.String(255), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    year = db.Column(db.Integer)
    format = db.Column(db.String(50))
    genre = db.Column(db.String(120))
    style = db.Column(db.String(120))
    label = db.Column(db.String(120))
    catalog_number = db.Column(db.String(80))

    cover_url = db.Column(db.String(500))
    discogs_id = db.Column(db.String(50))
    tracklist = db.Column(db.Text)
    notes = db.Column(db.Text)

    status = db.Column(db.String(20), nullable=False, default="owned")  # "owned" | "wishlist"
    condition = db.Column(db.String(50))
    purchase_price = db.Column(db.Numeric(10, 2))
    purchase_date = db.Column(db.Date)

    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Record {self.artist} - {self.title} ({self.status})>"
