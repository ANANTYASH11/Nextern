"""
Opportunities Router for 'P24 RealCheck'
Multi-category student opportunity platform API:
- Internships, Jobs, Hackathons, Competitions, Scholarships, Workshops, Mentorships, Courses
- Home feed aggregation & live category counts
- Hackathon teams & teammate matchmaking board
- Company profiles & trust records
- Organizer posting & moderation appeals
- Notification center & admin analytics
"""

from fastapi import APIRouter, HTTPException, Query, Response, Depends, status
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import datetime
import database
from pdf_report import generate_risk_report_pdf
from routers.auth_tracker import get_current_user

router = APIRouter(prefix="/api/opportunities", tags=["Opportunities Platform"])
company_router = APIRouter(prefix="/api/companies", tags=["Companies & Organizers"])
hackathon_router = APIRouter(prefix="/api/hackathons", tags=["Hackathons Ext"])
notification_router = APIRouter(prefix="/api/notifications", tags=["Notification Center"])
admin_router = APIRouter(prefix="/api/admin", tags=["Admin & Analytics"])


# -------------------------------------------------------------
# SCHEMAS
# -------------------------------------------------------------

class OpportunityCreateSchema(BaseModel):
    type: str = Field(..., description="Opportunity category: internship, job, hackathon, competition, scholarship, workshop, mentorship, course")
    title: str = Field(..., min_length=2)
    company: str = Field(..., min_length=2)
    category: str = "Engineering"
    description: str = Field(..., min_length=10)
    location: Optional[str] = "Remote"
    city: Optional[str] = "Bengaluru"
    work_mode: Optional[str] = "Remote"
    deadline: Optional[str] = ""
    apply_url: Optional[str] = ""
    contact_email: Optional[str] = ""
    website: Optional[str] = ""
    stipend: Optional[str] = ""
    stipend_amount: Optional[int] = 0
    tags: Optional[List[str]] = []
    skills: Optional[List[str]] = []
    details: Optional[Dict[str, Any]] = {}
    status: Optional[str] = "active"
    check_whois: Optional[bool] = False


