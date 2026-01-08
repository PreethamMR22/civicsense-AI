from flask import Flask, request, jsonify
from complaint_deduplicator.db.postgres import PostgresDB

app = Flask(__name__)

def get_db():
    return PostgresDB()

@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@app.route('/api/submit-complaint', methods=['POST'])
def submit_complaint():
    try:
        db = get_db()
        data = request.get_json()

        description = data.get("description")
        latitude = data.get("latitude")
        longitude = data.get("longitude")
        citizen_email = data.get("citizen_email")
        address = data.get("address", "Unknown location")

        if not all([description, latitude, longitude, citizen_email]):
            return {"error": "Missing required fields"}, 400

        citizen = db.get_citizen_by_email(citizen_email)

        if not citizen:
            citizen_id = db.create_citizen(
                name=citizen_email.split("@")[0].title(),
                email=citizen_email,
                contact=None,
                ward_no=None,
                address=None
            )
        else:
            citizen_id = citizen["citizen_id"]

        complaint_id = db.create_complaint(
            citizen_id=citizen_id,
            description=description,
            latitude=float(latitude),
            longitude=float(longitude),
            address=address,
            source="frontend"
        )

        return {
            "success": True,
            "complaint_id": complaint_id,
            "citizen_id": citizen_id
        }, 201

    except Exception as e:
        return {"success": False, "error": str(e)}, 500

if __name__ == "__main__":
    app.run(debug=True)
