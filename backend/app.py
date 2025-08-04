from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

USERS = [
    {"id": 1, "username": "faidahyouthmovementofficial00001", "email": "admin@faidah.org", "password": "adminpass", "is_admin": True, "name": "Admin"},
    {"id": 2, "username": "faidahyouthmovementofficial00002", "email": "user@faidah.org", "password": "userpass", "is_admin": False, "name": "Test User"}
]

@app.route('/api/login/', methods=['POST'])
def login():
    data = request.json
    username, password = data.get('username'), data.get('password')
    for user in USERS:
        if user['username'] == username and user['password'] == password:
            return jsonify({k: user[k] for k in ('id', 'username', 'is_admin', 'name', 'email')})
    return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/signup/', methods=['POST'])
def signup():
    data = request.json
    name, email, password = data['name'], data['email'], data['password']
    username = f"faidahyouthmovementofficial{str(len(USERS)+1).zfill(5)}"
    if any(u['email'] == email for u in USERS):
        return jsonify({"error": "Email exists"}), 409
    USERS.append({"id": len(USERS)+1, "username": username, "email": email, "password": password, "is_admin": False, "name": name})
    return jsonify({"success": True, "username": username})

@app.route('/api/forgot-password/', methods=['POST'])
def forgot_password():
    data = request.json
    email = data.get('email')
    if not any(u['email'] == email for u in USERS):
        return jsonify({"error": "Not found"}), 404
    # In production, send an email!
    return jsonify({"success": True})

# TODO: Add events, lectures, notifications, messages, videos CRUD here

if __name__ == "__main__":
    app.run(port=8000, debug=True)
