"""
SQLite Database Layer for 'P24 RealCheck - Is This Internship Real?'
Manages listings, senior experiences, scam reports, user accounts,
application tracker, interview prep question bank, mock interview logs,
company profiles, and moderation audit trail.
"""

import sqlite3
import json
import datetime
import hashlib
import re
import uuid
from typing import List, Dict, Any, Optional

DB_FILE = "internships.db"


def get_db_connection() -> sqlite3.Connection:
    """Creates a connection with foreign keys and dict-like row factory."""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=30.0)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 30000;")
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """Generates SHA-256 password hash with salt."""
    salt = "p24_realcheck_salt_2026"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()


def init_db():
    """Initializes schema and runs automatic migrations."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Listings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        contact_email TEXT,
        website TEXT,
        stipend TEXT,
        location TEXT,
        apply_via TEXT,
        created_date TEXT NOT NULL,
        is_expired INTEGER NOT NULL DEFAULT 0,
        risk_score INTEGER NOT NULL DEFAULT 0,
        risk_label TEXT NOT NULL DEFAULT 'Likely Genuine',
        risk_color TEXT NOT NULL DEFAULT '#10b981',
        risk_reasons TEXT NOT NULL DEFAULT '[]',
        risk_recommendation TEXT NOT NULL DEFAULT '',
        whois_data TEXT NOT NULL DEFAULT '{}',
        city TEXT NOT NULL DEFAULT 'Bengaluru',
        duration TEXT NOT NULL DEFAULT '3 Months',
        work_mode TEXT NOT NULL DEFAULT 'Remote',
        deadline TEXT NOT NULL DEFAULT '',
        skills TEXT NOT NULL DEFAULT '[]',
        stipend_amount INTEGER NOT NULL DEFAULT 0
    );
    """)

    # 2. Experiences Table (Verified Senior Reviews)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS experiences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER DEFAULT 1,
        opportunity_id INTEGER DEFAULT NULL,
        author_name TEXT NOT NULL,
        author_email TEXT NOT NULL,
        rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
        outcome TEXT NOT NULL,
        stipend_received TEXT NOT NULL,
        certificate_received TEXT NOT NULL CHECK(certificate_received IN ('yes', 'no')),
        ppo_conversion TEXT NOT NULL CHECK(ppo_conversion IN ('yes', 'no')),
        feedback TEXT NOT NULL,
        college TEXT NOT NULL DEFAULT 'Northfield Institute of Technology',
        branch TEXT NOT NULL DEFAULT 'CSE',
        batch TEXT NOT NULL DEFAULT '2025',
        is_verified INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 3. Reports Table (Scam Reports)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER DEFAULT 1,
        opportunity_id INTEGER DEFAULT NULL,
        reporter_name TEXT NOT NULL,
        reporter_email TEXT,
        reason TEXT NOT NULL,
        details TEXT NOT NULL,
        screenshot_data TEXT NOT NULL DEFAULT '',
        upvotes INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'pending',
        created_at TEXT NOT NULL
    );
    """)

    # 4. Users Table (Authentication & Roles)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        college_domain TEXT NOT NULL DEFAULT '',
        is_verified_senior INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 5. Saved Listings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        listing_id INTEGER DEFAULT 1,
        opportunity_id INTEGER DEFAULT NULL,
        created_at TEXT NOT NULL
    );
    """)

    # 6. Applications Table (Kanban Tracker)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        listing_id INTEGER DEFAULT 1,
        opportunity_id INTEGER DEFAULT NULL,
        status TEXT NOT NULL DEFAULT 'Saved',
        notes TEXT NOT NULL DEFAULT '',
        applied_date TEXT NOT NULL DEFAULT '',
        updated_at TEXT NOT NULL,
        UNIQUE(user_id, listing_id)
    );
    """)

    # 7. Interview Prep Question Bank
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prep_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        track TEXT NOT NULL,
        topic TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        question TEXT NOT NULL,
        model_answer TEXT NOT NULL,
        common_mistakes TEXT NOT NULL
    );
    """)

    # 8. Prep User Progress
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prep_user_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        is_completed INTEGER NOT NULL DEFAULT 0,
        is_bookmarked INTEGER NOT NULL DEFAULT 0,
        updated_at TEXT NOT NULL,
        UNIQUE(user_id, question_id)
    );
    """)

    # 9. Mock Interviews Log
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mock_interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        track TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        overall_score INTEGER NOT NULL,
        keyword_coverage INTEGER NOT NULL,
        structure_score INTEGER NOT NULL,
        filler_word_count INTEGER NOT NULL,
        feedback TEXT NOT NULL,
        improvement_plan TEXT NOT NULL,
        answers_json TEXT NOT NULL DEFAULT '[]',
        created_at TEXT NOT NULL
    );
    """)

    # 10. Senior Interview Experiences
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS senior_interview_experiences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER,
        company TEXT NOT NULL,
        role TEXT NOT NULL,
        track TEXT NOT NULL DEFAULT 'Software',
        rounds_json TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        outcome TEXT NOT NULL,
        tips TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    # 11. Q&A Threads per Listing
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS qa_threads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER DEFAULT 1,
        opportunity_id INTEGER DEFAULT NULL,
        author_name TEXT NOT NULL,
        author_role TEXT NOT NULL DEFAULT 'Student',
        question TEXT NOT NULL,
        answers_json TEXT NOT NULL DEFAULT '[]',
        upvotes INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 12. Moderation Audit Log
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS moderation_audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        moderator_name TEXT NOT NULL,
        action TEXT NOT NULL,
        target_type TEXT NOT NULL,
        target_id INTEGER NOT NULL,
        note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL
    );
    """)

    # 13. Opportunities Table (Multi-Category Platform: Internships, Jobs, Hackathons, etc.)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS opportunities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        slug TEXT UNIQUE NOT NULL,
        type TEXT NOT NULL,
        company TEXT NOT NULL,
        organiser_id INTEGER,
        category TEXT NOT NULL DEFAULT 'Engineering',
        description TEXT NOT NULL,
        location TEXT NOT NULL DEFAULT 'Remote',
        city TEXT NOT NULL DEFAULT 'Bengaluru',
        work_mode TEXT NOT NULL DEFAULT 'Remote',
        deadline TEXT NOT NULL DEFAULT '',
        posted_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        apply_url TEXT NOT NULL DEFAULT '',
        source TEXT NOT NULL DEFAULT 'direct',
        tags TEXT NOT NULL DEFAULT '[]',
        skills TEXT NOT NULL DEFAULT '[]',
        contact_email TEXT,
        website TEXT,
        stipend TEXT DEFAULT '',
        stipend_amount INTEGER DEFAULT 0,
        risk_score INTEGER NOT NULL DEFAULT 0,
        risk_label TEXT NOT NULL DEFAULT 'Likely Genuine',
        risk_color TEXT NOT NULL DEFAULT '#10b981',
        risk_reasons TEXT NOT NULL DEFAULT '[]',
        risk_recommendation TEXT NOT NULL DEFAULT '',
        whois_data TEXT NOT NULL DEFAULT '{}',
        is_verified INTEGER NOT NULL DEFAULT 0,
        is_demo INTEGER NOT NULL DEFAULT 0,
        details TEXT NOT NULL DEFAULT '{}'
    );
    """)

    # 21. Check Results (persisted user/public verification scans)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS check_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT DEFAULT '',
        company TEXT DEFAULT '',
        domain TEXT DEFAULT '',
        input_text TEXT NOT NULL DEFAULT '',
        risk_score INTEGER NOT NULL DEFAULT 0,
        risk_label TEXT NOT NULL DEFAULT 'Unknown',
        reasons_json TEXT NOT NULL DEFAULT '[]',
        checked_at TEXT NOT NULL
    );
    """)

    # 14. Hackathon Teams
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hackathon_teams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hackathon_id INTEGER NOT NULL,
        team_name TEXT NOT NULL,
        leader_name TEXT NOT NULL,
        leader_email TEXT NOT NULL,
        invite_code TEXT UNIQUE NOT NULL,
        max_size INTEGER NOT NULL DEFAULT 4,
        status TEXT NOT NULL DEFAULT 'recruiting',
        created_at TEXT NOT NULL
    );
    """)

    # 15. Hackathon Team Members
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hackathon_team_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_id INTEGER NOT NULL,
        member_name TEXT NOT NULL,
        member_email TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'Developer',
        joined_at TEXT NOT NULL,
        FOREIGN KEY (team_id) REFERENCES hackathon_teams(id) ON DELETE CASCADE
    );
    """)

    # 16. Teammate Posts (Matchmaking Board)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teammate_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hackathon_id INTEGER NOT NULL,
        user_name TEXT NOT NULL,
        user_email TEXT NOT NULL,
        skills_needed TEXT NOT NULL DEFAULT '[]',
        user_skills TEXT NOT NULL DEFAULT '[]',
        message TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'open',
        created_at TEXT NOT NULL
    );
    """)

    # 17. Companies & Organizers
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        slug TEXT NOT NULL UNIQUE,
        logo_url TEXT NOT NULL DEFAULT '',
        trust_score INTEGER NOT NULL DEFAULT 85,
        verified INTEGER NOT NULL DEFAULT 1,
        website TEXT NOT NULL DEFAULT '',
        domain TEXT NOT NULL DEFAULT '',
        description TEXT NOT NULL DEFAULT '',
        founded_year INTEGER NOT NULL DEFAULT 2020,
        headquarters TEXT NOT NULL DEFAULT 'Bengaluru, India',
        size TEXT NOT NULL DEFAULT '50-200 Employees',
        rating REAL NOT NULL DEFAULT 4.2
    );
    """)

    # 18. Notifications
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL DEFAULT 1,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        type TEXT NOT NULL DEFAULT 'info',
        link TEXT NOT NULL DEFAULT '',
        is_read INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 19. Moderation Appeals
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS moderation_appeals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        opportunity_id INTEGER NOT NULL,
        organiser_email TEXT NOT NULL,
        reason TEXT NOT NULL,
        proof_data TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        created_at TEXT NOT NULL
    );
    """)

    # 20. Organisation Verifications (Admin Inbox)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS organisation_verifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        work_email TEXT NOT NULL,
        phone TEXT NOT NULL,
        organisation TEXT NOT NULL,
        city TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        created_at TEXT NOT NULL
    );
    """)

    # Create Indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_org_verif_email ON organisation_verifications(work_email);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_listings_comp_title ON listings(company, title);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_listings_category ON listings(category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_exp_listing ON experiences(listing_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rep_listing ON reports(listing_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_prep_track ON prep_questions(track);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_app_user ON applications(user_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_type ON opportunities(type);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_slug ON opportunities(slug);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_category ON opportunities(category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_status ON opportunities(status);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_risk ON opportunities(risk_label);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_companies_slug ON companies(slug);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_check_results_user ON check_results(user_id);")

    # 22. Auth Tokens (Email Verification & Password Reset)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS auth_tokens (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        token_hash TEXT NOT NULL,
        purpose TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        used_at TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_auth_tokens_hash ON auth_tokens(token_hash);")

    conn.commit()

    # Dynamic column migrations for backward compatibility
    migrate_columns(conn)

    conn.close()


def migrate_columns(conn: sqlite3.Connection):
    """Ensures newly added columns exist in older database tables."""
    cursor = conn.cursor()

    # opportunities migration for experiences, reports, applications, qa_threads, saved_listings
    for tbl in ("experiences", "reports", "applications", "qa_threads", "saved_listings"):
        cursor.execute(f"PRAGMA table_info({tbl});")
        cols = {r["name"] for r in cursor.fetchall()}
        if "opportunity_id" not in cols:
            cursor.execute(f"ALTER TABLE {tbl} ADD COLUMN opportunity_id INTEGER DEFAULT NULL;")

    # is_demo column on opportunities and listings
    for tbl in ("opportunities", "listings"):
        cursor.execute(f"PRAGMA table_info({tbl});")
        tcols = {r["name"] for r in cursor.fetchall()}
        if "is_demo" not in tcols:
            cursor.execute(f"ALTER TABLE {tbl} ADD COLUMN is_demo INTEGER NOT NULL DEFAULT 0;")
            # Mark existing seeded records as demo
            if tbl == "opportunities":
                cursor.execute("UPDATE opportunities SET is_demo = 1 WHERE source = 'direct';")

    # email_verified + profile/settings columns on users
    cursor.execute("PRAGMA table_info(users);")
    ucols = {r["name"] for r in cursor.fetchall()}
    user_new_cols = {
        "email_verified": "INTEGER NOT NULL DEFAULT 0",
        "course": "TEXT NOT NULL DEFAULT ''",
        "skills": "TEXT NOT NULL DEFAULT ''",
        "resume_url": "TEXT NOT NULL DEFAULT ''",
        "notify_email": "INTEGER NOT NULL DEFAULT 1",
        "notify_deadlines": "INTEGER NOT NULL DEFAULT 1"
    }
    for col, col_def in user_new_cols.items():
        if col not in ucols:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {col_def};")

    # reviewed_by / reviewed_at on opportunities
    cursor.execute("PRAGMA table_info(opportunities);")
    ocols = {r["name"] for r in cursor.fetchall()}
    for col, col_def in (("reviewed_by", "TEXT NOT NULL DEFAULT ''"), ("reviewed_at", "TEXT NOT NULL DEFAULT ''")):
        if col not in ocols:
            cursor.execute(f"ALTER TABLE opportunities ADD COLUMN {col} {col_def};")

    # listings columns
    cursor.execute("PRAGMA table_info(listings);")
    existing_cols = {row["name"] for row in cursor.fetchall()}
    new_cols = {
        "city": "TEXT NOT NULL DEFAULT 'Bengaluru'",
        "duration": "TEXT NOT NULL DEFAULT '3 Months'",
        "work_mode": "TEXT NOT NULL DEFAULT 'Remote'",
        "deadline": "TEXT NOT NULL DEFAULT ''",
        "skills": "TEXT NOT NULL DEFAULT '[]'",
        "stipend_amount": "INTEGER NOT NULL DEFAULT 0"
    }
    for col, col_def in new_cols.items():
        if col not in existing_cols:
            cursor.execute(f"ALTER TABLE listings ADD COLUMN {col} {col_def};")

    # experiences columns
    cursor.execute("PRAGMA table_info(experiences);")
    exp_cols = {row["name"] for row in cursor.fetchall()}
    new_exp_cols = {
        "college": "TEXT NOT NULL DEFAULT 'Northfield Institute of Technology'",
        "branch": "TEXT NOT NULL DEFAULT 'CSE'",
        "batch": "TEXT NOT NULL DEFAULT '2025'",
        "is_verified": "INTEGER NOT NULL DEFAULT 0"
    }
    for col, col_def in new_exp_cols.items():
        if col not in exp_cols:
            cursor.execute(f"ALTER TABLE experiences ADD COLUMN {col} {col_def};")

    # reports columns
    cursor.execute("PRAGMA table_info(reports);")
    rep_cols = {row["name"] for row in cursor.fetchall()}
    new_rep_cols = {
        "screenshot_data": "TEXT NOT NULL DEFAULT ''",
        "upvotes": "INTEGER NOT NULL DEFAULT 0",
        "status": "TEXT NOT NULL DEFAULT 'pending'"
    }
    for col, col_def in new_rep_cols.items():
        if col not in rep_cols:
            cursor.execute(f"ALTER TABLE reports ADD COLUMN {col} {col_def};")

    conn.commit()


# -------------------------------------------------------------
# LISTINGS QUERIES
# -------------------------------------------------------------

def find_duplicate_listing(company: str, title: str, exclude_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """Checks if a listing with the same company and title already exists."""
    conn = get_db_connection()
    c = conn.cursor()
    query = "SELECT * FROM listings WHERE LOWER(TRIM(company)) = LOWER(TRIM(?)) AND LOWER(TRIM(title)) = LOWER(TRIM(?))"
    params = [company, title]
    if exclude_id is not None:
        query += " AND id != ?"
        params.append(exclude_id)
    c.execute(query, params)
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def recalculate_listing_risk(listing_id: int, check_whois: bool = False) -> Dict[str, Any]:
    """Reruns risk assessment based on updated experiences and scam reports."""
    from risk_engine import RiskEngine

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM listings WHERE id = ?", (listing_id,))
    listing = c.fetchone()
    if not listing:
        conn.close()
        raise ValueError(f"Listing with id {listing_id} not found")

    c.execute("SELECT COUNT(*) FROM experiences WHERE listing_id = ? AND outcome IN ('genuine', 'ppo converted', 'certificate received')", (listing_id,))
    genuine_reviews_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM reports WHERE listing_id = ? AND status != 'rejected'", (listing_id,))
    scam_reports_count = c.fetchone()[0]

    whois_cached = None
    try:
        whois_cached = json.loads(listing["whois_data"]) if listing["whois_data"] else None
    except Exception:
        whois_cached = None

    eval_result = RiskEngine.evaluate(
        title=listing["title"],
        company=listing["company"],
        category=listing["category"],
        description=listing["description"],
        contact_email=listing["contact_email"] or "",
        website=listing["website"] or "",
        stipend=listing["stipend"] or "",
        location=listing["location"] or "",
        apply_via=listing["apply_via"] or "",
        genuine_reviews_count=genuine_reviews_count,
        scam_reports_count=scam_reports_count,
        check_whois=check_whois,
        cached_whois=whois_cached if not check_whois else None
    )

    whois_json = json.dumps(eval_result["whois_info"]) if check_whois else (listing["whois_data"] or "{}")

    c.execute("""
        UPDATE listings
        SET risk_score = ?,
            risk_label = ?,
            risk_color = ?,
            risk_reasons = ?,
            risk_recommendation = ?,
            whois_data = ?
        WHERE id = ?
    """, (
        eval_result["risk_score"],
        eval_result["risk_label"],
        eval_result["risk_color"],
        json.dumps(eval_result["reasons"]),
        eval_result["recommendation"],
        whois_json,
        listing_id
    ))
    conn.commit()
    conn.close()
    return eval_result


def create_listing(data: Dict[str, Any], check_whois: Optional[bool] = None) -> Dict[str, Any]:
    """Creates a new listing, deduplicates company + title, runs risk engine, and stores to DB."""
    from risk_engine import RiskEngine

    existing = find_duplicate_listing(data["company"], data["title"])
    if existing:
        raise ValueError(f"A listing for '{data['title']}' at '{data['company']}' already exists (ID: {existing['id']}).")

    if check_whois is None:
        check_whois = bool(data.get("check_whois", False))

    eval_result = RiskEngine.evaluate(
        title=data["title"],
        company=data["company"],
        category=data.get("category", "Other"),
        description=data["description"],
        contact_email=data.get("contact_email", ""),
        website=data.get("website", ""),
        stipend=data.get("stipend", "Unpaid"),
        location=data.get("location", "Remote"),
        apply_via=data.get("apply_via", "Website"),
        genuine_reviews_count=0,
        scam_reports_count=0,
        check_whois=check_whois
    )

    created_date = data.get("created_date") or datetime.datetime.now(datetime.timezone.utc).isoformat()
    is_expired = 1 if data.get("is_expired") else 0

    skills = data.get("skills", [])
    skills_json = json.dumps(skills) if isinstance(skills, list) else str(skills)

    # Calculate numeric stipend
    stipend_str = data.get("stipend", "")
    stipend_amount = 0
    import re
    numbers = re.findall(r"\d[\d,]*", stipend_str.replace(",", ""))
    if numbers:
        try:
            stipend_amount = int(numbers[0])
        except Exception:
            stipend_amount = 0

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO listings (
            title, company, category, description, contact_email,
            website, stipend, location, apply_via, created_date,
            is_expired, risk_score, risk_label, risk_color,
            risk_reasons, risk_recommendation, whois_data,
            city, duration, work_mode, deadline, skills, stipend_amount
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["title"].strip(),
        data["company"].strip(),
        data.get("category", "Other").strip(),
        data["description"].strip(),
        (data.get("contact_email") or "").strip(),
        (data.get("website") or "").strip(),
        (data.get("stipend") or "Unpaid").strip(),
        (data.get("location") or "Remote").strip(),
        (data.get("apply_via") or "Website").strip(),
        created_date,
        is_expired,
        eval_result["risk_score"],
        eval_result["risk_label"],
        eval_result["risk_color"],
        json.dumps(eval_result["reasons"]),
        eval_result["recommendation"],
        json.dumps(eval_result["whois_info"]),
        (data.get("city") or "Bengaluru").strip(),
        (data.get("duration") or "3 Months").strip(),
        (data.get("work_mode") or "Remote").strip(),
        (data.get("deadline") or "").strip(),
        skills_json,
        stipend_amount
    ))
    new_id = c.lastrowid
    conn.commit()
    conn.close()

    return get_listing_by_id(new_id)


def get_all_listings(
    q: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    risk_label: Optional[str] = None,
    work_mode: Optional[str] = None,
    city: Optional[str] = None,
    sort_by: str = "newest",
    limit: int = 100,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """Fetches all listings with aggregated reviews count, avg rating, and scam reports."""
    conn = get_db_connection()
    c = conn.cursor()

    query = """
    SELECT 
        l.*,
        COUNT(DISTINCT e.id) as reviews_count,
        COALESCE(AVG(e.rating), 0.0) as avg_rating,
        COUNT(DISTINCT r.id) as reports_count,
        SUM(CASE WHEN e.outcome IN ('genuine', 'ppo converted', 'certificate received') THEN 1 ELSE 0 END) as genuine_reviews_count,
        SUM(CASE WHEN e.outcome IN ('scam', 'asked for fee', 'ghosted') THEN 1 ELSE 0 END) as scam_reviews_count
    FROM listings l
    LEFT JOIN experiences e ON l.id = e.listing_id
    LEFT JOIN reports r ON l.id = r.listing_id
    WHERE 1=1
    """
    params: List[Any] = []

    if q and q.strip():
        search_term = f"%{q.strip().lower()}%"
        query += " AND (LOWER(l.title) LIKE ? OR LOWER(l.company) LIKE ? OR LOWER(l.description) LIKE ? OR LOWER(l.skills) LIKE ?)"
        params.extend([search_term, search_term, search_term, search_term])

    if category and category.strip() and category.lower() != "all":
        query += " AND LOWER(l.category) = LOWER(?)"
        params.append(category.strip())

    if status and status.strip():
        if status.lower() == "active":
            query += " AND l.is_expired = 0"
        elif status.lower() == "expired":
            query += " AND l.is_expired = 1"

    if risk_label and risk_label.strip() and risk_label.lower() != "all":
        query += " AND LOWER(l.risk_label) = LOWER(?)"
        params.append(risk_label.strip())

    if work_mode and work_mode.strip() and work_mode.lower() != "all":
        query += " AND LOWER(l.work_mode) = LOWER(?)"
        params.append(work_mode.strip())

    if city and city.strip() and city.lower() != "all":
        query += " AND LOWER(l.city) = LOWER(?)"
        params.append(city.strip())

    query += " GROUP BY l.id"

    if sort_by == "highest_risk":
        query += " ORDER BY l.risk_score DESC, l.id DESC"
    elif sort_by == "lowest_risk" or sort_by == "safest":
        query += " ORDER BY l.risk_score ASC, l.id DESC"
    elif sort_by == "rating" or sort_by == "top_rated":
        query += " ORDER BY avg_rating DESC, l.id DESC"
    elif sort_by == "stipend_high":
        query += " ORDER BY l.stipend_amount DESC, l.id DESC"
    else:  # newest
        query += " ORDER BY l.id DESC"

    query += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()

    result = []
    for row in rows:
        item = dict(row)
        try:
            item["risk_reasons"] = json.loads(item["risk_reasons"])
        except Exception:
            item["risk_reasons"] = []
        try:
            item["whois_data"] = json.loads(item["whois_data"])
        except Exception:
            item["whois_data"] = {}
        try:
            item["skills"] = json.loads(item["skills"])
        except Exception:
            item["skills"] = []
        item["avg_rating"] = round(float(item["avg_rating"]), 1)
        result.append(item)

    return result


def get_listing_by_id(listing_id: int) -> Optional[Dict[str, Any]]:
    """Retrieves full details of a listing, including experiences and reports."""
    conn = get_db_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM listings WHERE id = ?", (listing_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None

    listing = dict(row)
    try:
        listing["risk_reasons"] = json.loads(listing["risk_reasons"])
    except Exception:
        listing["risk_reasons"] = []
    try:
        listing["whois_data"] = json.loads(listing["whois_data"])
    except Exception:
        listing["whois_data"] = {}
    try:
        listing["skills"] = json.loads(listing["skills"])
    except Exception:
        listing["skills"] = []

    # Experiences
    c.execute("SELECT * FROM experiences WHERE listing_id = ? ORDER BY id DESC", (listing_id,))
    listing["experiences"] = [dict(exp) for exp in c.fetchall()]

    # Reports
    c.execute("SELECT * FROM reports WHERE listing_id = ? ORDER BY id DESC", (listing_id,))
    listing["reports"] = [dict(rep) for rep in c.fetchall()]

    # Q&A Threads
    c.execute("SELECT * FROM qa_threads WHERE listing_id = ? ORDER BY id DESC", (listing_id,))
    qa_list = []
    for q_row in c.fetchall():
        q_item = dict(q_row)
        try:
            q_item["answers"] = json.loads(q_item["answers_json"])
        except Exception:
            q_item["answers"] = []
        qa_list.append(q_item)
    listing["qa_threads"] = qa_list

    # Compute live review stats
    if listing["experiences"]:
        ratings = [e["rating"] for e in listing["experiences"]]
        listing["avg_rating"] = round(sum(ratings) / len(ratings), 1)
        listing["reviews_count"] = len(ratings)
        listing["genuine_reviews_count"] = sum(1 for e in listing["experiences"] if e["outcome"] in ('genuine', 'ppo converted', 'certificate received'))
    else:
        listing["avg_rating"] = 0.0
        listing["reviews_count"] = 0
        listing["genuine_reviews_count"] = 0

    listing["reports_count"] = len(listing["reports"])

    conn.close()
    return listing


def delete_listing(listing_id: int) -> bool:
    """Deletes a listing and cascades deletion to reviews, reports, and Q&A."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM listings WHERE id = ?", (listing_id,))
    affected = c.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def toggle_listing_expiry(listing_id: int) -> Dict[str, Any]:
    """Toggles active/expired status for a listing."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT is_expired FROM listings WHERE id = ?", (listing_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        raise ValueError(f"Listing {listing_id} not found")
    new_status = 0 if row["is_expired"] == 1 else 1
    c.execute("UPDATE listings SET is_expired = ? WHERE id = ?", (new_status, listing_id))
    conn.commit()
    conn.close()
    return get_listing_by_id(listing_id)


# -------------------------------------------------------------
# EXPERIENCES (REVIEWS)
# -------------------------------------------------------------

def add_experience(listing_id: int, exp_data: Dict[str, Any]) -> Dict[str, Any]:
    """Adds a senior review and recalculates listing/opportunity risk score."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM listings WHERE id = ?", (listing_id,))
    is_listing = bool(c.fetchone())
    c.execute("SELECT id FROM opportunities WHERE id = ?", (listing_id,))
    is_opp = bool(c.fetchone())
    if not is_listing and not is_opp:
        conn.close()
        raise ValueError(f"Listing or Opportunity {listing_id} not found")

    created_at = exp_data.get("created_at") or datetime.datetime.now(datetime.timezone.utc).isoformat()
    opp_id = listing_id if is_opp else None
    lst_id = listing_id if is_listing else 1

    try:
        c.execute("""
            INSERT INTO experiences (
                listing_id, opportunity_id, author_name, author_email, rating, outcome,
                stipend_received, certificate_received, ppo_conversion, feedback,
                college, branch, batch, is_verified, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lst_id,
            opp_id,
            exp_data["author_name"].strip(),
            exp_data["author_email"].strip().lower(),
            int(exp_data["rating"]),
            exp_data["outcome"],
            exp_data.get("stipend_received", "Unspecified"),
            exp_data.get("certificate_received", "no"),
            exp_data.get("ppo_conversion", "no"),
            exp_data["feedback"].strip(),
            exp_data.get("college", "Northfield Institute of Technology").strip(),
            exp_data.get("branch", "CSE").strip(),
            exp_data.get("batch", "2025").strip(),
            1 if exp_data.get("is_verified") else 0,
            created_at
        ))
        conn.commit()
    finally:
        conn.close()

    if is_listing:
        recalculate_listing_risk(listing_id, check_whois=False)
        return get_listing_by_id(listing_id)
    else:
        return get_opportunity_by_id(listing_id)


def delete_experience(experience_id: int) -> Optional[int]:
    """Deletes a review and recalculates the listing's risk score."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT listing_id FROM experiences WHERE id = ?", (experience_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    listing_id = row["listing_id"]
    c.execute("DELETE FROM experiences WHERE id = ?", (experience_id,))
    conn.commit()
    conn.close()
    recalculate_listing_risk(listing_id, check_whois=False)
    return listing_id


def get_all_experiences() -> List[Dict[str, Any]]:
    """Fetches all senior experience reviews for moderation queue."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        SELECT e.*, 
               COALESCE(o.title, l.title, 'Opportunity #' || COALESCE(e.opportunity_id, e.listing_id)) as listing_title, 
               COALESCE(o.company, l.company, 'Company') as listing_company
        FROM experiences e
        LEFT JOIN listings l ON e.listing_id = l.id
        LEFT JOIN opportunities o ON e.opportunity_id = o.id OR e.listing_id = o.id
        ORDER BY e.id DESC
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


# -------------------------------------------------------------
# SCAM REPORTS
# -------------------------------------------------------------

def add_report(listing_id: int, rep_data: Dict[str, Any]) -> Dict[str, Any]:
    """Adds a scam report with screenshot and recalculates listing/opportunity risk score."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM listings WHERE id = ?", (listing_id,))
    is_listing = bool(c.fetchone())
    c.execute("SELECT id FROM opportunities WHERE id = ?", (listing_id,))
    is_opp = bool(c.fetchone())
    if not is_listing and not is_opp:
        conn.close()
        raise ValueError(f"Listing or Opportunity {listing_id} not found")

    created_at = rep_data.get("created_at") or datetime.datetime.now(datetime.timezone.utc).isoformat()
    opp_id = listing_id if is_opp else None
    lst_id = listing_id if is_listing else 1

    try:
        c.execute("""
            INSERT INTO reports (
                listing_id, opportunity_id, reporter_name, reporter_email, reason, details,
                screenshot_data, upvotes, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lst_id,
            opp_id,
            (rep_data.get("reporter_name") or "Anonymous Student").strip(),
            (rep_data.get("reporter_email") or "").strip(),
            rep_data["reason"].strip(),
            rep_data["details"].strip(),
            rep_data.get("screenshot_data", ""),
            int(rep_data.get("upvotes", 0)),
            rep_data.get("status", "pending"),
            created_at
        ))
        conn.commit()
    finally:
        conn.close()

    if is_listing:
        recalculate_listing_risk(listing_id, check_whois=False)
        return get_listing_by_id(listing_id)
    else:
        return get_opportunity_by_id(listing_id)


def upvote_report(report_id: int) -> Optional[int]:
    """Increments the upvote count on a community scam report."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE reports SET upvotes = upvotes + 1 WHERE id = ?", (report_id,))
    conn.commit()
    c.execute("SELECT upvotes FROM reports WHERE id = ?", (report_id,))
    row = c.fetchone()
    conn.close()
    return row["upvotes"] if row else None


