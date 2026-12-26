"""
FastAPI Backend Application for 'Nextern'
Serves the REST API and the single-page frontend (index.html).
Modular architecture with dedicated routers per functional domain.
"""

import os
import sys
import datetime
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database
from seed import seed_database
from routers import listings, verification, reviews, auth_tracker, interview_prep, moderation, opportunities, neer_chat


# ---------------------------------------------------------------------------
# Lifespan Management
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initializes SQLite database and ensures tables and seeds exist."""
    database.init_db()
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM opportunities;")
    count = c.fetchone()[0]
    conn.close()
    if count == 0:
        print("[Startup] Database is empty. Seeding 200 realistic opportunities...")
        seed_database()
        print("[Startup] Seeding complete.")
    yield


app = FastAPI(
    title="Nextern - Verification Engine & Opportunity Platform",
    description="Multi-Category Student Opportunities (Jobs, Internships, Hackathons, Competitions) with Rigorous Fraud Verification",
    version="2.0.0",
    lifespan=lifespan
)

# Mount static files directory for SVG assets and icons
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

dist_react_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist-react")
if os.path.exists(dist_react_dir):
    app.mount("/dist-react", StaticFiles(directory=dist_react_dir), name="dist_react")
    dist_assets_dir = os.path.join(dist_react_dir, "assets")
    if os.path.exists(dist_assets_dir):
        app.mount("/assets", StaticFiles(directory=dist_assets_dir), name="assets")

# Enable CORS for local development and subagent testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Mount Modular Routers
# ---------------------------------------------------------------------------

app.include_router(opportunities.router)
app.include_router(opportunities.company_router)
app.include_router(opportunities.hackathon_router)
app.include_router(opportunities.notification_router)
app.include_router(opportunities.admin_router)
app.include_router(listings.router)
app.include_router(verification.router)
app.include_router(reviews.router)
app.include_router(auth_tracker.router)
app.include_router(auth_tracker.tracker_router)
app.include_router(interview_prep.router)
app.include_router(moderation.router)
app.include_router(neer_chat.router)


# Top-level direct aliases
@app.post("/api/check-text", summary="Direct alias for text span scanner")
def alias_check_text(payload: verification.PasteScanRequest):
    return verification.paste_and_scan(payload, user=None)

@app.get("/api/domain-intel", summary="Direct alias for domain intelligence (GET query)")
@app.post("/api/domain-intel", summary="Direct alias for domain intelligence (POST)")
def alias_domain_intel(domain: str = ""):
    return verification.domain_intelligence(verification.DomainIntelRequest(domain=domain))

@app.post("/api/mock-interview/evaluate", summary="Mock interview evaluation alias")
def alias_mock_evaluate(payload: Dict[str, Any]):
    q = payload.get("question", "General technical question")
    ans = payload.get("user_answer") or payload.get("answer", "")
    track = payload.get("track", "Software")
    schema = interview_prep.MockEvaluateSchema(
        track=track,
        difficulty=payload.get("difficulty", "Medium"),
        question=q,
        model_answer=payload.get("model_answer", q),
        user_answer=ans,
        time_taken_seconds=payload.get("time_taken_seconds", 60)
    )
    res = interview_prep.evaluate_mock_answer(schema, user=None)
    return {
        **res,
        "total_score": res["overall_score"],
        "keyword_score": res["keyword_coverage"],
        "structure_score": res["structure_score"],
        "filler_count": res["filler_word_count"],
        "length_score": res.get("word_count", 0),
        "feedback": res["feedback"]
    }

@app.post("/api/prep/plan", summary="7-day plan generator alias")
def alias_prep_plan(payload: Dict[str, Any]):
    schema = interview_prep.PlanGeneratorSchema(
        target_role=payload.get("track") or payload.get("target_role", "Software Engineering"),
        interview_date=payload.get("interview_date") or "2026-11-15",
        weak_topics=payload.get("weak_topics", ["System Design"]),
        daily_hours=3
    )
    res = interview_prep.generate_7day_prep_plan(schema)
    # Ensure format matches frontend
    days_out = []
    for d in res.get("schedule", []):
        days_out.append({
            "day": f"Day {d['day']}",
            "focus": d.get("title", ""),
            "tasks": d.get("tasks", [])
        })
    return {"days": days_out or res.get("schedule", [])}

@app.get("/api/applications", summary="List applications alias")
def alias_list_applications():
    return database.get_user_applications(1)

@app.post("/api/applications", summary="Create application alias")
def alias_create_application(payload: Dict[str, Any]):
    listing_id = payload.get("listing_id")
    if not listing_id:
        # Pick first listing or mock listing
        first = database.get_all_listings(limit=1)
        listing_id = first[0]["id"] if first else 1
    res = database.upsert_application(1, listing_id, payload.get("status", "Applied"), payload.get("notes", ""))
    return {"id": listing_id, **res}

@app.patch("/api/applications/{app_id}", summary="Update application status alias")
def alias_patch_application(app_id: int, payload: Dict[str, Any]):
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE applications SET status = ?, updated_at = ? WHERE id = ?", (payload.get("status", "Applied"), datetime.datetime.now(datetime.timezone.utc).isoformat(), app_id))
    conn.commit()
    conn.close()
    return {"success": True, "id": app_id}

@app.delete("/api/applications/{app_id}", summary="Delete application alias")
def alias_delete_application(app_id: int):
    conn = database.get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    return {"success": True, "id": app_id}

@app.post("/api/reviews/{opp_id}/report", status_code=201, summary="Report scam alias")
@app.post("/api/opportunities/{opp_id}/report", status_code=201, summary="Report scam alias")
def alias_report_opp(opp_id: int, payload: Dict[str, Any]):
    return database.add_report(opp_id, payload)

@app.get("/api/reviews/reports", summary="Reports alias")
def alias_get_reports():
    return database.get_all_reports()

@app.get("/api/reviews/audit-log", summary="Audit log alias")
def alias_get_audit():
    return database.get_moderation_audit_log()

@app.post("/api/organisations/verify", summary="Get your organisation verified")
def api_verify_organisation(payload: Dict[str, Any]):
    name = (payload.get("name") or "").strip()
    work_email = (payload.get("work_email") or "").strip()
    phone = (payload.get("phone") or "").strip()
    organisation = (payload.get("organisation") or "").strip()
    city = (payload.get("city") or "").strip()
    role = (payload.get("role") or "HR / Talent Acquisition").strip()
    
    if not name or not work_email or not organisation:
        raise HTTPException(status_code=400, detail="Name, work email, and organisation name are required.")
    
    if "@" not in work_email or "." not in work_email:
        raise HTTPException(status_code=400, detail="Please enter a valid corporate work email address.")
        
    res = database.create_organisation_verification(
        name=name,
        work_email=work_email,
        phone=phone,
        organisation=organisation,
        city=city,
        role=role
    )
    return {
        "success": True,
        "message": f"Verification ticket {res['ticket_number']} created. Our trust & safety team will review your organisation within 24 hours.",
        **res
    }

@app.get("/api/organisations/verifications", summary="Admin inbox for organisation verifications")
def api_get_organisation_verifications():
    return database.get_organisation_verifications()


# ---------------------------------------------------------------------------
# Frontend Root Route & Reseed
# ---------------------------------------------------------------------------

HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
_cached_html = None

def get_html_content():
    global _cached_html
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        _cached_html = f.read()
    return _cached_html

def serve_spa():
    """Serves the single-page web app frontend with History API support."""
    if not os.path.exists(HTML_PATH):
        raise HTTPException(status_code=404, detail="index.html not found")
    return HTMLResponse(content=get_html_content())

FRONTEND_SPA_ROUTES = [
    "/",
    "/internships",
    "/jobs",
    "/hackathons",
    "/competitions",
    "/scholarships",
    "/workshops",
    "/mentorships",
    "/courses",
    "/companies",
    "/company/{slug}",
    "/opportunity/{slug}",
    "/opportunity/{type}/{slug}",
    "/check",
    "/prep",
    "/tracker",
    "/moderation",
    "/profile",
    "/dashboard",
    "/settings",
    "/admin",
    "/saved",
    "/compare",
    "/scam-guide",
    "/about",
    "/contact",
    "/help",
    "/privacy",
    "/terms",
    "/scam-disclaimer",
    "/post"
]


@app.get("/sitemap.xml", summary="Dynamic XML sitemap")
def sitemap_xml():
    base = "https://nextern.in"
    paths = [
        "/", "/internships", "/jobs", "/hackathons", "/check",
        "/about", "/contact", "/help", "/privacy", "/terms", "/scam-disclaimer"
    ]
    urls = "".join(f"<url><loc>{base}{p}</loc></url>" for p in paths)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    return Response(content=xml, media_type="application/xml")

@app.get("/3d", response_class=HTMLResponse, summary="Interactive 3D head scan with mouse look & hat tipping")
@app.get("/3d-interactive", response_class=HTMLResponse, summary="Interactive 3D head scan with mouse look & hat tipping")
@app.get("/3d-demo", response_class=HTMLResponse, summary="Interactive 3D head scan with mouse look & hat tipping")
def serve_interactive_3d():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "interactive_3d.html")
    if not os.path.exists(p):
        raise HTTPException(status_code=404, detail="interactive_3d.html not found")
    with open(p, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/lanyard", response_class=HTMLResponse, summary="Interactive 3D Team Lanyard Rail (React/shadcn/Tailwind)")
@app.get("/team-lanyard", response_class=HTMLResponse, summary="Interactive 3D Team Lanyard Rail (React/shadcn/Tailwind)")
def serve_lanyard():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist-react", "demo.html")
    if not os.path.exists(p):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.html")
    if not os.path.exists(p):
        raise HTTPException(status_code=404, detail="demo.html not found")
    with open(p, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

for route in FRONTEND_SPA_ROUTES:
    app.add_api_route(route, serve_spa, methods=["GET"], include_in_schema=False)

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(content=b"", media_type="image/x-icon")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa_404(full_path: str):
    """Serves the SPA 404 view for unknown browser routes, while keeping /api 404s as JSON."""
    if full_path.startswith("api/") or full_path == "api" or full_path.startswith("static/"):
        raise HTTPException(status_code=404, detail="Not Found")
    if not os.path.exists(HTML_PATH):
        raise HTTPException(status_code=404, detail="index.html not found")
    return HTMLResponse(content=get_html_content(), status_code=404)


@app.post("/api/seed", summary="Reseed database with 40 listings, 50 reviews, 150 questions")
def reseed_database_endpoint():
    """Wipes and reseeds the SQLite database with 40 listings, 53 reviews, and 150 questions."""
    try:
        seed_database()
        return {"success": True, "message": "Database reseeded successfully with 40 listings, 53 reviews, and 152 questions."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reseed failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 60)
    print("  Starting 'Nextern' Production Server")
    print("  Access web application: http://localhost:8000")
    print("  API Docs (Swagger UI):  http://localhost:8000/docs")
    print("=" * 60 + "\n")
    # Python 3.14 on Windows: ws="none" prevents websocket protocol import errors
    uvicorn.run(app, host="0.0.0.0", port=8000, ws="none")
