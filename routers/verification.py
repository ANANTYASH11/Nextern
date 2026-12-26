"""
Verification & Domain Intelligence Router for 'P24 RealCheck'
Handles instant risk checks, paste-and-scan inline phrase highlighting,
and network domain intelligence (lookalike spoofing, DNS, MX, SSL, WHOIS).
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from risk_engine import RiskEngine, DomainIntelligence, extract_domain, scan_text_spans
from routers.auth_tracker import get_current_user
import database

router = APIRouter(prefix="/api/check", tags=["Verification & Risk Engine"])


class CheckListingRequest(BaseModel):
    title: str = Field(..., min_length=2)
    company: str = Field(..., min_length=2)
    category: str = "Other"
    description: str = Field(..., min_length=5)
    contact_email: Optional[str] = ""
    website: Optional[str] = ""
    stipend: Optional[str] = "Unpaid"
    location: Optional[str] = "Remote"
    apply_via: Optional[str] = "Website"
    check_whois: Optional[bool] = False


class PasteScanRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Pasted WhatsApp/Telegram message or email")


class DomainIntelRequest(BaseModel):
    domain: str = Field(..., min_length=3, description="Website or email domain to inspect")


@router.post("", summary="Instant listing risk check and store result")
def check_listing_risk(payload: CheckListingRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Evaluates an opportunity posting in real-time, stores result, and returns score, label, and reasons."""
    try:
        res = RiskEngine.evaluate(
            title=payload.title,
            company=payload.company,
            category=payload.category,
            description=payload.description,
            contact_email=payload.contact_email or "",
            website=payload.website or "",
            stipend=payload.stipend or "Unpaid",
            location=payload.location or "Remote",
            apply_via=payload.apply_via or "Website",
            check_whois=payload.check_whois or False
        )
        uid = user["user_id"] if user else None
        dom = extract_domain(payload.website or payload.contact_email or "")
        saved = database.save_check_result(
            uid, payload.title, payload.company, dom, payload.description,
            res.get("risk_score", 0), res.get("risk_label", "Unknown"), res.get("reasons", [])
        )
        res["check_id"] = saved["id"]
        res["checked_at"] = saved["checked_at"]
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Risk check failed: {str(e)}")


@router.post("/paste-and-scan", summary="Paste-and-scan raw text for suspicious phrase spans")
def paste_and_scan(payload: PasteScanRequest, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """
    Scans pasted recruiter messages from WhatsApp, Telegram, or email and stores check result.
    """
    try:
        res = RiskEngine.scan_pasted_text(payload.text)
        uid = user["user_id"] if user else None
        dom = (res.get("domain_info") or {}).get("domain", "")
        saved = database.save_check_result(
            uid, "Pasted message check", "", dom, res.get("redacted_text", ""),
            res.get("risk_score", 0), res.get("verdict", "Could not verify"), res.get("reasons", [])
        )
        res["check_id"] = saved["id"]
        res["checked_at"] = saved["checked_at"]
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text scan failed: {str(e)}")


@router.get("/history", summary="Get saved check results for authenticated user")
def get_check_history(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return {"items": database.get_user_check_results(user["user_id"])}


@router.delete("/history/{check_id}", summary="Delete a saved check result")
def delete_check_history(check_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM check_results WHERE id = ? AND user_id = ?", (check_id, user["user_id"]))
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail="Check record not found.")
    return {"success": True, "deleted_id": check_id}


@router.post("/domain", summary="Domain Intelligence: Lookalike, DNS, SSL, and WHOIS")
def domain_intelligence(payload: DomainIntelRequest):
    """
    Conducts deep domain analysis:
    - Lookalike brand spoofing (Levenshtein distance against known tech firms)
    - DNS resolution check
    - SSL certificate check
    - WHOIS registration age
    """
    raw = payload.domain.strip().lower()
    clean_domain = extract_domain(raw) or raw

    lookalike = DomainIntelligence.check_lookalike(clean_domain)
    dns_res = DomainIntelligence.check_dns(clean_domain)
    ssl_res = DomainIntelligence.check_ssl(clean_domain)
    whois_res = DomainIntelligence.check_whois_age(clean_domain)

    # Compute domain trust score (0-100)
    risk_points = 0
    flags = []

    if lookalike:
        risk_points += 40
        flags.append(lookalike["reason"])

    if not dns_res.get("resolves"):
        risk_points += 30
        flags.append(f"Domain '{clean_domain}' does not resolve to any active IP address.")

    if not ssl_res.get("has_ssl"):
        risk_points += 15
        flags.append(f"No valid SSL certificate handshake found on {clean_domain}:443.")

    if whois_res.get("status") == "success" and whois_res.get("age_days") is not None:
        if whois_res["age_days"] < 180:
            risk_points += 25
            flags.append(f"Domain registered only {whois_res['age_days']} days ago ({whois_res.get('creation_date')}).")

    domain_score = max(0, min(100, 100 - risk_points))

    return {
        "domain": clean_domain,
        "trust_score": domain_score,
        "is_safe": domain_score >= 70,
        "is_lookalike": bool(lookalike),
        "mimicked_brand": lookalike.get("mimicked_brand") if lookalike else None,
        "distance": lookalike.get("distance") if lookalike else None,
        "lookalike": lookalike,
        "dns": dns_res,
        "ssl": ssl_res,
        "whois": whois_res,
        "flags": flags
    }


@router.get("/fake-interview-checklist", summary="Fake Interview Red-Flag Checklist")
def get_fake_interview_checklist():
    """Returns red-flag warning signs students should look for during interview processes."""
    return [
        {
            "id": 1,
            "category": "Communication Channel",
            "title": "Voice-Only Call on Telegram / WhatsApp",
            "severity": "High",
            "description": "Legitimate enterprise interviewers use Google Meet, Zoom, MS Teams, or in-person office visits. Conducting technical screening on Telegram or WhatsApp voice calls is a major scam indicator."
        },
        {
            "id": 2,
            "category": "Interviewer Identity",
            "title": "Interviewer Refuses Video or Professional Profile",
            "severity": "High",
            "description": "If the recruiter keeps their camera turned off, refuses to provide their corporate email, or has zero verifiable employment history on professional networks, terminate the process."
        },
        {
            "id": 3,
            "category": "Evaluation Rigor",
            "title": "Immediate On-the-Spot Offer Without Technical Questions",
            "severity": "High",
            "description": "If you receive an appointment letter after a 2-minute introductory chat or without writing a single line of code/test, the job is likely a fee extortion trap."
        },
        {
            "id": 4,
            "category": "Financial Demands",
            "title": "Demanding Seat Booking or Laptop Delivery Fees",
            "severity": "Critical",
            "description": "Never transfer money for 'laptop courier insurance', 'security badge fees', or 'mandatory software training kits'. Real companies ship hardware at zero cost."
        },
        {
            "id": 5,
            "category": "Documentation",
            "title": "Asking for Bank Account Passwords or Debit Card PINs",
            "severity": "Critical",
            "description": "HR only requires a bank IFSC code and account number for payroll deposits. They will NEVER ask for debit card details, UPI PINs, or OTPs."
        }
    ]