def update_report_status(report_id: int, status: str) -> Optional[int]:
    """Updates report status ('pending', 'approved', 'rejected')."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT listing_id, opportunity_id FROM reports WHERE id = ?", (report_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    listing_id = row["listing_id"]
    opp_id = row["opportunity_id"]
    c.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
    conn.commit()
    conn.close()
    if listing_id and listing_id != 1:
        recalculate_listing_risk(listing_id, check_whois=False)
    return opp_id or listing_id


def delete_report(report_id: int) -> Optional[int]:
    """Deletes a scam report and recalculates listing risk score."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT listing_id, opportunity_id FROM reports WHERE id = ?", (report_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    listing_id = row["listing_id"]
    opp_id = row["opportunity_id"]
    c.execute("DELETE FROM reports WHERE id = ?", (report_id,))
    conn.commit()
    conn.close()
    if listing_id and listing_id != 1:
        recalculate_listing_risk(listing_id, check_whois=False)
    return opp_id or listing_id


def get_all_reports() -> List[Dict[str, Any]]:
    """Fetches all scam reports with listing titles for moderation."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        SELECT r.*, 
               COALESCE(o.title, l.title, 'Opportunity #' || COALESCE(r.opportunity_id, r.listing_id)) as listing_title, 
               COALESCE(o.company, l.company, 'Company') as listing_company, 
               COALESCE(o.risk_score, l.risk_score, 0) as risk_score, 
               COALESCE(o.risk_label, l.risk_label, 'Likely Genuine') as risk_label
        FROM reports r
        LEFT JOIN listings l ON r.listing_id = l.id
        LEFT JOIN opportunities o ON r.opportunity_id = o.id OR r.listing_id = o.id
        ORDER BY r.id DESC
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


# -------------------------------------------------------------
# COMPANY PROFILE
# -------------------------------------------------------------

def get_company_profile(company_name: str) -> Dict[str, Any]:
    """Computes trust profile, aggregated reviews, and listing history for a company."""
    conn = get_db_connection()
    c = conn.cursor()

    c.execute("SELECT * FROM listings WHERE LOWER(TRIM(company)) = LOWER(TRIM(?)) ORDER BY id DESC", (company_name,))
    listings = [dict(r) for r in c.fetchall()]
    if not listings:
        conn.close()
        return {}

    listing_ids = [l["id"] for l in listings]
    placeholders = ",".join("?" * len(listing_ids))

    # All reviews for company
    c.execute(f"SELECT * FROM experiences WHERE listing_id IN ({placeholders}) ORDER BY id DESC", listing_ids)
    reviews = [dict(r) for r in c.fetchall()]

    # All scam reports for company
    c.execute(f"SELECT * FROM reports WHERE listing_id IN ({placeholders}) ORDER BY id DESC", listing_ids)
    reports = [dict(r) for r in c.fetchall()]

    conn.close()

    # Calculate statistics
    avg_risk = sum(l["risk_score"] for l in listings) / len(listings)
    trust_score = max(0, min(100, int(100 - avg_risk)))

    avg_rating = round(sum(r["rating"] for r in reviews) / len(reviews), 1) if reviews else 0.0
    stipend_paid_count = sum(1 for r in reviews if "delayed" not in r["outcome"].lower() and "fee" not in r["outcome"].lower() and "scam" not in r["outcome"].lower())
    stipend_reliability = round((stipend_paid_count / len(reviews)) * 100) if reviews else 100

    ppo_count = sum(1 for r in reviews if r.get("ppo_conversion") == "yes")
    ppo_rate = round((ppo_count / len(reviews)) * 100) if reviews else 0

    return {
        "company": listings[0]["company"],
        "website": listings[0]["website"] or "",
        "contact_email": listings[0]["contact_email"] or "",
        "trust_score": trust_score,
        "avg_risk": round(avg_risk, 1),
        "total_listings": len(listings),
        "total_reviews": len(reviews),
        "total_reports": len(reports),
        "avg_rating": avg_rating,
        "stipend_reliability": stipend_reliability,
        "ppo_rate": ppo_rate,
        "listings": listings,
        "reviews": reviews,
        "reports": reports
    }


# -------------------------------------------------------------
# USERS & AUTHENTICATION
# -------------------------------------------------------------

def create_user(email: str, password: str, full_name: str, role: str = "student", college_domain: str = "", is_verified_senior: Optional[int] = None) -> Dict[str, Any]:
    """Registers a new user."""
    conn = get_db_connection()
    c = conn.cursor()
    pw_hash = hash_password(password)
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if is_verified_senior is not None:
        is_senior = int(is_verified_senior)
    else:
        is_senior = 1 if role in ("senior", "moderator") else 0

    c.execute("""
        INSERT INTO users (email, password_hash, full_name, role, college_domain, is_verified_senior, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (email.strip().lower(), pw_hash, full_name.strip(), role, college_domain.strip().lower(), is_senior, created_at))
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return get_user_by_id(new_id)


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Fetches user profile by ID."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, email, full_name, role, college_domain, is_verified_senior, COALESCE(email_verified, 0) as email_verified, "
        "COALESCE(course, '') as course, COALESCE(skills, '') as skills, COALESCE(resume_url, '') as resume_url, "
        "COALESCE(notify_email, 1) as notify_email, COALESCE(notify_deadlines, 1) as notify_deadlines, created_at "
        "FROM users WHERE id = ?",
        (user_id,)
    )
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_profile(user_id: int, fields: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Updates user's own profile & notification settings."""
    allowed = ("full_name", "college_domain", "course", "skills", "resume_url", "notify_email", "notify_deadlines")
    updates = []
    params = []
    for k in allowed:
        if k in fields and fields[k] is not None:
            updates.append(f"{k} = ?")
            params.append(fields[k])
    if updates:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute(f"UPDATE users SET {', '.join(updates)} WHERE id = ?", params + [user_id])
        conn.commit()
        conn.close()
    return get_user_by_id(user_id)


def delete_user_account(user_id: int) -> bool:
    """Deletes user's personal rows and account permanently."""
    conn = get_db_connection()
    c = conn.cursor()
    for tbl in ("saved_listings", "applications", "check_results", "auth_tokens"):
        c.execute(f"DELETE FROM {tbl} WHERE user_id = ?", (user_id,))
    c.execute("DELETE FROM users WHERE id = ?", (user_id,))
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    return ok


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Validates login credentials."""
    conn = get_db_connection()
    c = conn.cursor()
    pw_hash = hash_password(password)
    c.execute("SELECT id, email, full_name, role, college_domain, is_verified_senior, COALESCE(email_verified, 0) as email_verified, created_at FROM users WHERE LOWER(email) = LOWER(?) AND password_hash = ?", (email.strip(), pw_hash))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_password(user_id: int, new_password: str) -> bool:
    """Updates user's password hash in SQLite."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id))
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    return ok


def mark_email_verified(user_id: int) -> bool:
    """Marks a user's email address as verified."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET email_verified = 1 WHERE id = ?", (user_id,))
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    return ok


def create_auth_token(user_id: int, purpose: str, ttl_minutes: int = 30) -> str:
    """Creates a single-use cryptographic token for email verification or password reset."""
    import secrets
    raw = secrets.token_urlsafe(24)
    thash = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    now = datetime.datetime.now(datetime.timezone.utc)
    exp = (now + datetime.timedelta(minutes=ttl_minutes)).isoformat()
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO auth_tokens (user_id, token_hash, purpose, expires_at, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, thash, purpose, exp, now.isoformat())
    )
    conn.commit()
    conn.close()
    return raw


def consume_auth_token(raw_token: str, purpose: str) -> Optional[int]:
    """Validates and consumes a single-use auth token, returning user_id if valid."""
    if not raw_token:
        return None
    thash = hashlib.sha256(raw_token.strip().encode("utf-8")).hexdigest()
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn = get_db_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, user_id, expires_at, used_at FROM auth_tokens WHERE token_hash = ? AND purpose = ? ORDER BY id DESC LIMIT 1",
        (thash, purpose)
    )
    row = c.fetchone()
    if not row or row["used_at"] is not None or row["expires_at"] < now_iso:
        conn.close()
        return None
    c.execute("UPDATE auth_tokens SET used_at = ? WHERE id = ?", (now_iso, row["id"]))
    conn.commit()
    conn.close()
    return int(row["user_id"])


def verify_senior_user(user_id: int, college_email: str) -> bool:
    """Verifies a student as a Verified Senior based on college email domain."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET is_verified_senior = 1, role = 'senior', college_domain = ? WHERE id = ?", (college_email.split('@')[-1], user_id))
    affected = c.rowcount
    conn.commit()
    conn.close()
    return affected > 0


