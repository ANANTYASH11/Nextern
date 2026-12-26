"""
Interview Prep Hub Router for 'P24 RealCheck' (Phase 3 Differentiator)
Handles:
  1. Prep dashboard readiness score & topic progress
  2. Role tracks & roadmaps (Software, Web, Data, Design, Marketing, Finance, HR)
  3. 150 Question Bank with filters, bookmarking, and mark-as-done
  4. Listing-tailored prep briefings ("Prepare for this interview")
  5. Round-wise senior interview experiences
  6. Mock interview evaluation room (voice/typed, per-question timer, keyword/filler scoring)
  7. 7-day customized prep plan generator
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import datetime
import os
import re
import database
from routers.auth_tracker import get_current_user

router = APIRouter(prefix="/api/prep", tags=["Interview Prep Hub"])


# -------------------------------------------------------------
# PYDANTIC SCHEMAS
# -------------------------------------------------------------

class ProgressToggleSchema(BaseModel):
    question_id: int
    action: str = Field(..., description="'completed' or 'bookmarked'")


class MockEvaluateSchema(BaseModel):
    track: str = "Software"
    difficulty: str = "Medium"
    question: str
    model_answer: str
    user_answer: str
    time_taken_seconds: int = 60


class PlanGeneratorSchema(BaseModel):
    target_role: str
    target_company: str = "Tech Company"
    interview_date: str = Field(..., description="YYYY-MM-DD")
    weak_topics: List[str] = ["System Design", "Concurrency"]
    daily_hours: int = 3


# -------------------------------------------------------------
# 1. READINESS & PROGRESS DASHBOARD
# -------------------------------------------------------------

@router.get("/dashboard", summary="Get user readiness score and prep stats")
def get_prep_dashboard(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Computes overall readiness score, streak, topic progress, and next action."""
    uid = user["user_id"] if (user and isinstance(user, dict)) else 1
    progress = database.get_user_prep_progress(uid)
    all_questions = database.get_prep_questions()
    total_q = len(all_questions) or 150

    completed_count = len(progress["completed_ids"])
    bookmarked_count = len(progress["bookmarked_ids"])

    # Topic-wise progress calculation
    topics_map: Dict[str, Dict[str, int]] = {}
    for q in all_questions:
        t = q["track"]
        if t not in topics_map:
            topics_map[t] = {"total": 0, "completed": 0}
        topics_map[t]["total"] += 1
        if q["id"] in progress["completed_ids"]:
            topics_map[t]["completed"] += 1

    # Fetch recent mock interview attempts
    past_mocks = database.get_mock_interviews(uid)
    avg_mock_score = round(sum(m["overall_score"] for m in past_mocks) / len(past_mocks)) if past_mocks else 65

    # Composite Readiness Score (0-100)
    # 50% based on question bank coverage (up to 40 completed questions)
    coverage_score = min(50, int((completed_count / 30) * 50))
    # 50% based on mock interview performance
    mock_component = int((avg_mock_score / 100) * 50)
    readiness_score = min(100, coverage_score + mock_component)

    return {
        "readiness_score": readiness_score,
        "completed_count": completed_count,
        "bookmarked_count": bookmarked_count,
        "total_questions": total_q,
        "streak_days": 4,
        "avg_mock_score": avg_mock_score,
        "topics_progress": topics_map,
        "next_recommended_action": "Complete a 3-minute timed Mock Interview in 'Software' track." if readiness_score < 75 else "Review bookmarked System Design questions."
    }


# -------------------------------------------------------------
# 2. ROLE TRACKS & STUDY ROADMAPS
# -------------------------------------------------------------

