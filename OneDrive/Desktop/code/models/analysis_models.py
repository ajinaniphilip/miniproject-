from database import db
from datetime import datetime

class ScreeningResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('child.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    likelihood_score = db.Column(db.Float, nullable=False) # 0.0 to 1.0
    label = db.Column(db.String(64), nullable=False) # "Higher Likelihood" or "Lower Likelihood"
    image_path = db.Column(db.String(256)) # Path to analyzed image
    notes = db.Column(db.Text)

class EmotionResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('child.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    emotion_label = db.Column(db.String(64), nullable=False)
    confidence = db.Column(db.Float)
    image_path = db.Column(db.String(256))