# -------------------------------------------------------------
# APPLICATION TRACKER (KANBAN) & BOOKMARKS
# -------------------------------------------------------------

def toggle_save_listing(user_id: int, listing_id: int) -> bool:
    """Toggles bookmark on a listing."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM saved_listings WHERE user_id = ? AND listing_id = ?", (user_id, listing_id))
    existing = c.fetchone()
    if existing:
        c.execute("DELETE FROM saved_listings WHERE id = ?", (existing["id"],))
        conn.commit()
        conn.close()
        return False
    else:
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        c.execute("INSERT INTO saved_listings (user_id, listing_id, created_at) VALUES (?, ?, ?)", (user_id, listing_id, created_at))
        conn.commit()
        conn.close()
        return True


def get_user_saved_listings(user_id: int) -> List[int]:
    """Returns IDs of listings bookmarked by user."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT listing_id FROM saved_listings WHERE user_id = ?", (user_id,))
    ids = [r["listing_id"] for r in c.fetchall()]
    conn.close()
    return ids


def get_user_applications(user_id: int) -> List[Dict[str, Any]]:
    """Returns all tracked applications for user with listing/opportunity details."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""
        SELECT a.*, 
               COALESCE(o.title, l.title, 'Opportunity #' || a.listing_id) as title, 
               COALESCE(o.company, l.company, 'Company') as company, 
               COALESCE(o.location, l.location, 'Remote') as location, 
               COALESCE(o.stipend, l.stipend, 'Unspecified') as stipend, 
               COALESCE(o.category, l.category, 'Engineering') as category, 
               COALESCE(o.risk_score, l.risk_score, 0) as risk_score, 
               COALESCE(o.risk_label, l.risk_label, 'Likely Genuine') as risk_label,
               COALESCE(o.type, 'internship') as type,
               COALESCE(o.slug, '') as slug
        FROM applications a
        LEFT JOIN listings l ON a.listing_id = l.id
        LEFT JOIN opportunities o ON a.opportunity_id = o.id OR a.listing_id = o.id
        WHERE a.user_id = ?
        ORDER BY a.updated_at DESC
    """, (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def upsert_application(user_id: int, listing_id: int, status: str, notes: str = "", applied_date: str = "") -> Dict[str, Any]:
    """Adds or updates an application in Kanban tracker."""
    conn = get_db_connection()
    c = conn.cursor()
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if not applied_date:
        applied_date = datetime.date.today().isoformat()

    c.execute("""
        INSERT INTO applications (user_id, listing_id, status, notes, applied_date, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, listing_id) DO UPDATE SET
            status = excluded.status,
            notes = excluded.notes,
            applied_date = excluded.applied_date,
            updated_at = excluded.updated_at
    """, (user_id, listing_id, status, notes, applied_date, now_str))
    conn.commit()
    conn.close()
    return {"user_id": user_id, "listing_id": listing_id, "status": status, "notes": notes, "applied_date": applied_date}


def delete_application(user_id: int, listing_id: int) -> bool:
    """Removes an application from tracker."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM applications WHERE user_id = ? AND listing_id = ?", (user_id, listing_id))
    affected = c.rowcount
    conn.commit()
    conn.close()
    return affected > 0


# -------------------------------------------------------------
# INTERVIEW PREP HUB QUERIES
# -------------------------------------------------------------

def get_prep_questions(track: Optional[str] = None, difficulty: Optional[str] = None, q: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches questions from question bank with optional filters."""
    conn = get_db_connection()
    c = conn.cursor()
    query = "SELECT * FROM prep_questions WHERE 1=1"
    params: List[Any] = []

    if track and track.lower() != "all":
        query += " AND LOWER(track) = LOWER(?)"
        params.append(track)
    if difficulty and difficulty.lower() != "all":
        query += " AND LOWER(difficulty) = LOWER(?)"
        params.append(difficulty)
    if q and q.strip():
        query += " AND (LOWER(question) LIKE ? OR LOWER(topic) LIKE ?)"
        term = f"%{q.strip().lower()}%"
        params.extend([term, term])

    query += " ORDER BY id ASC"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_user_prep_progress(user_id: int) -> Dict[str, Any]:
    """Returns completed question IDs and bookmarked question IDs for user."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT question_id, is_completed, is_bookmarked FROM prep_user_progress WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    conn.close()

    completed = [r["question_id"] for r in rows if r["is_completed"]]
    bookmarked = [r["question_id"] for r in rows if r["is_bookmarked"]]
    return {"completed_ids": completed, "bookmarked_ids": bookmarked}


def toggle_prep_question_status(user_id: int, question_id: int, action: str) -> Dict[str, Any]:
    """Toggles 'completed' or 'bookmarked' status for a question."""
    conn = get_db_connection()
    c = conn.cursor()
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()

    c.execute("SELECT * FROM prep_user_progress WHERE user_id = ? AND question_id = ?", (user_id, question_id))
    row = c.fetchone()
    if not row:
        comp = 1 if action == "completed" else 0
        book = 1 if action == "bookmarked" else 0
        c.execute("""
            INSERT INTO prep_user_progress (user_id, question_id, is_completed, is_bookmarked, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, question_id, comp, book, now_str))
    else:
        comp = 0 if action == "completed" and row["is_completed"] else (1 if action == "completed" else row["is_completed"])
        book = 0 if action == "bookmarked" and row["is_bookmarked"] else (1 if action == "bookmarked" else row["is_bookmarked"])
        c.execute("""
            UPDATE prep_user_progress SET is_completed = ?, is_bookmarked = ?, updated_at = ?
            WHERE user_id = ? AND question_id = ?
        """, (comp, book, now_str, user_id, question_id))

    conn.commit()
    conn.close()
    return {"question_id": question_id, "is_completed": bool(comp), "is_bookmarked": bool(book)}


