from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, StudentProfile, CompanyProfile

auth_bp = Blueprint("auth", __name__)

# =========================
# STUDENT REGISTER
# =========================
@auth_bp.route("/register/student", methods=["POST"])
def register_student():
    data = request.json

    # simple check
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"msg": "Email already exists"}), 400

    user = User(
        name=data["name"],
        email=data["email"],
        password=generate_password_hash(data["password"]),
        role="student"
    )
    db.session.add(user)
    db.session.commit()

    profile = StudentProfile(
        user_id=user.id,
        department=data.get("department"),
        cgpa=data.get("cgpa"),
        resume=data.get("resume")
    )
    db.session.add(profile)
    db.session.commit()

    return jsonify({"msg": "Student registered successfully"})
