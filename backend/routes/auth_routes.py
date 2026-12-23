import re

from flask import Blueprint, current_app, jsonify, request
from database.database import db
from models.applicant import Applicant
from models.officer import Officer
from utils.auth import issue_token
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint('auth_routes', __name__)

@auth_bp.route('/api/auth/applicant/register', methods=['POST'])
def register_applicant():
    data = request.get_json() or {}
    name = str(data.get('name', '')).strip()
    email = str(data.get('email', '')).strip().lower()
    phone = re.sub(r'\s+', '', str(data.get('phone_number', '')).strip())
    password = str(data.get('password', ''))

    if not name or len(name) > 255:
        return jsonify({"success": False, "message": "A valid full name is required."}), 400
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return jsonify({"success": False, "message": "A valid email address is required."}), 400
    if not re.match(r'^(\+91|91)?[6-9]\d{9}$', phone):
        return jsonify({"success": False, "message": "Please provide a valid Indian mobile number."}), 400
    if len(password) < 8:
        return jsonify({"success": False, "message": "Password must contain at least 8 characters."}), 400
    if Applicant.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "An account with this email already exists."}), 409

    applicant = Applicant(
        name=name,
        email=email,
        phone_number=phone,
        password_hash=generate_password_hash(password),
    )
    db.session.add(applicant)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Applicant registration successful.",
        "applicant": applicant.to_dict(),
        "token": issue_token(applicant.id, "APPLICANT"),
    }), 201

@auth_bp.route('/api/auth/applicant/login', methods=['POST'])
def login_applicant():
    data = request.get_json() or {}
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    applicant = Applicant.query.filter_by(email=email).first()

    # Make the local demo usable from a clean SQLite database. This path is
    # disabled in production through ALLOW_DEMO_AUTH.
    if (
        not applicant
        and current_app.config.get("ALLOW_DEMO_AUTH")
        and email == current_app.config.get("DEMO_APPLICANT_EMAIL")
        and password == current_app.config.get("DEMO_APPLICANT_PASSWORD")
    ):
        applicant = Applicant(
            name="Demo Applicant",
            email=email,
            phone_number="9876543210",
            password_hash=generate_password_hash(password),
        )
        db.session.add(applicant)
        db.session.commit()

    if not applicant or not check_password_hash(applicant.password_hash, password):
        return jsonify({"success": False, "message": "Invalid applicant email or password."}), 401

    return jsonify({
        "success": True,
        "applicant": applicant.to_dict(),
        "token": issue_token(applicant.id, "APPLICANT"),
    }), 200

@auth_bp.route('/api/auth/officer/login', methods=['POST'])
def login_officer():
    data = request.get_json() or {}
    officer_name = str(data.get('officer_name', '')).strip()
    officer_id = str(data.get('officer_id', '')).strip()
    district = str(data.get('district', '')).strip()
    taluk = str(data.get('taluk', '')).strip()
    password = str(data.get('password', ''))

    if not officer_id or not password:
        return jsonify({"success": False, "message": "Officer ID and password are required."}), 400

    officer = Officer.query.filter_by(officer_id=officer_id).first()
    if not officer:
        configured_password = current_app.config.get("DEFAULT_OFFICER_PASSWORD")
        demo_password = current_app.config.get("DEMO_OFFICER_PASSWORD")
        can_provision = (
            configured_password and password == configured_password
        ) or (
            current_app.config.get("ALLOW_DEMO_AUTH")
            and officer_id == current_app.config.get("DEFAULT_OFFICER_ID")
            and password == demo_password
        )
        if not can_provision:
            return jsonify({"success": False, "message": "Invalid officer credentials."}), 401

        officer = Officer(
            officer_id=officer_id,
            name=officer_name or "Verification Officer",
            email=f"{officer_id.lower()}@tn.gov.in",
            password_hash=generate_password_hash(password),
            designation="Verification Officer",
            department="Revenue & Disaster Management Dept",
            role="VERIFICATION_OFFICER",
            district=district or "Trichy",
            taluk=taluk or "Trichy",
        )
        db.session.add(officer)
        db.session.commit()

    if not check_password_hash(officer.password_hash, password):
        return jsonify({"success": False, "message": "Invalid officer credentials."}), 401

    if district:
        officer.district = district
    if taluk:
        officer.taluk = taluk
    db.session.commit()

    return jsonify({
        "success": True,
        "officer": officer.to_dict(),
        "token": issue_token(officer.id, "OFFICER"),
    }), 200
