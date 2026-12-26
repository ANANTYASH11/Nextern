"""
Authentication & Application Tracker Router for 'P24 RealCheck'
Handles JWT user authentication, roles (Student, Verified Senior, Moderator),
saved listings, and Kanban application tracking.
"""

from fastapi import APIRouter, HTTPException, Depends, Header, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from collections import defaultdict, deque
import os
import re
import time
import smtplib
from email.message import EmailMessage
import jwt
import datetime
import database

JWT_SECRET = os.environ.get("JWT_SECRET", "p24_realcheck_jwt_secret_2026")
JWT_ALGORITHM = "HS256"

AUTH_RATE_LIMIT = 10
AUTH_RATE_WINDOW = 60
_auth_rate_buckets: Dict[str, deque] = defaultdict(deque)

router = APIRouter(prefix="/api/auth", tags=["Authentication & User Accounts"])
tracker_router = APIRouter(prefix="/api/tracker", tags=["Application Tracker & Bookmarks"])


def _check_auth_rate_limit(request: Request, action: str) -> None:
    ip = request.client.host if request.client else "unknown"
    key = f"{action}:{ip}"
    now = time.time()
    bucket = _auth_rate_buckets[key]
    while bucket and now - bucket[0] > AUTH_RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= AUTH_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail=f"Too many attempts. Please wait {AUTH_RATE_WINDOW} seconds and try again."
        )
    bucket.append(now)


def _send_auth_email(to_email: str, subject: str, body_text: str) -> bool:
    """Sends real email via SMTP if configured; returns False if SMTP_HOST is unset."""
    smtp_host = os.environ.get("SMTP_HOST")
    if not smtp_host:
        return False
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER", "")
    smtp_pass = os.environ.get("SMTP_PASS", "")
    smtp_from = os.environ.get("SMTP_FROM", smtp_user or "no-reply@nextern.in")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = smtp_from
    msg["To"] = to_email
    msg.set_content(body_text)
    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as srv:
        srv.starttls()
        if smtp_user and smtp_pass:
            srv.login(smtp_user, smtp_pass)
        srv.send_message(msg)
    return True


class RegisterRequest(BaseModel):
    email: str
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2)
    role: str = "student"
    college_domain: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenVerifyRequest(BaseModel):
    token: str = Field(..., min_length=8)


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=8)
    new_password: str = Field(..., min_length=8)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    college_domain: Optional[str] = None
    course: Optional[str] = None
    skills: Optional[str] = None
    resume_url: Optional[str] = None
    notify_email: Optional[int] = None
    notify_deadlines: Optional[int] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)


class SeniorVerifyRequest(BaseModel):
    college_email: str
    verification_code: str


class ApplicationUpsertRequest(BaseModel):
    listing_id: int
    status: str
    notes: Optional[str] = ""
    applied_date: Optional[str] = ""


def create_token(user: Dict[str, Any]) -> str:
    payload = {
        "user_id": user["id"],
        "email": user["email"],
        "role": user["role"],
        "full_name": user["full_name"],
        "is_verified_senior": user["is_verified_senior"],
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[Dict[str, Any]]:
    if not authorization:
        return None
    try:
        parts = authorization.split(" ")
        token = parts[1] if len(parts) == 2 else parts[0]
        decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return decoded
    except Exception:
        return None


@router.post("/register")
def register_user(req: RegisterRequest, request: Request):
    """Registers a new student or recruiter account (admin cannot be chosen at sign-up)."""
    _check_auth_rate_limit(request, "register")
    clean_email = req.email.strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", clean_email):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")

    role_clean = (req.role or "student").strip().lower()
    if role_clean == "admin":
        raise HTTPException(status_code=403, detail="Admin role cannot be selected during sign-up.")
    if role_clean not in ("student", "recruiter"):
        raise HTTPException(status_code=400, detail="Role must be student or recruiter.")

    existing = database.get_db_connection()
    c = existing.cursor()
    c.execute("SELECT id FROM users WHERE LOWER(email) = LOWER(?)", (clean_email,))
    if c.fetchone():
        existing.close()
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    existing.close()

    user = database.create_user(
        email=clean_email,
        password=req.password,
        full_name=req.full_name,
        role=role_clean,
        college_domain=req.college_domain,
        is_verified_senior=0
    )
    verify_tok = database.create_auth_token(user["id"], "verify_email", ttl_minutes=60)
    email_sent = _send_auth_email(
        clean_email,
        "Verify your Nextern account",
        f"Your Nextern verification token is:\n\n{verify_tok}\n\nThis token expires in 60 minutes."
    )
    token = create_token(user)
    return {
        "token": token,
        "user": user,
        "verification_email_sent": email_sent,
        "message": "Account created. Check your email for the verification link/token." if email_sent else "Account created. SMTP_HOST is not configured on the server, so verification email could not be sent."
    }


