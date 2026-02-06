from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_jwt_extended import (
    JWTManager,
    create_access_token
)

# --------------------
# App setup
# --------------------
app = Flask(__name__)
CORS(app)

app.config["SECRET_KEY"] = "placement-secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///placement.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-key"  # change later
jwt = JWTManager(app)

db = SQLAlchemy(app)



# =====================
# MODELS
# =====================


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

    # admin / student / company
    role = db.Column(db.String(20), nullable=False)

    # company approval
    is_approved = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student_profile = db.relationship(
        "StudentProfile", back_populates="user",
    )
    
    company_profile = db.relationship(
        "CompanyProfile", back_populates="user", 
    )


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    department = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    resume = db.Column(db.String(200))

    user = db.relationship("User", back_populates="student_profile")
    applications = db.relationship("Application", back_populates="student")


class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    company_name = db.Column(db.String(150))
    industry = db.Column(db.String(100))
    website = db.Column(db.String(150))

    description = db.Column(db.Text)
    location = db.Column(db.String(100))
    company_size = db.Column(db.String(50))

    user = db.relationship("User", back_populates="company_profile")
    jobs = db.relationship("Job", back_populates="company")


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company_profiles.id"))

    title = db.Column(db.String(150))
    skills = db.Column(db.String(200))
    salary = db.Column(db.String(50))

    is_approved = db.Column(db.Boolean, default=False)
    is_closed = db.Column(db.Boolean, default=False)  # 👈 add this

    company = db.relationship("CompanyProfile", back_populates="jobs")
    applications = db.relationship("Application", back_populates="job")


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"))
    student_id = db.Column(db.Integer, db.ForeignKey("student_profiles.id"))

    status = db.Column(db.String(50), default="Applied")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

    job = db.relationship("Job", back_populates="applications")
    student = db.relationship("StudentProfile", back_populates="applications")


# =====================
# ROUTES
# # =====================



# -------- Company Register --------
@app.route("/api/register/company", methods=["POST"])
def register_company():
    data = request.json

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"msg": "Email already exists"}), 400

    user = User(
        name=data["company_name"],
        email=data["email"],
        password=generate_password_hash(data["password"]),
        role="company",
        is_approved=False
    )
    db.session.add(user)
    db.session.commit()

    company = CompanyProfile(
        user_id=user.id,
        company_name=data["company_name"],
        website=data.get("website")
    )
    db.session.add(company)
    db.session.commit()

    return jsonify({"msg": "Company registered, waiting for approval"})






# -------- Login (all roles) --------


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    print('login api hit')

    user = User.query.filter_by(email=data["email"]).first()

    if not user:
        print('userno toufn')
        return {"msg": "user not found"}, 404

    if not check_password_hash(user.password, data["password"]):
        return {"msg": "wrong password"}, 401

    if user.role == "company" and not user.is_approved:
        return {"msg": "company not approved"}, 403

    token = create_access_token(
        identity={
            "id": user.id,
            "role": user.role
        }
    )

    return {
        "token": token,
        "role": user.role
    }


@app.route("/api/company/dashboard", methods=["GET"])
@jwt_required()
def company_dashboard():
    identity = get_jwt_identity()   # {'id': X, 'role': 'company'}

    if identity["role"] != "company":
        return {"msg": "not allowed"}, 403

    user = User.query.get(identity["id"])
    company = CompanyProfile.query.filter_by(user_id=user.id).first()

    return {
        "msg": "company dashboard",
        "company_name": company.company_name,
        "email": user.email
    }


@app.route("/api/student/dashboard", methods=["GET"])
@jwt_required()
def student_dashboard():
    identity = get_jwt_identity()

    if identity["role"] != "student":
        return {"msg": "not allowed"}, 403

    user = User.query.get(identity["id"])
    student = StudentProfile.query.filter_by(user_id=user.id).first()

    return {
        "msg": "student dashboard",
        "name": user.name,
        "cgpa": student.cgpa if student else None
    }


@app.route("/api/admin/dashboard", methods=["GET"])
@jwt_required()
def admin_dashboard():
    identity = get_jwt_identity()

    if identity["role"] != "Admin":
        return {"msg": "admin only"}, 403

    return {
        "msg": "admin dashboard",
        "total_users": User.query.count(),
        "companies": User.query.filter_by(role="company").count(),
        "students": User.query.filter_by(role="student").count()
    }


@app.route("/register", methods=["POST"])
def registration():

    data = request.json

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")   # student / company

    # basic validation
    if not all([name, email, password, role]):
        return jsonify({"msg": "Missing fields"}), 400

    # block admin registration
    if role == "admin":
        return jsonify({"msg": "Admin cannot be registered"}), 403

    # duplicate email check
    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "Email already exists"}), 400

    user = User(
        name=name,
        email=email,
        password=generate_password_hash(password),
        role=role,
        is_approved=False if role == "company" else True
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "msg": "Registration successful",
        "user_id": user.id,
        "role": user.role
    }), 201



def init_db():
    db.create_all()

    admin = User.query.filter_by(role="admin").first()
    if not admin:
        admin = User(
            name="Admin",
            email="admin@college.com",
            password=generate_password_hash("admin123"),
            role="admin",
            is_approved=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin created")


# =====================
# RUN
# =====================
if __name__ == "__main__":
    with app.app_context():
        init_db()

    app.run(debug=True)