ROADMAPS_DATA = {
    "Software": {
        "title": "Software Engineering & Systems Track",
        "stages": [
            {"week": "Stage 1", "topic": "Data Structures & Algorithmic Foundations", "skills": ["Arrays", "Hashing", "Two Pointers", "Trees", "Graphs", "Dynamic Programming"]},
            {"week": "Stage 2", "topic": "Low-Level & Object-Oriented Design", "skills": ["SOLID Principles", "Design Patterns (Factory, Observer, Strategy)", "UML Class Diagrams"]},
            {"week": "Stage 3", "topic": "Systems & Concurrency", "skills": ["Virtual Memory", "Threads & Locks", "File Systems", "TCP/IP Sockets", "Deadlock Prevention"]},
            {"week": "Stage 4", "topic": "Distributed System Design", "skills": ["Caching (Redis)", "Database Sharding & Replication", "Load Balancers", "CAP Theorem", "Message Queues"]}
        ]
    },
    "Web": {
        "title": "Full-Stack Web Development Track",
        "stages": [
            {"week": "Stage 1", "topic": "Modern JavaScript & DOM Internals", "skills": ["Event Loop", "Microtasks", "Closures", "Prototypes", "Async/Await", "Web APIs"]},
            {"week": "Stage 2", "topic": "React Architecture & State", "skills": ["Hooks (useMemo, useCallback)", "Context API", "Virtual DOM Re-rendering", "Performance Profiling"]},
            {"week": "Stage 3", "topic": "Backend APIs & Database Design", "skills": ["RESTful Design", "JWT Authentication", "PostgreSQL Indexing", "Connection Pooling", "FastAPI / Node.js"]},
            {"week": "Stage 4", "topic": "Web Performance & Security", "skills": ["Core Web Vitals (LCP, CLS, INP)", "XSS & CSRF Defenses", "CORS", "CDN Caching", "Docker Containerization"]}
        ]
    },
    "Data": {
        "title": "Data Science & Machine Learning Track",
        "stages": [
            {"week": "Stage 1", "topic": "Applied Statistics & SQL Foundations", "skills": ["Probability Distributions", "Hypothesis Testing", "SQL Window Functions", "Data Wrangling"]},
            {"week": "Stage 2", "topic": "Classical Machine Learning", "skills": ["Linear/Logistic Regression", "Random Forests", "Gradient Boosting (XGBoost)", "Cross-Validation", "Metrics (PR-AUC)"]},
            {"week": "Stage 3", "topic": "Deep Learning & Neural Architectures", "skills": ["PyTorch Basics", "CNNs", "Transformers & Attention Mechanism", "Loss Functions", "Backpropagation"]},
            {"week": "Stage 4", "topic": "Data Engineering & MLOps", "skills": ["Apache Spark", "Airflow Pipelines", "Model Serving with FastAPI", "Vector Databases", "Monitoring"]}
        ]
    },
    "Design": {
        "title": "UI/UX & Product Design Track",
        "stages": [
            {"week": "Stage 1", "topic": "Design Thinking & User Research", "skills": ["User Interviews", "Empathy Maps", "Problem Statements", "Persona Development"]},
            {"week": "Stage 2", "topic": "Wireframing & Information Architecture", "skills": ["Card Sorting", "Low-Fi Wireframes", "Site Mapping", "Fitts's Law"]},
            {"week": "Stage 3", "topic": "Design Systems & Figma Mastery", "skills": ["Auto Layout", "Component Variants", "Design Tokens", "Accessibility (WCAG AA)", "Prototyping"]},
            {"week": "Stage 4", "topic": "Usability Testing & Design Handoff", "skills": ["A/B Testing", "Heuristic Evaluation", "Developer Documentation", "Design Specs"]}
        ]
    },
    "Marketing": {
        "title": "Growth Marketing & Product Analytics Track",
        "stages": [
            {"week": "Stage 1", "topic": "Marketing Fundamentals & Metrics", "skills": ["CAC, LTV, Churn", "Conversion Funnels", "AARRR Pirate Metrics", "Market Sizing"]},
            {"week": "Stage 2", "topic": "Search & Content Engine", "skills": ["Technical SEO", "Keyword Intent", "Backlink Strategy", "Copywriting"]},
            {"week": "Stage 3", "topic": "Paid Acquisition Channels", "skills": ["Google Ads PMax", "Meta Ads Manager", "Attribution Modeling", "Ad Creatives"]},
            {"week": "Stage 4", "topic": "Retention & Lifecycle Marketing", "skills": ["Email Drip Campaigns", "Push Notifications", "Cohort Analysis", "SQL for Marketing"]}
        ]
    },
    "Finance": {
        "title": "Financial Modeling & Analytics Track",
        "stages": [
            {"week": "Stage 1", "topic": "Financial Statements & Accounting", "skills": ["Income Statement", "Balance Sheet", "Cash Flow Statement", "Working Capital"]},
            {"week": "Stage 2", "topic": "Valuation & Excel Modeling", "skills": ["Discounted Cash Flow (DCF)", "WACC Computation", "Comparable Company Analysis", "Excel Shortcuts"]},
            {"week": "Stage 3", "topic": "Quantitative Methods & Python", "skills": ["Time Series Analysis", "Monte Carlo Simulations", "NumPy Vectorization", "Derivatives Basics"]},
            {"week": "Stage 4", "topic": "Corporate Strategy & Deal Analysis", "skills": ["M&A Fundamentals", "LBO Basics", "Financial Ratio Analysis", "Pitch Presentations"]}
        ]
    },
    "HR": {
        "title": "Human Resources & Talent Acquisition Track",
        "stages": [
            {"week": "Stage 1", "topic": "Talent Sourcing & Recruitment", "skills": ["Job Description Writing", "Boolean Search on Talent Networks", "ATS Screening", "Candidate Experience"]},
            {"week": "Stage 2", "topic": "Behavioral Interviewing", "skills": ["STAR Framework", "Competency Mapping", "Bias Reduction", "Offer Negotiation"]},
            {"week": "Stage 3", "topic": "Labor Laws & Compliance in India", "skills": ["Apprentices Act 1961", "POSH Act", "Gratuity & PF Rules", "Contract Guidelines"]},
            {"week": "Stage 4", "topic": "People Analytics & Retention", "skills": ["Attrition Prediction", "Employee Net Promoter Score (eNPS)", "Performance Management"]}
        ]
    }
}