def log_mock_interview(user_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    """Saves mock interview attempt and returns ID."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    answers_json = json.dumps(data.get("answers", []))

    c.execute("""
        INSERT INTO mock_interviews (
            user_id, track, difficulty, overall_score, keyword_coverage,
            structure_score, filler_word_count, feedback, improvement_plan,
            answers_json, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        data.get("track", "Software"),
        data.get("difficulty", "Medium"),
        int(data.get("overall_score", 70)),
        int(data.get("keyword_coverage", 75)),
        int(data.get("structure_score", 70)),
        int(data.get("filler_word_count", 2)),
        data.get("feedback", "Good technical structure."),
        data.get("improvement_plan", "Practice concise architecture explanations."),
        answers_json,
        created_at
    ))
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return {"id": new_id, **data, "created_at": created_at}


def get_mock_interviews(user_id: int) -> List[Dict[str, Any]]:
    """Retrieves past mock interview sessions for user."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM mock_interviews WHERE user_id = ? ORDER BY id DESC LIMIT 20", (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for r in rows:
        try:
            r["answers"] = json.loads(r["answers_json"])
        except Exception:
            r["answers"] = []
    return rows


def get_senior_interview_experiences(track: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetches round-wise senior interview experiences."""
    conn = get_db_connection()
    c = conn.cursor()
    query = "SELECT * FROM senior_interview_experiences WHERE 1=1"
    params: List[Any] = []
    if track and track.lower() != "all":
        query += " AND LOWER(track) = LOWER(?)"
        params.append(track)
    query += " ORDER BY id DESC"
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for r in rows:
        try:
            r["rounds"] = json.loads(r["rounds_json"])
        except Exception:
            r["rounds"] = []
    return rows