@router.post("/login")
def login_user(req: LoginRequest, request: Request):
    """Authenticates user and returns JWT token."""
    _check_auth_rate_limit(request, "login")
    user = database.authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = create_token(user)
    return {"token": token, "user": user}


@router.post("/request-verification")
def request_email_verification(request: Request, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Sends an email verification token to the logged-in user."""
    _check_auth_rate_limit(request, "verify_req")
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    profile = database.get_user_by_id(user["user_id"])
    if not profile:
        raise HTTPException(status_code=404, detail="User not found.")
    if profile.get("email_verified"):
        return {"success": True, "already_verified": True}
    verify_tok = database.create_auth_token(profile["id"], "verify_email", ttl_minutes=60)
    sent = _send_auth_email(
        profile["email"],
        "Verify your Nextern email",
        f"Your Nextern verification token is:\n\n{verify_tok}\n\nExpires in 60 minutes."
    )
    if not sent:
        raise HTTPException(status_code=503, detail="Email delivery is not configured on the server (set SMTP_HOST, SMTP_USER, SMTP_PASS).")
    return {"success": True, "message": "Verification email sent."}


@router.post("/verify-email")
def verify_email_token(req: TokenVerifyRequest):
    """Consumes email verification token and marks user email as verified."""
    uid = database.consume_auth_token(req.token, "verify_email")
    if not uid:
        raise HTTPException(status_code=400, detail="Verification token is invalid or expired.")
    database.mark_email_verified(uid)
    updated = database.get_user_by_id(uid)
    return {"success": True, "user": updated, "token": create_token(updated)}


@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, request: Request):
    """Creates a single-use password reset token and emails it if SMTP is configured."""
    _check_auth_rate_limit(request, "forgot")
    clean_email = req.email.strip().lower()
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id, email FROM users WHERE LOWER(email) = LOWER(?)", (clean_email,))
    row = c.fetchone()
    conn.close()
    if row:
        reset_tok = database.create_auth_token(int(row["id"]), "reset_password", ttl_minutes=30)
        sent = _send_auth_email(
            row["email"],
            "Reset your Nextern password",
            f"Your Nextern password reset token is:\n\n{reset_tok}\n\nExpires in 30 minutes."
        )
        if not sent:
            raise HTTPException(status_code=503, detail="Password reset email could not be sent (SMTP_HOST is not configured on the server).")
    return {"success": True, "message": "If an account exists for that email, a reset token has been sent."}


@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest):
    """Consumes password reset token and updates password."""
    uid = database.consume_auth_token(req.token, "reset_password")
    if not uid:
        raise HTTPException(status_code=400, detail="Reset token is invalid or expired.")
    database.update_user_password(uid, req.new_password)
    return {"success": True, "message": "Password updated. You can now sign in with your new password."}


@router.get("/google")
def google_oauth_start():
    """Redirects to Google OAuth if configured; otherwise returns honest 503 setup notice."""
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    redirect_uri = os.environ.get("GOOGLE_REDIRECT_URI", "http://localhost:8000/api/auth/google/callback")
    if not client_id or not client_secret:
        raise HTTPException(
            status_code=503,
            detail="Continue with Google is not configured on the server (set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)."
        )
    url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={client_id}&redirect_uri={redirect_uri}&response_type=code&scope=openid%20email%20profile"
    )
    return RedirectResponse(url=url)


@router.get("/me")
def get_current_user_profile(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Returns profile of currently logged-in user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    profile = database.get_user_by_id(user["user_id"])
    if not profile:
        raise HTTPException(status_code=404, detail="User not found.")
    return profile


@router.patch("/profile")
def update_my_profile(req: ProfileUpdateRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Updates logged-in user's own profile and notification preferences."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    updated = database.update_user_profile(user["user_id"], req.model_dump())
    return {"success": True, "user": updated}


@router.post("/change-password")
def change_my_password(req: ChangePasswordRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Changes password for the logged-in user after verifying current password."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    profile = database.get_user_by_id(user["user_id"])
    if not profile or not database.authenticate_user(profile["email"], req.current_password):
        raise HTTPException(status_code=401, detail="Current password is incorrect.")
    database.update_user_password(user["user_id"], req.new_password)
    return {"success": True, "message": "Password changed successfully."}


@router.delete("/account")
def delete_my_account(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Permanently deletes the logged-in user's own account and personal data."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    ok = database.delete_user_account(user["user_id"])
    if not ok:
        raise HTTPException(status_code=404, detail="Account not found.")
    return {"success": True, "message": "Account deleted."}


@router.post("/verify-senior")
def verify_senior(req: SeniorVerifyRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Verifies student as a Verified Senior via college email domain and OTP."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")

    # Validate college domain (.edu, .ac.in, or university domains)
    domain = req.college_email.split("@")[-1].lower()
    if not (domain.endswith(".edu") or domain.endswith(".ac.in") or domain.endswith(".edu.in")):
        raise HTTPException(status_code=400, detail="Must be an official accredited college email address (.edu or .ac.in).")

    # Mock OTP validation (Accepts demo code 123456)
    if req.verification_code.strip() != "123456":
        raise HTTPException(status_code=400, detail="Invalid verification OTP. Enter '123456' for instant demo verification.")

    success = database.verify_senior_user(user["user_id"], req.college_email)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to verify senior account.")

    updated_user = database.get_user_by_id(user["user_id"])
    token = create_token(updated_user)
    return {"success": True, "token": token, "user": updated_user, "message": "Congratulations! You are now a Verified Senior."}


# -------------------------------------------------------------
# APPLICATION TRACKER & BOOKMARKS ROUTES
# -------------------------------------------------------------

@tracker_router.post("/save/{listing_id}")
def toggle_save(listing_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Toggles bookmark on a listing for authenticated user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required to save listings.")
    is_saved = database.toggle_save_listing(user["user_id"], listing_id)
    return {"listing_id": listing_id, "is_saved": is_saved}


@tracker_router.get("/saved")
def get_saved(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Returns all saved listing IDs for authenticated user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    saved_ids = database.get_user_saved_listings(user["user_id"])
    return {"saved_listing_ids": saved_ids}


@tracker_router.get("/applications")
def get_applications(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Returns all applications in Kanban board for authenticated user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return database.get_user_applications(user["user_id"])


@tracker_router.post("/applications")
def upsert_app(req: ApplicationUpsertRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Creates or moves an application on the Kanban board for authenticated user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return database.upsert_application(user["user_id"], req.listing_id, req.status, req.notes or "", req.applied_date or "")


@tracker_router.delete("/applications/{listing_id}")
def delete_app(listing_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Deletes an application from the tracker for authenticated user."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    deleted = database.delete_application(user["user_id"], listing_id)
    return {"success": deleted}
