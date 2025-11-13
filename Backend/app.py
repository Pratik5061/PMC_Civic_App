from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # allows requests from your HTML file

# --- Database Config ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:meghaj@localhost:5432/pmc_civic_app'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Model ---
class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reporter = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    type = db.Column(db.String(100))
    desc = db.Column(db.Text)
    urgency = db.Column(db.String(20))
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    status = db.Column(db.String(20), default='Pending')
    time_taken = db.Column(db.String(50), default='—')
    ts = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'reporter': self.reporter,
            'phone': self.phone,
            'type': self.type,
            'desc': self.desc,
            'urgency': self.urgency,
            'lat': self.lat,
            'lng': self.lng,
            'status': self.status,
            'timeTaken': self.time_taken,
            'ts': self.ts.isoformat()
        }

# --- Create DB ---
with app.app_context():
    db.create_all()

# --- Routes ---
@app.route('/')
def home():
    return {"message": "PMC Civic Backend API is running"}

@app.route('/api/complaints', methods=['GET'])
def get_complaints():
    complaints = Complaint.query.order_by(Complaint.id.desc()).all()
    return jsonify([c.to_dict() for c in complaints])

@app.route('/api/complaints', methods=['POST'])
def create_complaint():
    data = request.get_json()
    c = Complaint(
        reporter=data.get('reporter'),
        phone=data.get('phone'),
        type=data.get('type'),
        desc=data.get('desc'),
        urgency=data.get('urgency'),
        lat=data.get('lat'),
        lng=data.get('lng')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201

@app.route('/api/complaints/<int:cid>', methods=['PATCH'])
def update_status(cid):
    c = Complaint.query.get_or_404(cid)
    c.status = 'Solved' if c.status == 'Pending' else 'Pending'
    db.session.commit()
    return jsonify(c.to_dict())

@app.route('/api/complaints/<int:cid>', methods=['DELETE'])
def delete_complaint(cid):
    c = Complaint.query.get_or_404(cid)
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message': 'Deleted'})

from sqlalchemy import text

@app.route('/testdb')
def testdb():
    try:
        db.session.execute(text('SELECT 1'))  # ✅ proper SQLAlchemy syntax
        return jsonify({'message': '✅ Flask successfully connected to PostgreSQL!'})
    except Exception as e:
        return jsonify({'error': str(e)})



if __name__ == '__main__':
    app.run(debug=True)