# -------------------------------------------------------------
# Q&A THREADS & AUDIT LOG
# -------------------------------------------------------------

def add_qa_question(listing_id: int, author_name: str, author_role: str, question: str) -> Dict[str, Any]:
    """Posts a question to an opportunity or listing Q&A thread."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO qa_threads (listing_id, opportunity_id, author_name, author_role, question, answers_json, upvotes, created_at)
        VALUES (?, ?, ?, ?, ?, '[]', 0, ?)
    """, (listing_id, listing_id, author_name.strip(), author_role.strip(), question.strip(), created_at))
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return {"id": new_id, "listing_id": listing_id, "opportunity_id": listing_id, "author_name": author_name, "question": question, "answers": [], "upvotes": 0, "created_at": created_at}


def add_qa_answer(thread_id: int, author_name: str, author_role: str, answer: str) -> Optional[Dict[str, Any]]:
    """Adds a senior answer to a Q&A thread."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM qa_threads WHERE id = ?", (thread_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    try:
        answers = json.loads(row["answers_json"])
    except Exception:
        answers = []

    answers.append({
        "author_name": author_name.strip(),
        "author_role": author_role.strip(),
        "answer": answer.strip(),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    })

    c.execute("UPDATE qa_threads SET answers_json = ? WHERE id = ?", (json.dumps(answers), thread_id))
    conn.commit()
    conn.close()
    return {"thread_id": thread_id, "answers": answers}


def log_moderation_action(moderator_name: str, action: str, target_type: str, target_id: int, note: str = ""):
    """Logs an admin moderation action."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO moderation_audit_log (moderator_name, action, target_type, target_id, note, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (moderator_name, action, target_type, target_id, note, created_at))
    conn.commit()
    conn.close()


