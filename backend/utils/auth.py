from functools import wraps

from flask import current_app, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer


TOKEN_SALT = "landguard-api-token-v1"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def issue_token(subject_id, role):
    return _serializer().dumps({"subject_id": int(subject_id), "role": role})


def get_current_identity():
    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        return None

    token = authorization[7:].strip()
    if not token:
        return None

    try:
        return _serializer().loads(
            token, max_age=current_app.config["AUTH_TOKEN_MAX_AGE"]
        )
    except (BadSignature, SignatureExpired, TypeError, ValueError):
        return None


def require_auth(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            identity = get_current_identity()
            if not identity:
                return jsonify({"success": False, "message": "Authentication required."}), 401
            if roles and identity.get("role") not in roles:
                return jsonify({"success": False, "message": "You are not authorized for this action."}), 403
            request.landguard_identity = identity
            return view(*args, **kwargs)

        return wrapped

    return decorator


def can_access_application(application):
    identity = getattr(request, "landguard_identity", None) or get_current_identity()
    if not identity:
        return False
    if identity.get("role") == "OFFICER":
        return True
    return (
        identity.get("role") == "APPLICANT"
        and application.applicant_id == identity.get("subject_id")
    )
