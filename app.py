from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import date

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///moods.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)  # allow calls from your Flutter app (emulator)

class Mood(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(10), unique=True, nullable=False)  # YYYY-MM-DD
    rating = db.Column(db.Integer, nullable=False)
    note = db.Column(db.Text)

    def to_dict(self):
        return {"id": self.id, "date": self.date, "rating": self.rating, "note": self.note}

with app.app_context():
    db.create_all()

@app.get("/moods")
def list_moods():
    moods = Mood.query.order_by(Mood.date.desc()).all()
    return jsonify([m.to_dict() for m in moods])

@app.post("/moods")
def create_or_upsert_mood():
    data = request.get_json(force=True) or {}
    date_str = data.get("date") or date.today().isoformat()
    rating = int(data.get("rating", 3))
    note = data.get("note")

    m = Mood.query.filter_by(date=date_str).first()
    if m is None:
        m = Mood(date=date_str, rating=rating, note=note)
        db.session.add(m)
    else:
        m.rating = rating
        m.note = note
    db.session.commit()
    return jsonify(m.to_dict()), 201

@app.put("/moods/<int:mood_id>")
def update_mood(mood_id):
    m = Mood.query.get_or_404(mood_id)
    data = request.get_json(force=True) or {}
    if "date" in data:
        m.date = data["date"]
    if "rating" in data:
        m.rating = int(data["rating"])
    if "note" in data:
        m.note = data["note"]
    db.session.commit()
    return jsonify(m.to_dict())

@app.delete("/moods/<int:mood_id>")
def delete_mood(mood_id):
    m = Mood.query.get_or_404(mood_id)
    db.session.delete(m)
    db.session.commit()
    return "", 204

if __name__ == "__main__":
    app.run(debug=True)