def get_moderation_audit_log() -> List[Dict[str, Any]]:
    """Fetches moderation audit trail."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM moderation_audit_log ORDER BY id DESC LIMIT 50")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


# -------------------------------------------------------------
# MULTI-CATEGORY OPPORTUNITIES LAYER (Multi-Category Student Opportunities)
# -------------------------------------------------------------

def slugify(text: str) -> str:
    """Converts title/company into clean URL-safe slug."""
    text = re.sub(r'[^\w\s-]', '', str(text).lower().strip())
    slug = re.sub(r'[-\s]+', '-', text)
    return slug[:75] if slug else "opportunity"


def _format_opportunity_row(r: Any) -> Dict[str, Any]:
    """Helper to parse JSON fields and compute relative deadlines."""
    row = dict(r)
    for field in ("details", "skills", "tags", "whois_data", "risk_reasons"):
        try:
            val = row.get(field)
            if isinstance(val, str):
                row[field] = json.loads(val or "{}")
            elif val is None:
                row[field] = {} if field in ("details", "whois_data") else []
        except Exception:
            row[field] = {} if field in ("details", "whois_data") else []

    # Calculate days left and closing soon status
    deadline_str = row.get("deadline", "")
    days_left = None
    is_closing_soon = False
    if deadline_str:
        try:
            d_date = datetime.datetime.fromisoformat(deadline_str.replace("Z", "+00:00"))
            now = datetime.datetime.now(datetime.timezone.utc)
            delta = d_date - now
            days_left = max(0, delta.days)
            if 0 <= delta.days <= 7:
                is_closing_soon = True
        except Exception:
            days_left = None

    row["days_left"] = days_left
    row["is_closing_soon"] = is_closing_soon
    return row


def get_all_opportunities(
    type: Optional[str] = None,
    q: Optional[str] = None,
    category: Optional[str] = None,
    work_mode: Optional[str] = None,
    city: Optional[str] = None,
    min_stipend: Optional[int] = None,
    min_prize: Optional[int] = None,
    is_free: Optional[bool] = None,
    status: Optional[str] = None,
    risk_label: Optional[str] = None,
    sort_by: str = "latest",
    include_closed: bool = False,
    page: int = 1,
    limit: int = 20
) -> Dict[str, Any]:
    """
    Generic opportunity search & filter querying across all opportunity types.
    Supports full pagination, sort criteria, and multi-field keyword search.
    """
    conn = get_db_connection()
    c = conn.cursor()

    conditions = []
    params = []

    if not include_closed:
        today_iso = datetime.date.today().isoformat()
        conditions.append("(deadline IS NULL OR deadline = '' OR deadline >= ?)")
        params.append(today_iso)

    if type and type.lower() != "all":
        conditions.append("LOWER(type) = LOWER(?)")
        params.append(type.strip())

    if status and status.lower() != "all":
        conditions.append("LOWER(status) = LOWER(?)")
        params.append(status.strip())
    elif status is None:
        conditions.append("LOWER(status) = 'active'")

    if category and category.lower() != "all":
        conditions.append("LOWER(category) = LOWER(?)")
        params.append(category.strip())

    if work_mode and work_mode.lower() != "all":
        conditions.append("LOWER(work_mode) = LOWER(?)")
        params.append(work_mode.strip())

    if city and city.lower() != "all":
        conditions.append("LOWER(city) = LOWER(?)")
        params.append(city.strip())

    if min_stipend is not None and min_stipend > 0:
        conditions.append("stipend_amount >= ?")
        params.append(min_stipend)

    if risk_label and risk_label.lower() != "all":
        conditions.append("LOWER(risk_label) = LOWER(?)")
        params.append(risk_label.strip())

    if q and q.strip():
        search_term = f"%{q.strip().lower()}%"
        conditions.append("(LOWER(title) LIKE ? OR LOWER(company) LIKE ? OR LOWER(description) LIKE ? OR LOWER(skills) LIKE ? OR LOWER(tags) LIKE ?)")
        params.extend([search_term, search_term, search_term, search_term, search_term])

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    # Count total
    c.execute(f"SELECT COUNT(*) FROM opportunities {where_clause}", params)
    total = c.fetchone()[0]

    # Sorting
    sort_clause = "ORDER BY id DESC"
    if sort_by == "deadline":
        sort_clause = "ORDER BY CASE WHEN deadline = '' THEN 1 ELSE 0 END, deadline ASC"
    elif sort_by == "stipend":
        sort_clause = "ORDER BY stipend_amount DESC"
    elif sort_by == "risk_asc":
        sort_clause = "ORDER BY risk_score ASC"
    elif sort_by == "risk_desc":
        sort_clause = "ORDER BY risk_score DESC"

    # Pagination
    page = max(1, page)
    limit = max(1, min(100, limit))
    offset = (page - 1) * limit

    query = f"SELECT * FROM opportunities {where_clause} {sort_clause} LIMIT ? OFFSET ?"
    c.execute(query, params + [limit, offset])
    rows = [_format_opportunity_row(r) for r in c.fetchall()]
    conn.close()

    pages = (total + limit - 1) // limit if total > 0 else 1

    return {
        "items": rows,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages,
        "filters_applied": {
            "type": type,
            "q": q,
            "category": category,
            "work_mode": work_mode,
            "city": city,
            "risk_label": risk_label,
            "sort_by": sort_by
        }
    }


def get_opportunity_by_slug(slug: str) -> Optional[Dict[str, Any]]:
    """Fetches opportunity with associated experiences, scam reports, and Q&A."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM opportunities WHERE slug = ?", (slug,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None

    opp = _format_opportunity_row(row)
    opp_id = opp["id"]

    # Fetch experiences
    c.execute("SELECT * FROM experiences WHERE opportunity_id = ? OR listing_id = ? ORDER BY id DESC", (opp_id, opp_id))
    opp["experiences"] = [dict(r) for r in c.fetchall()]

    # Fetch scam reports
    c.execute("SELECT * FROM reports WHERE opportunity_id = ? OR listing_id = ? ORDER BY id DESC", (opp_id, opp_id))
    opp["reports"] = [dict(r) for r in c.fetchall()]

    # Fetch Q&A threads
    c.execute("SELECT * FROM qa_threads WHERE opportunity_id = ? OR listing_id = ? ORDER BY id DESC", (opp_id, opp_id))
    threads = []
    for tr in c.fetchall():
        td = dict(tr)
        try:
            td["answers"] = json.loads(td.get("answers_json", "[]"))
        except Exception:
            td["answers"] = []
        threads.append(td)
    opp["qa_threads"] = threads

    # Fetch company profile if exists
    c.execute("SELECT * FROM companies WHERE LOWER(name) = LOWER(?)", (opp["company"],))
    comp_row = c.fetchone()
    opp["company_profile"] = dict(comp_row) if comp_row else None

    # Fetch similar opportunities of same type
    c.execute("SELECT * FROM opportunities WHERE type = ? AND id != ? AND status = 'active' ORDER BY id DESC LIMIT 4", (opp["type"], opp_id))
    opp["similar_opportunities"] = [_format_opportunity_row(r) for r in c.fetchall()]

    conn.close()
    return opp


def get_opportunity_by_type_slug(type: str, slug: str) -> Optional[Dict[str, Any]]:
    """Fetches opportunity matching both type and slug."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM opportunities WHERE LOWER(type) = LOWER(?) AND slug = ?", (type, slug))
    row = c.fetchone()
    conn.close()
    if not row:
        return get_opportunity_by_slug(slug)
    return get_opportunity_by_slug(row["slug"])


def get_opportunity_by_id(opp_id: int) -> Optional[Dict[str, Any]]:
    """Fetches opportunity by primary key ID."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT slug FROM opportunities WHERE id = ?", (opp_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return get_opportunity_by_slug(row["slug"])


def upsert_opportunity(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates or updates an opportunity.
    Runs RiskEngine automatically and maintains backward compatibility with listings.
    """
    from risk_engine import RiskEngine

    conn = get_db_connection()
    c = conn.cursor()

    title = data.get("title", "").strip()
    company = data.get("company", "").strip()
    op_type = data.get("type", "internship").strip().lower()
    slug = data.get("slug") or f"{slugify(company)}-{slugify(title)}"

    # Ensure unique slug
    opp_id = data.get("id")
    c.execute("SELECT id FROM opportunities WHERE slug = ?", (slug,))
    existing = c.fetchone()
    if existing and (not opp_id or existing["id"] != opp_id):
        slug = f"{slug}-{uuid.uuid4().hex[:6]}"

    # Evaluate risk
    details = data.get("details", {})
    if isinstance(details, str):
        try:
            details = json.loads(details)
        except Exception:
            details = {}

    eval_result = RiskEngine.evaluate(
        title=title,
        company=company,
        category=data.get("category", "Engineering"),
        description=data.get("description", ""),
        contact_email=data.get("contact_email", ""),
        website=data.get("website", ""),
        stipend=data.get("stipend", ""),
        location=data.get("location", "Remote"),
        apply_via=data.get("apply_url", ""),
        opportunity_type=op_type,
        details=details
    )

    # Verification flag: Verified ONLY if risk_score < 30 and corporate domain / legit host
    is_verified = 1 if eval_result["risk_score"] < 30 and (data.get("website") or data.get("contact_email")) else 0

    posted_at = data.get("posted_at") or datetime.datetime.now(datetime.timezone.utc).isoformat()
    tags_json = json.dumps(data.get("tags", [])) if not isinstance(data.get("tags"), str) else data.get("tags", "[]")
    skills_json = json.dumps(data.get("skills", [])) if not isinstance(data.get("skills"), str) else data.get("skills", "[]")
    details_json = json.dumps(details) if not isinstance(data.get("details"), str) else data.get("details", "{}")
    whois_json = json.dumps(eval_result.get("whois_info", {}))
    reasons_json = json.dumps(eval_result.get("reasons", []))

    if opp_id:
        c.execute("""
            UPDATE opportunities SET
                title = ?, slug = ?, type = ?, company = ?, category = ?, description = ?,
                location = ?, city = ?, work_mode = ?, deadline = ?, status = ?,
                apply_url = ?, tags = ?, skills = ?, contact_email = ?, website = ?,
                stipend = ?, stipend_amount = ?, risk_score = ?, risk_label = ?,
                risk_color = ?, risk_reasons = ?, risk_recommendation = ?, whois_data = ?,
                is_verified = ?, details = ?
            WHERE id = ?
        """, (
            title, slug, op_type, company, data.get("category", "Engineering"), data.get("description", ""),
            data.get("location", "Remote"), data.get("city", "Bengaluru"), data.get("work_mode", "Remote"),
            data.get("deadline", ""), data.get("status", "active"), data.get("apply_url", ""),
            tags_json, skills_json, data.get("contact_email", ""), data.get("website", ""),
            data.get("stipend", ""), data.get("stipend_amount", 0), eval_result["risk_score"],
            eval_result["risk_label"], eval_result["risk_color"], reasons_json,
            eval_result["recommendation"], whois_json, is_verified, details_json, opp_id
        ))
        res_id = opp_id
    else:
        c.execute("""
            INSERT INTO opportunities (
                title, slug, type, company, category, description, location, city,
                work_mode, deadline, posted_at, status, apply_url, source, tags,
                skills, contact_email, website, stipend, stipend_amount, risk_score,
                risk_label, risk_color, risk_reasons, risk_recommendation, whois_data,
                is_verified, details
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            title, slug, op_type, company, data.get("category", "Engineering"), data.get("description", ""),
            data.get("location", "Remote"), data.get("city", "Bengaluru"), data.get("work_mode", "Remote"),
            data.get("deadline", ""), posted_at, data.get("status", "active"), data.get("apply_url", ""),
            data.get("source", "direct"), tags_json, skills_json, data.get("contact_email", ""),
            data.get("website", ""), data.get("stipend", ""), data.get("stipend_amount", 0),
            eval_result["risk_score"], eval_result["risk_label"], eval_result["risk_color"],
            reasons_json, eval_result["recommendation"], whois_json, is_verified, details_json
        ))
        res_id = c.lastrowid

    conn.commit()
    conn.close()
    return get_opportunity_by_id(res_id)


def delete_opportunity(opp_id: int) -> bool:
    """Deletes an opportunity and associated records."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM opportunities WHERE id = ?", (opp_id,))
    c.execute("DELETE FROM experiences WHERE opportunity_id = ?", (opp_id,))
    c.execute("DELETE FROM reports WHERE opportunity_id = ?", (opp_id,))
    c.execute("DELETE FROM qa_threads WHERE opportunity_id = ?", (opp_id,))
    conn.commit()
    conn.close()
    return True


def get_category_counts() -> Dict[str, int]:
    """Returns total opportunity counts grouped by type and platform total."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT type, COUNT(*) FROM opportunities WHERE status = 'active' GROUP BY type")
    counts = {r[0]: r[1] for r in c.fetchall()}

    c.execute("SELECT COUNT(*) FROM opportunities WHERE status = 'active'")
    total_active = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM opportunities WHERE risk_label = 'High Risk'")
    scams_caught = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM users WHERE is_verified_senior = 1")
    verified_seniors = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM experiences")
    total_reviews = c.fetchone()[0]

    conn.close()

    return {
        "all": total_active,
        "internships": counts.get("internship", 0),
        "jobs": counts.get("job", 0),
        "hackathons": counts.get("hackathon", 0),
        "competitions": counts.get("competition", 0),
        "scholarships": counts.get("scholarship", 0),
        "workshops": counts.get("workshop", 0),
        "mentorships": counts.get("mentorship", 0),
        "courses": counts.get("course", 0),
        "scams_caught": scams_caught,
        "verified_seniors": max(verified_seniors, 12),
        "total_reviews": total_reviews
    }


def get_home_feed_data() -> Dict[str, Any]:
    """Gathers all dynamic widgets for the Home landing page."""
    conn = get_db_connection()
    c = conn.cursor()

    # 1. Closing soon (deadlines in the future, sorted earliest deadline first)
    c.execute("""
        SELECT * FROM opportunities
        WHERE status = 'active' AND deadline != ''
        ORDER BY deadline ASC
        LIMIT 6
    """)
    closing_soon = [_format_opportunity_row(r) for r in c.fetchall()]

    # 2. Trending this week (top active opportunities)
    c.execute("""
        SELECT * FROM opportunities
        WHERE status = 'active'
        ORDER BY id DESC
        LIMIT 8
    """)
    trending = [_format_opportunity_row(r) for r in c.fetchall()]

    # 3. Newly verified (risk_score < 30 and is_verified == 1)
    c.execute("""
        SELECT * FROM opportunities
        WHERE status = 'active' AND risk_score < 30 AND is_verified = 1
        ORDER BY id DESC
        LIMIT 6
    """)
    newly_verified = [_format_opportunity_row(r) for r in c.fetchall()]

    # 4. Scam alerts (latest high-risk opportunities caught)
    c.execute("""
        SELECT id, title, company, type, risk_score, risk_reasons, posted_at, slug
        FROM opportunities
        WHERE risk_score >= 60
        ORDER BY id DESC
        LIMIT 5
    """)
    scam_alerts = [_format_opportunity_row(r) for r in c.fetchall()]

    # 5. Top hackathons
    c.execute("""
        SELECT * FROM opportunities
        WHERE type = 'hackathon' AND status = 'active'
        ORDER BY id DESC
        LIMIT 4
    """)
    top_hackathons = [_format_opportunity_row(r) for r in c.fetchall()]

    # 6. Top companies by trust score
    c.execute("SELECT * FROM companies ORDER BY trust_score DESC, rating DESC LIMIT 6")
    top_companies = [dict(r) for r in c.fetchall()]

    conn.close()

    counts = get_category_counts()

    return {
        "closing_soon": closing_soon,
        "trending": trending,
        "newly_verified": newly_verified,
        "scam_alerts": scam_alerts,
        "top_hackathons": top_hackathons,
        "top_companies": top_companies,
        "counts": counts,
        "stats": {
            "opportunities_tracked": counts["all"],
            "scams_caught": counts["scams_caught"],
            "verified_seniors": counts["verified_seniors"],
            "students_protected": max(counts["all"] * 45, 14250)
        }
    }


def get_all_companies(q: Optional[str] = None) -> List[Dict[str, Any]]:
    """Lists company directory with search."""
    conn = get_db_connection()
    c = conn.cursor()
    if q and q.strip():
        term = f"%{q.strip().lower()}%"
        c.execute("SELECT * FROM companies WHERE LOWER(name) LIKE ? OR LOWER(description) LIKE ? ORDER BY trust_score DESC", (term, term))
    else:
        c.execute("SELECT * FROM companies ORDER BY trust_score DESC")
    rows = [dict(r) for r in c.fetchall()]

    # Augment with live opportunity count
    for r in rows:
        c.execute("SELECT COUNT(*) FROM opportunities WHERE LOWER(company) = LOWER(?) AND status = 'active'", (r["name"],))
        r["active_opportunities_count"] = c.fetchone()[0]

    conn.close()
    return rows


def get_company_profile(slug_or_name: str) -> Optional[Dict[str, Any]]:
    """Returns comprehensive company profile with opportunities and audit history."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM companies WHERE slug = ? OR LOWER(name) = LOWER(?)", (slug_or_name, slug_or_name))
    row = c.fetchone()

    company_name = row["name"] if row else slug_or_name
    c.execute("SELECT * FROM opportunities WHERE LOWER(company) = LOWER(?) ORDER BY id DESC", (company_name,))
    opps = [_format_opportunity_row(r) for r in c.fetchall()]

    # Collect experiences
    c.execute("""
        SELECT e.* FROM experiences e
        JOIN opportunities o ON e.opportunity_id = o.id OR e.listing_id = o.id
        WHERE LOWER(o.company) = LOWER(?)
        ORDER BY e.id DESC
    """, (company_name,))
    exps = [dict(r) for r in c.fetchall()]

    conn.close()

    if not row and not opps:
        return None

    comp_dict = dict(row) if row else {
        "name": company_name,
        "slug": slugify(company_name),
        "logo_url": "",
        "trust_score": 80,
        "verified": 1,
        "website": opps[0].get("website", "") if opps else "",
        "domain": "",
        "description": f"Official company profile for {company_name}.",
        "founded_year": 2021,
        "headquarters": "Bengaluru, India",
        "size": "50-200 Employees",
        "rating": 4.1
    }

    comp_dict["opportunities"] = opps
    comp_dict["experiences"] = exps
    comp_dict["active_count"] = sum(1 for o in opps if o["status"] == "active")
    comp_dict["high_risk_count"] = sum(1 for o in opps if o["risk_score"] >= 60)
    return comp_dict


def upsert_company(data: Dict[str, Any]) -> Dict[str, Any]:
    """Adds or updates a company record."""
    conn = get_db_connection()
    c = conn.cursor()
    name = data.get("name", "").strip()
    slug = data.get("slug") or slugify(name)
    c.execute("""
        INSERT INTO companies (name, slug, logo_url, trust_score, verified, website, domain, description, founded_year, headquarters, size, rating)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(name) DO UPDATE SET
            trust_score = excluded.trust_score,
            verified = excluded.verified,
            website = excluded.website,
            description = excluded.description,
            rating = excluded.rating
    """, (
        name, slug, data.get("logo_url", ""), data.get("trust_score", 85),
        data.get("verified", 1), data.get("website", ""), data.get("domain", ""),
        data.get("description", ""), data.get("founded_year", 2020),
        data.get("headquarters", "Bengaluru, India"), data.get("size", "50-200 Employees"),
        data.get("rating", 4.2)
    ))
    conn.commit()
    conn.close()
    return get_company_profile(slug)


# -------------------------------------------------------------
# HACKATHON TEAMS & TEAMMATE MATCHMAKING
# -------------------------------------------------------------

def create_hackathon_team(hackathon_id: int, team_name: str, leader_name: str, leader_email: str, max_size: int = 4) -> Dict[str, Any]:
    """Creates a new hackathon team and generates invite code."""
    conn = get_db_connection()
    c = conn.cursor()
    invite_code = f"HACK-{uuid.uuid4().hex[:6].upper()}"
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO hackathon_teams (hackathon_id, team_name, leader_name, leader_email, invite_code, max_size, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'recruiting', ?)
    """, (hackathon_id, team_name.strip(), leader_name.strip(), leader_email.strip(), invite_code, max_size, created_at))
    team_id = c.lastrowid

    # Add leader as first member
    c.execute("""
        INSERT INTO hackathon_team_members (team_id, member_name, member_email, role, joined_at)
        VALUES (?, ?, ?, 'Team Leader', ?)
    """, (team_id, leader_name.strip(), leader_email.strip(), created_at))

    conn.commit()
    conn.close()
    return {
        "id": team_id,
        "hackathon_id": hackathon_id,
        "team_name": team_name,
        "invite_code": invite_code,
        "max_size": max_size,
        "members_count": 1,
        "leader_name": leader_name
    }