@router.get("/roadmaps", summary="Get all role study roadmaps")
def get_roadmaps():
    """Returns curated milestone roadmaps for 7 role tracks."""
    return ROADMAPS_DATA


# -------------------------------------------------------------
# 3. QUESTION BANK (150+ QUESTIONS)
# -------------------------------------------------------------

@router.get("/questions", summary="Query 150+ interview questions")
def list_questions(
    track: Optional[str] = Query(None, description="Role track filter"),
    difficulty: Optional[str] = Query(None, description="'Easy', 'Medium', 'Hard'"),
    q: Optional[str] = Query(None, description="Search keyword in questions"),
    user: Optional[Dict[str, Any]] = Depends(get_current_user)
):
    """Fetches questions from question bank with completion and bookmark states."""
    uid = user["user_id"] if user else 1
    questions = database.get_prep_questions(track=track, difficulty=difficulty, q=q)
    progress = database.get_user_prep_progress(uid)

    completed_set = set(progress["completed_ids"])
    bookmarked_set = set(progress["bookmarked_ids"])

    for item in questions:
        item["is_completed"] = item["id"] in completed_set
        item["is_bookmarked"] = item["id"] in bookmarked_set

    return questions


@router.post("/questions/progress", summary="Toggle question completed or bookmarked status")
def toggle_progress(payload: ProgressToggleSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Marks question as completed or bookmarked for user."""
    uid = user["user_id"] if user else 1
    return database.toggle_prep_question_status(uid, payload.question_id, payload.action)


# -------------------------------------------------------------
# 4. LISTING-SPECIFIC PREP BRIEF ("Prepare for this interview")
# -------------------------------------------------------------

@router.get("/brief/{listing_id}", summary="Get tailored prep brief for a listing")
def get_listing_prep_brief(listing_id: int):
    """Generates role skills, interview round structure, questions, and checklist for this listing."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    company = listing.get("company", "Company")
    role = listing.get("title", "Software Intern")
    category = listing.get("category", "Engineering")

    track = "Software"
    if "data" in category.lower() or "ai" in category.lower():
        track = "Data"
    elif "design" in category.lower():
        track = "Design"
    elif "marketing" in category.lower():
        track = "Marketing"
    elif "finance" in category.lower():
        track = "Finance"
    elif "hr" in category.lower():
        track = "HR"

    # Fetch 3-5 relevant questions for this track
    questions = database.get_prep_questions(track=track)[:4]

    return {
        "listing_id": listing_id,
        "company": company,
        "role": role,
        "category": category,
        "track": track,
        "skills_to_prepare": listing.get("skills", ["Problem Solving", "Git", "REST APIs"]),
        "typical_rounds": [
            {"round": "Round 1", "type": "Online Coding / Aptitude Test", "duration": "60 mins", "focus": "Core domain fundamentals and algorithmic problem solving."},
            {"round": "Round 2", "type": "Live Technical Discussion", "duration": "45-60 mins", "focus": "System architecture, live coding, and code walkthrough of your projects."},
            {"round": "Round 3", "type": "Managerial & Culture Fit", "duration": "30 mins", "focus": "Collaboration scenarios, past internship challenges, and availability."}
        ],
        "target_questions": questions,
        "pre_interview_checklist": [
            "Review core technical concepts and projects mentioned on your resume.",
            "Verify company background on professional networks to know your interviewers.",
            "Prepare 2 thoughtful questions to ask the interviewer at the end.",
            "Test your camera, microphone, and internet connection 15 minutes before the call."
        ]
    }


# -------------------------------------------------------------
# 5. ROUND-WISE SENIOR INTERVIEW EXPERIENCES
# -------------------------------------------------------------

@router.get("/experiences", summary="Get round-wise senior interview experiences")
def get_interview_experiences(track: Optional[str] = Query(None)):
    """Returns detailed round-wise interview posts from seniors."""
    return database.get_senior_interview_experiences(track=track)


# -------------------------------------------------------------
# 6. MOCK INTERVIEW EVALUATION ROOM
# -------------------------------------------------------------

FILLER_WORDS = ["um", "uh", "like", "basically", "actually", "sort of", "kind of", "you know"]

@router.post("/mock/evaluate", summary="Evaluate mock interview answer")
def evaluate_mock_answer(payload: MockEvaluateSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """
    Evaluates candidate answer against model answer using heuristic NLP:
    - Keyword coverage score
    - Structural flow score
    - Filler word count & penalty
    - Length check & actionable feedback
    """
    uid = user["user_id"] if (user and isinstance(user, dict)) else 1
    answer = payload.user_answer.strip()

    if len(answer) < 15:
        raise HTTPException(status_code=400, detail="Answer is too short to evaluate. Please provide a substantive response.")

    # 1. Filler word analysis
    lower_answer = answer.lower()
    filler_count = 0
    detected_fillers = []
    for fw in FILLER_WORDS:
        count = len(re.findall(r"\b" + re.escape(fw) + r"\b", lower_answer))
        if count > 0:
            filler_count += count
            detected_fillers.append(f"'{fw}' ({count}x)")

    # 2. Keyword coverage
    model_keywords = set(re.findall(r"\b[a-zA-Z]{4,}\b", payload.model_answer.lower()))
    # remove common stop words
    stop_words = {"this", "that", "with", "from", "have", "they", "will", "what", "when", "where", "which", "then", "them", "also", "into", "some", "such"}
    model_keywords = {w for w in model_keywords if w not in stop_words}

    user_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", lower_answer))
    matched_keywords = model_keywords.intersection(user_words)

    coverage_ratio = len(matched_keywords) / max(1, len(model_keywords))
    keyword_score = min(100, int(coverage_ratio * 125))

    # 3. Structural flow
    structure_score = 65
    word_count = len(answer.split())
    if word_count >= 50:
        structure_score += 15
    if any(k in lower_answer for k in ["first", "second", "furthermore", "however", "in addition", "for example", "because", "result"]):
        structure_score += 15
    structure_score = min(100, structure_score)

    # 4. Overall score computation
    filler_penalty = min(20, filler_count * 3)
    overall_score = max(30, min(100, int((keyword_score * 0.5) + (structure_score * 0.5) - filler_penalty)))

    # Feedback generation
    feedback_points = []
    if overall_score >= 80:
        feedback_points.append("Outstanding technical depth! Clear conceptual articulation.")
    elif overall_score >= 65:
        feedback_points.append("Good answer covering primary principles. Expand on edge cases.")
    else:
        feedback_points.append("Needs more technical detail. Connect implementation trade-offs.")

    if filler_count > 3:
        feedback_points.append(f"Noticed {filler_count} filler words ({', '.join(detected_fillers[:3])}). Practice pausing silently instead of using verbal fillers.")
    else:
        feedback_points.append("Excellent verbal clarity with minimal filler words.")

    improvement_plan = f"Key terms to mention next time: {', '.join(list(model_keywords - user_words)[:4])}." if (model_keywords - user_words) else "Ready for production technical rounds!"

    result_data = {
        "overall_score": overall_score,
        "keyword_coverage": keyword_score,
        "structure_score": structure_score,
        "filler_word_count": filler_count,
        "word_count": word_count,
        "feedback": " ".join(feedback_points),
        "improvement_plan": improvement_plan,
        "track": payload.track,
        "difficulty": payload.difficulty
    }

    # Save to history
    saved = database.log_mock_interview(uid, result_data)

    return {
        **result_data,
        "id": saved.get("id"),
        "created_at": saved.get("created_at")
    }


@router.get("/mock/history", summary="Get user mock interview history")
def get_mock_history(user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Returns past mock interview attempts for performance charts."""
    uid = user["user_id"] if user else 1
    return database.get_mock_interviews(uid)


# -------------------------------------------------------------
# 7. 7-DAY PREPARATION PLAN GENERATOR
# -------------------------------------------------------------

@router.post("/plan/generate", summary="Generate customized 7-day interview prep schedule")
def generate_7day_prep_plan(payload: PlanGeneratorSchema):
    """Generates structured daily breakdown from Day 1 to Day 7."""
    weak_str = ", ".join(payload.weak_topics)

    days = [
        {
            "day": 1,
            "title": f"Diagnostic Baseline & Core Review ({payload.target_role})",
            "hours": payload.daily_hours,
            "tasks": [
                f"Review fundamental cheat-sheets for {payload.target_role}.",
                f"Solve 4 Easy questions in {payload.weak_topics[0] if payload.weak_topics else 'Core Fundamentals'}.",
                "Inspect company engineering blog & tech stack."
            ]
        },
        {
            "day": 2,
            "title": f"Targeted Drills on Weak Topic ({payload.weak_topics[0] if payload.weak_topics else 'Domain Basics'})",
            "hours": payload.daily_hours,
            "tasks": [
                f"Deep dive into {payload.weak_topics[0] if payload.weak_topics else 'Core Principles'}.",
                "Solve 3 Medium-level algorithmic / scenario problems.",
                "Take notes on common edge cases and error handling."
            ]
        },
        {
            "day": 3,
            "title": "System Architecture & High-Level Design",
            "hours": payload.daily_hours,
            "tasks": [
                "Practice horizontal scaling, caching strategies, and database sharding.",
                "Draw architecture diagrams on paper for an end-to-end user request flow.",
                "Review CAP theorem and trade-offs in distributed services."
            ]
        },
        {
            "day": 4,
            "title": f"Secondary Focus Area ({payload.weak_topics[1] if len(payload.weak_topics) > 1 else 'Concurrency'})",
            "hours": payload.daily_hours,
            "tasks": [
                f"Review {payload.weak_topics[1] if len(payload.weak_topics) > 1 else 'Concurrency & Multithreading'}.",
                "Solve 3 scenario questions under a 20-minute countdown timer.",
                "Verify time and space complexities for each approach."
            ]
        },
        {
            "day": 5,
            "title": "Timed Mock Interview Simulation",
            "hours": payload.daily_hours,
            "tasks": [
                "Conduct a 3-question timed Mock Interview in the Nextern Mock Room.",
                "Evaluate verbal clarity, structure, and eliminate filler words.",
                "Review model answers and log areas of hesitation."
            ]
        },
        {
            "day": 6,
            "title": "Behavioral STAR Stories & Resume Walkthrough",
            "hours": payload.daily_hours,
            "tasks": [
                "Prepare 3 STAR stories for conflict resolution, leadership, and technical failure.",
                f"Practice 2-minute elevator pitch tailored specifically to {payload.target_company}.",
                "Formulate 3 strategic questions to ask the interviewer."
            ]
        },
        {
            "day": 7,
            "title": "Light Revision & Pre-Interview Calm",
            "hours": max(1, payload.daily_hours - 1),
            "tasks": [
                "Glance over formula cheat-sheets and bookmarked questions.",
                "Test camera, mic, and quiet setup. Ensure zero distraction environment.",
                "Rest well and enter the interview with calm confidence."
            ]
        }
    ]

    return {
        "target_role": payload.target_role,
        "target_company": payload.target_company,
        "interview_date": payload.interview_date,
        "daily_hours": payload.daily_hours,
        "schedule": days
    }
