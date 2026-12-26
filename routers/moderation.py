"""
Moderation & Admin Router for 'P24 RealCheck' (Phase 5)
Handles:
  - Scam report queue (approve, reject, dismiss)
  - Senior review moderation queue
  - Listing ban / enforcement actions
  - Persistent moderation audit trail
  - Admin analytics (scams-over-time trend, top flagged domains)
  - Platform summary statistics
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import datetime
import database
from routers.auth_tracker import get_current_user

router = APIRouter(tags=["Moderation & Administration"])


class ModerationActionSchema(BaseModel):
    action: str = "approve"  # 'approve', 'reject', 'ban'
    note: Optional[str] = "Verified community alert"


@router.get("/api/reports", summary="List all scam reports for moderation")
def list_reports():
    """Fetches all scam reports across all listings for admin moderation."""
    return database.get_all_reports()


@router.get("/api/experiences", summary="List all senior reviews for moderation")
def list_experiences():
    """Fetches all senior reviews across all listings for moderation queue."""
    return database.get_all_experiences()


@router.delete("/api/reports/{report_id}", summary="Delete / dismiss scam report")
def delete_report_endpoint(report_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Deletes a scam report and recalculates listing risk score."""
    lid = database.delete_report(report_id)
    if lid is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    mod_name = user["full_name"] if user else "Admin Moderator"
    database.log_moderation_action(mod_name, "Dismiss Scam Report", "report", report_id, "Dismissed report as resolved")
    return {"success": True, "listing_id": lid, "message": f"Report {report_id} dismissed"}


@router.delete("/api/experiences/{experience_id}", summary="Delete senior review")
def delete_experience_endpoint(experience_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Deletes an experience review and updates the listing's risk score."""
    lid = database.delete_experience(experience_id)
    if lid is None:
        raise HTTPException(status_code=404, detail=f"Experience {experience_id} not found")
    mod_name = user["full_name"] if user else "Admin Moderator"
    database.log_moderation_action(mod_name, "Delete Review", "review", experience_id, "Deleted review from queue")
    return {"success": True, "listing_id": lid, "message": f"Experience {experience_id} deleted"}


@router.post("/api/reports/{report_id}/approve", summary="Approve scam report")
def approve_scam_report(report_id: int, payload: ModerationActionSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Approves scam report, marks verified status, and logs audit action."""
    lid = database.update_report_status(report_id, "approved")
    if lid is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    mod_name = user["full_name"] if user else "Admin Moderator"
    database.log_moderation_action(mod_name, "Approve Scam Report", "report", report_id, payload.note or "Verified scam report")
    return {"success": True, "report_id": report_id, "status": "approved", "listing_id": lid}


@router.post("/api/reports/{report_id}/reject", summary="Reject scam report")
def reject_scam_report(report_id: int, payload: ModerationActionSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Rejects malicious or duplicate report and discounts score penalty."""
    lid = database.update_report_status(report_id, "rejected")
    if lid is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    mod_name = user["full_name"] if user else "Admin Moderator"
    database.log_moderation_action(mod_name, "Reject Scam Report", "report", report_id, payload.note or "Spam/invalid report rejected")
    return {"success": True, "report_id": report_id, "status": "rejected", "listing_id": lid}


@router.post("/api/listings/{listing_id}/ban", summary="Ban scam listing")
def ban_listing(listing_id: int, payload: ModerationActionSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Bans and removes listing completely from platform."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail=f"Listing {listing_id} not found")
    deleted = database.delete_listing(listing_id)
    mod_name = user["full_name"] if user else "Admin Moderator"
    database.log_moderation_action(mod_name, "Ban Scam Listing", "listing", listing_id, f"Banned '{listing['title']}' at '{listing['company']}'. Reason: {payload.note}")
    return {"success": True, "message": f"Listing {listing_id} permanently banned from platform"}


@router.get("/api/moderation/audit-log", summary="Get moderation audit trail")
def get_audit_trail():
    """Returns persistent audit log of all moderator enforcement actions."""
    return database.get_moderation_audit_log()


@router.get("/api/moderation/analytics", summary="Get admin fraud analytics")
def get_moderation_analytics():
    """Calculates scams-over-time trend, top flagged domains, and risk breakdown."""
    conn = database.get_db_connection()
    c = conn.cursor()

    # 1. Scams Reported Over Time (Last 7 days)
    today = datetime.date.today()
    scams_trend = []
    for i in range(6, -1, -1):
        day = today - datetime.timedelta(days=i)
        day_str = day.isoformat()
        c.execute("SELECT COUNT(*) FROM reports WHERE created_at LIKE ?", (f"{day_str}%",))
        count = c.fetchone()[0]
        scams_trend.append({"date": day.strftime("%b %d"), "scams": count})

    # 2. Top Flagged Domains
    c.execute("""
        SELECT website, contact_email, COUNT(*) as flags_count
        FROM listings
        WHERE risk_score >= 60
        GROUP BY website
        ORDER BY flags_count DESC
        LIMIT 6
    """)
    top_domains = []
    for r in c.fetchall():
        w = r["website"] or r["contact_email"] or "unknown"
        clean = w.replace("https://", "").replace("http://", "").split("/")[0]
        top_domains.append({"domain": clean, "flags": r["flags_count"]})

    # 3. Risk Tier Distribution
    c.execute("SELECT risk_label, COUNT(*) FROM listings GROUP BY risk_label")
    dist = {r[0]: r[1] for r in c.fetchall()}

    conn.close()

    return {
        "scams_trend": scams_trend,
        "top_flagged_domains": top_domains,
        "risk_distribution": dist
    }


@router.get("/api/stats", summary="Platform summary statistics")
def get_stats():
    """Returns platform overview metrics for dashboard counter cards."""
    conn = database.get_db_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM listings;")
    total_listings = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM listings WHERE is_expired = 0;")
    active_listings = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM listings WHERE is_expired = 1;")
    expired_listings = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM listings WHERE risk_label = 'Likely Genuine';")
    genuine_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM listings WHERE risk_label = 'Needs Caution';")
    caution_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM listings WHERE risk_label = 'High Risk';")
    high_risk_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM experiences;")
    total_reviews = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM reports;")
    total_reports = c.fetchone()[0]

    conn.close()

    return {
        "total_listings": total_listings,
        "active_listings": active_listings,
        "expired_listings": expired_listings,
        "genuine_count": genuine_count,
        "caution_count": caution_count,
        "high_risk_count": high_risk_count,
        "total_reviews": total_reviews,
        "total_reports": total_reports
    }