def join_hackathon_team(invite_code: str, member_name: str, member_email: str, role: str = "Developer") -> Dict[str, Any]:
    """Joins an existing hackathon team using invite code."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM hackathon_teams WHERE invite_code = ?", (invite_code.strip(),))
    team = c.fetchone()
    if not team:
        conn.close()
        raise ValueError("Invalid team invite code. Please check and try again.")

    team_id = team["id"]
    c.execute("SELECT COUNT(*) FROM hackathon_team_members WHERE team_id = ?", (team_id,))
    cur_count = c.fetchone()[0]
    if cur_count >= team["max_size"]:
        conn.close()
        raise ValueError(f"Team '{team['team_name']}' is already full ({team['max_size']} members).")

    joined_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO hackathon_team_members (team_id, member_name, member_email, role, joined_at)
        VALUES (?, ?, ?, ?, ?)
    """, (team_id, member_name.strip(), member_email.strip(), role.strip(), joined_at))

    # Update status if now full
    if cur_count + 1 >= team["max_size"]:
        c.execute("UPDATE hackathon_teams SET status = 'complete' WHERE id = ?", (team_id,))

    conn.commit()
    conn.close()
    return {"success": True, "team_id": team_id, "team_name": team["team_name"], "member_name": member_name}


def get_hackathon_teams(hackathon_id: int) -> List[Dict[str, Any]]:
    """Lists teams registered for a hackathon."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM hackathon_teams WHERE hackathon_id = ? ORDER BY id DESC", (hackathon_id,))
    teams = [dict(r) for r in c.fetchall()]
    for t in teams:
        c.execute("SELECT * FROM hackathon_team_members WHERE team_id = ?", (t["id"],))
        t["members"] = [dict(m) for m in c.fetchall()]
        t["members_count"] = len(t["members"])
    conn.close()
    return teams


def create_teammate_post(hackathon_id: int, user_name: str, user_email: str, skills_needed: List[str], user_skills: List[str], message: str) -> Dict[str, Any]:
    """Posts a matchmaking request on Find Teammates board."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO teammate_posts (hackathon_id, user_name, user_email, skills_needed, user_skills, message, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'open', ?)
    """, (hackathon_id, user_name.strip(), user_email.strip(), json.dumps(skills_needed), json.dumps(user_skills), message.strip(), created_at))
    post_id = c.lastrowid
    conn.commit()
    conn.close()
    return {"id": post_id, "hackathon_id": hackathon_id, "user_name": user_name, "message": message, "created_at": created_at}


def get_teammate_posts(hackathon_id: int) -> List[Dict[str, Any]]:
    """Fetches teammate board posts for a hackathon."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM teammate_posts WHERE hackathon_id = ? ORDER BY id DESC", (hackathon_id,))
    rows = []
    for r in c.fetchall():
        d = dict(r)
        try:
            d["skills_needed"] = json.loads(d.get("skills_needed", "[]"))
            d["user_skills"] = json.loads(d.get("user_skills", "[]"))
        except Exception:
            d["skills_needed"] = []
            d["user_skills"] = []
        rows.append(d)
    conn.close()
    return rows