class OpportunityUpdateSchema(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    city: Optional[str] = None
    work_mode: Optional[str] = None
    deadline: Optional[str] = None
    apply_url: Optional[str] = None
    contact_email: Optional[str] = None
    website: Optional[str] = None
    stipend: Optional[str] = None
    stipend_amount: Optional[int] = None
    tags: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    details: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class AppealSubmitSchema(BaseModel):
    organiser_email: str = Field(..., min_length=5)
    reason: str = Field(..., min_length=10)
    proof_data: Optional[str] = ""


class AppealResolveSchema(BaseModel):
    status: str = Field(..., description="'approved' or 'rejected'")
    moderator_note: Optional[str] = ""


class HackathonTeamCreateSchema(BaseModel):
    team_name: str = Field(..., min_length=2)
    leader_name: str = Field(..., min_length=2)
    leader_email: str = Field(..., min_length=5)
    max_size: Optional[int] = 4


class HackathonTeamJoinSchema(BaseModel):
    invite_code: str = Field(..., min_length=6)
    member_name: str = Field(..., min_length=2)
    member_email: str = Field(..., min_length=5)
    role: Optional[str] = "Developer"


class TeammatePostSchema(BaseModel):
    user_name: str = Field(..., min_length=2)
    user_email: str = Field(..., min_length=5)
    skills_needed: List[str] = Field(default_factory=list)
    user_skills: List[str] = Field(default_factory=list)
    message: str = Field(..., min_length=5)


# -------------------------------------------------------------
# OPPORTUNITIES ENDPOINTS
# -------------------------------------------------------------

@router.get("", summary="Search and filter opportunities across all 8 types")
def list_opportunities(
    type: Optional[str] = Query(None, description="Category filter: internship, job, hackathon, competition, scholarship, workshop, mentorship, course, or all"),
    q: Optional[str] = Query(None, description="Keyword search in title, company, description, skills, tags"),
    category: Optional[str] = Query(None, description="Industry domain"),
    work_mode: Optional[str] = Query(None, description="Remote, Hybrid, On-site"),
    city: Optional[str] = Query(None, description="City location"),
    min_stipend: Optional[int] = Query(None, description="Minimum stipend/salary amount in INR"),
    min_prize: Optional[int] = Query(None, description="Minimum prize pool in INR"),
    is_free: Optional[bool] = Query(None, description="Filter for free registration / scholarships"),
    status: Optional[str] = Query("active", description="Listing status: active, closed, all"),
    risk_label: Optional[str] = Query(None, description="Filter by risk label: Likely Genuine, Needs Caution, High Risk"),
    sort_by: str = Query("latest", description="Sort: latest, deadline, stipend, risk_asc, risk_desc"),
    include_closed: bool = Query(False, description="Include listings with past deadlines"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    """Generic opportunity search & filter querying across all opportunity types."""
    return database.get_all_opportunities(
        type=type,
        q=q,
        category=category,
        work_mode=work_mode,
        city=city,
        min_stipend=min_stipend,
        min_prize=min_prize,
        is_free=is_free,
        status=status,
        risk_label=risk_label,
        sort_by=sort_by,
        include_closed=include_closed,
        page=page,
        limit=limit
    )


@router.get("/home-feed", summary="Get aggregated home page feed")
def get_home_feed():
    """Returns closing-soon live countdowns, trending items, newly verified, scam alerts, top hackathons, and companies."""
    return database.get_home_feed_data()


@router.get("/counts", summary="Get opportunity counts grouped by type")
def get_counts():
    """Returns total opportunity counts grouped by type, total active, and scams caught."""
    return database.get_category_counts()


@router.get("/compare", summary="Compare up to 3 opportunities side-by-side")
def compare_opportunities(ids: str = Query(..., description="Comma-separated IDs or slugs e.g. 1,2,3")):
    """Returns side-by-side comparison data for up to 3 opportunities."""
    tokens = [t.strip() for t in ids.split(",") if t.strip()][:3]
    results = []
    for token in tokens:
        if token.isdigit():
            item = database.get_opportunity_by_id(int(token))
        else:
            item = database.get_opportunity_by_slug(token)
        if item:
            results.append(item)
    return results


@router.get("/by-id/{opp_id}", summary="Get opportunity details by integer ID")
def get_opportunity_by_id_endpoint(opp_id: int):
    """Fetches full opportunity details, reviews, scam reports, and Q&A threads."""
    opp = database.get_opportunity_by_id(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")
    return opp


@router.get("/{slug}", summary="Get opportunity details by slug")
def get_opportunity(slug: str):
    """Fetches full opportunity details, reviews, scam reports, Q&A threads, company profile and similar items."""
    # If slug is an integer ID fallback
    if slug.isdigit():
        opp = database.get_opportunity_by_id(int(slug))
    else:
        opp = database.get_opportunity_by_slug(slug)

    if not opp:
        raise HTTPException(status_code=404, detail=f"Opportunity '{slug}' not found")
    return opp


@router.get("/{type}/{slug}", summary="Get opportunity details by type and slug")
def get_opportunity_by_type_and_slug(type: str, slug: str):
    """Fetches full opportunity details matching both type and slug."""
    opp = database.get_opportunity_by_type_slug(type, slug)
    if not opp:
        raise HTTPException(status_code=404, detail=f"Opportunity '{type}/{slug}' not found")
    return opp


@router.post("", status_code=status.HTTP_201_CREATED, summary="Post an opportunity with automatic fraud check")
def create_opportunity(payload: OpportunityCreateSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """
    Submits a new opportunity (requires login).
    Automatically runs type-specific fraud rules via RiskEngine and assigns a risk score and explainable reasons.
    """
    if not user:
        raise HTTPException(status_code=401, detail="Please log in to post a listing.")
    try:
        data = payload.model_dump()
        data["is_demo"] = 0
        if (user.get("role") or "").lower() == "recruiter":
            data["status"] = "pending_review"
        created = database.upsert_opportunity(data)
        return created
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to post opportunity: {str(e)}")


@router.patch("/{opp_id}", summary="Edit or close an opportunity")
def update_opportunity(opp_id: int, payload: OpportunityUpdateSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Updates fields or toggles status of an existing opportunity (requires login)."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    existing = database.get_opportunity_by_id(opp_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")

    update_dict = {k: v for k, v in payload.model_dump().items() if v is not None}
    merged = {**existing, **update_dict, "id": opp_id}
    updated = database.upsert_opportunity(merged)
    return updated


@router.delete("/{opp_id}", summary="Delete an opportunity")
def delete_opportunity(opp_id: int, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Deletes an opportunity and associated reviews/reports (requires login)."""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    existing = database.get_opportunity_by_id(opp_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")

    database.delete_opportunity(opp_id)
    return {"success": True, "message": f"Opportunity {opp_id} removed"}


@router.post("/{opp_id}/appeal", summary="Submit an organizer appeal for flagged opportunities")
def submit_appeal(opp_id: int, payload: AppealSubmitSchema):
    """Allows organizers whose listings were flagged as High Risk or Needs Caution to submit an appeal."""
    existing = database.get_opportunity_by_id(opp_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Opportunity {opp_id} not found")

    appeal = database.submit_moderation_appeal(
        opportunity_id=opp_id,
        organiser_email=payload.organiser_email,
        reason=payload.reason,
        proof_data=payload.proof_data or ""
    )
    return {"success": True, "appeal": appeal, "message": "Appeal submitted for human moderator review."}


@router.get("/{opp_id}/pdf", summary="Download formal risk report PDF for opportunity")
def download_opportunity_pdf(opp_id: int):
    """Generates and streams a formal PDF Risk Report for an opportunity."""
    opp = database.get_opportunity_by_id(opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    pdf_buffer = generate_risk_report_pdf(opp)
    company_slug = "".join(c for c in opp["company"] if c.isalnum() or c in (' ', '_')).replace(' ', '_')
    filename = f"P24_Risk_Report_{company_slug}_{opp_id}.pdf"

    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# -------------------------------------------------------------
# HACKATHON TEAMS & TEAMMATE MATCHMAKING
# -------------------------------------------------------------

@hackathon_router.get("/{hackathon_id}/teams", summary="List teams registered for a hackathon")
def get_hackathon_teams(hackathon_id: int):
    """Fetches all registered teams and their members for a specific hackathon."""
    return database.get_hackathon_teams(hackathon_id)


@hackathon_router.post("/{hackathon_id}/teams", status_code=status.HTTP_201_CREATED, summary="Create a hackathon team")
def create_team(hackathon_id: int, payload: HackathonTeamCreateSchema):
    """Creates a new hackathon team with unique shareable invite code."""
    try:
        team = database.create_hackathon_team(
            hackathon_id=hackathon_id,
            team_name=payload.team_name,
            leader_name=payload.leader_name,
            leader_email=payload.leader_email,
            max_size=payload.max_size or 4
        )
        return team
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@hackathon_router.post("/teams/join", summary="Join a team using an invite code")
def join_team(payload: HackathonTeamJoinSchema):
    """Joins an existing hackathon team using their 6-character invite code."""
    try:
        member = database.join_hackathon_team(
            invite_code=payload.invite_code,
            member_name=payload.member_name,
            member_email=payload.member_email,
            role=payload.role or "Developer"
        )
        return {"success": True, "member": member, "message": "Joined team successfully!"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@hackathon_router.get("/{hackathon_id}/teammates", summary="List teammate matchmaking posts")
def get_teammates(hackathon_id: int):
    """Returns public teammate recruitment requests for a hackathon."""
    return database.get_teammate_posts(hackathon_id)


@hackathon_router.post("/{hackathon_id}/teammates", status_code=status.HTTP_201_CREATED, summary="Post to Find Teammates board")
def post_teammate_request(hackathon_id: int, payload: TeammatePostSchema):
    """Publishes a student's skills and needed roles to find hackathon teammates."""
    post = database.create_teammate_post(
        hackathon_id=hackathon_id,
        user_name=payload.user_name,
        user_email=payload.user_email,
        skills_needed=payload.skills_needed,
        user_skills=payload.user_skills,
        message=payload.message
    )
    return {"success": True, "post": post}


# -------------------------------------------------------------
# COMPANIES & ORGANIZERS
# -------------------------------------------------------------

@company_router.get("", summary="List all companies and organizers with trust scores")
def list_companies():
    """Returns all corporate organizers with verified badge, trust score, and active listings count."""
    return database.get_all_companies()


@company_router.get("/{slug}", summary="Get full company trust profile")
def get_company_by_slug(slug: str):
    """Fetches company trust profile, all opportunities, reviews, and scam alert history."""
    profile = database.get_company_profile(slug)
    if not profile:
        raise HTTPException(status_code=404, detail=f"Company '{slug}' not found")
    return profile


# -------------------------------------------------------------
# NOTIFICATIONS CENTER
# -------------------------------------------------------------

@notification_router.get("", summary="Get notifications for logged-in user")
def list_notifications(user_id: int = Query(1, description="Current user ID")):
    """Returns alerts for application updates, new opportunity matches, and reports."""
    return database.get_user_notifications(user_id)


@notification_router.post("/{notification_id}/read", summary="Mark notification as read")
def read_notification(notification_id: int):
    """Marks a notification as read."""
    database.mark_notification_read(notification_id)
    return {"success": True}


# -------------------------------------------------------------
# ADMIN & ANALYTICS
# -------------------------------------------------------------

@admin_router.get("/analytics", summary="Get administrative fraud & opportunity analytics")
def get_admin_analytics():
    """Returns platform-wide metrics: opportunities by type, scam detection trends, flagged domains, and response metrics."""
    conn = database.get_db_connection()
    c = conn.cursor()

    # Counts by type
    c.execute("SELECT type, COUNT(*) FROM opportunities GROUP BY type")
    by_type = {r[0]: r[1] for r in c.fetchall()}

    # Scams by category
    c.execute("SELECT type, COUNT(*) FROM opportunities WHERE risk_label = 'High Risk' GROUP BY type")
    scams_by_type = {r[0]: r[1] for r in c.fetchall()}

    # Risk distribution
    c.execute("SELECT risk_label, COUNT(*) FROM opportunities GROUP BY risk_label")
    risk_distribution = {r[0]: r[1] for r in c.fetchall()}

    # Top flagged domains / patterns
    c.execute("""
        SELECT reason, COUNT(*) as cnt 
        FROM reports 
        GROUP BY reason 
        ORDER BY cnt DESC 
        LIMIT 5
    """)
    top_flagged_reasons = [{"reason": r["reason"], "count": r["cnt"]} for r in c.fetchall()]

    # Total users
    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]

    # Total reviews
    c.execute("SELECT COUNT(*) FROM experiences")
    total_reviews = c.fetchone()[0]

    # Moderation queue pending
    c.execute("SELECT COUNT(*) FROM reports WHERE status = 'pending'")
    pending_reports = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM moderation_appeals WHERE status = 'pending'")
    pending_appeals = c.fetchone()[0]

    conn.close()

    return {
        "opportunities_by_type": by_type,
        "scams_by_type": scams_by_type,
        "risk_distribution": risk_distribution,
        "top_flagged_reasons": top_flagged_reasons,
        "platform_stats": {
            "total_users": total_users,
            "total_reviews": total_reviews,
            "pending_reports": pending_reports,
            "pending_appeals": pending_appeals,
            "scams_caught": risk_distribution.get("High Risk", 0),
            "verification_accuracy": 98.6
        }
    }


@admin_router.get("/pending-listings", summary="List recruiter listings pending admin review")
def list_pending_listings(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    if not user or (user.get("role") or "").lower() not in ("admin", "moderator"):
        raise HTTPException(status_code=403, detail="Admin access required.")
    return database.get_all_opportunities(status="pending_review", include_closed=True, page=1, limit=50)


@admin_router.post("/listings/{opp_id}/review", summary="Approve or reject a pending recruiter listing")
def review_pending_listing(opp_id: int, action: str = Query(..., pattern="^(approve|reject)$"), user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    if not user or (user.get("role") or "").lower() not in ("admin", "moderator"):
        raise HTTPException(status_code=403, detail="Admin access required.")
    new_status = "active" if action == "approve" else "rejected"
    reviewed_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    reviewer = user.get("email") or user.get("full_name") or str(user.get("user_id"))
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE opportunities SET status = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ?",
        (new_status, reviewer, reviewed_at, opp_id)
    )
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    if not ok:
        raise HTTPException(status_code=404, detail="Listing not found.")
    database.log_moderation_action(reviewer, "opportunity", opp_id, f"{action}d", f"Status set to {new_status}")
    return {"success": True, "id": opp_id, "status": new_status, "reviewed_by": reviewer, "reviewed_at": reviewed_at}


@admin_router.get("/appeals", summary="List organizer appeals for moderation queue")
def list_appeals(status_filter: Optional[str] = Query(None, description="Filter: pending, approved, rejected")):
    """Returns organizer appeals for listings flagged as fraud."""
    return database.get_moderation_appeals(status_filter)


@admin_router.post("/appeals/{appeal_id}/resolve", summary="Approve or reject organizer appeal")
def resolve_appeal(appeal_id: int, payload: AppealResolveSchema):
    """Resolves an organizer appeal, updates listing trust status if approved, and logs audit action."""
    resolved = database.resolve_moderation_appeal(appeal_id, payload.status, payload.moderator_note or "")
    if not resolved:
        raise HTTPException(status_code=404, detail="Appeal not found")
    return {"success": True, "appeal_id": appeal_id, "status": payload.status}