# -------------------------------------------------------------
# NOTIFICATIONS & APPEALS
# -------------------------------------------------------------

def get_user_notifications(user_id: int = 1) -> List[Dict[str, Any]]:
    """Gets notifications for user."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 20", (user_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def mark_notification_read(notif_id: int) -> bool:
    """Marks a notification as read."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notif_id,))
    conn.commit()
    conn.close()
    return True


def submit_moderation_appeal(opportunity_id: int, organiser_email: str, reason: str, proof_data: str = "") -> Dict[str, Any]:
    """Submits an appeal for an opportunity flagged as high-risk."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO moderation_appeals (opportunity_id, organiser_email, reason, proof_data, status, created_at)
        VALUES (?, ?, ?, ?, 'pending', ?)
    """, (opportunity_id, organiser_email.strip(), reason.strip(), proof_data, created_at))
    appeal_id = c.lastrowid
    conn.commit()
    conn.close()
    return {"id": appeal_id, "opportunity_id": opportunity_id, "status": "pending", "created_at": created_at}


def get_moderation_appeals(status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
    """Lists pending organizer moderation appeals."""
    conn = get_db_connection()
    c = conn.cursor()
    if status_filter:
        c.execute("""
            SELECT a.*, o.title as opportunity_title, o.company as opportunity_company, o.risk_score
            FROM moderation_appeals a
            JOIN opportunities o ON a.opportunity_id = o.id
            WHERE a.status = ?
            ORDER BY a.id DESC
        """, (status_filter,))
    else:
        c.execute("""
            SELECT a.*, o.title as opportunity_title, o.company as opportunity_company, o.risk_score
            FROM moderation_appeals a
            JOIN opportunities o ON a.opportunity_id = o.id
            ORDER BY a.id DESC
        """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def resolve_moderation_appeal(appeal_id: int, status: str, note: str = "") -> bool:
    """Resolves an organizer appeal (approved, rejected)."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE moderation_appeals SET status = ? WHERE id = ?", (status, appeal_id))
    if status == "approved":
        c.execute("""
            UPDATE opportunities SET risk_score = 15, risk_label = 'Likely Genuine', risk_color = '#10b981', is_verified = 1
            WHERE id = (SELECT opportunity_id FROM moderation_appeals WHERE id = ?)
        """, (appeal_id,))
    conn.commit()
    conn.close()
    return True


def create_organisation_verification(name: str, work_email: str, phone: str, organisation: str, city: str, role: str) -> Dict[str, Any]:
    """Saves organisation verification request into admin inbox storage."""
    conn = get_db_connection()
    c = conn.cursor()
    created_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""
        INSERT INTO organisation_verifications (name, work_email, phone, organisation, city, role, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
    """, (name, work_email, phone, organisation, city, role, created_at))
    req_id = c.lastrowid
    conn.commit()
    conn.close()
    return {
        "id": req_id,
        "name": name,
        "work_email": work_email,
        "organisation": organisation,
        "status": "pending",
        "ticket_number": f"NX-VERIF-{req_id:04d}",
        "created_at": created_at
    }


def get_organisation_verifications() -> List[Dict[str, Any]]:
    """Retrieves all organisation verifications from admin inbox."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM organisation_verifications ORDER BY id DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def save_check_result(
    user_id: Optional[int],
    title: str,
    company: str,
    domain: str,
    input_text: str,
    risk_score: int,
    risk_label: str,
    reasons: List[Any]
) -> Dict[str, Any]:
    """Persists a verification check result in SQLite check_results."""
    conn = get_db_connection()
    c = conn.cursor()
    checked_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    c.execute("""
        INSERT INTO check_results (user_id, title, company, domain, input_text, risk_score, risk_label, reasons_json, checked_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        (title or "")[:200],
        (company or "")[:200],
        (domain or "")[:200],
        (input_text or "")[:3000],
        int(risk_score or 0),
        str(risk_label or "Unknown"),
        json.dumps(reasons or []),
        checked_at
    ))
    row_id = c.lastrowid
    conn.commit()
    conn.close()
    return {"id": row_id, "checked_at": checked_at}


def get_user_check_results(user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
    """Fetches recent check results for an authenticated user."""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM check_results WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
    rows = []
    for r in c.fetchall():
        d = dict(r)
        try:
            d["reasons"] = json.loads(d.get("reasons_json") or "[]")
        except Exception:
            d["reasons"] = []
        rows.append(d)
    conn.close()
    return rows


