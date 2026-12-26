"""
Reviews & Community Experience Router for 'P24 RealCheck'
Handles verified senior reviews, scam reports, upvotes, and Q&A threads.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import database
from routers.auth_tracker import get_current_user

router = APIRouter(tags=["Community Reviews & Scam Reports"])


class ExperienceCreateSchema(BaseModel):
    author_name: str = Field(..., min_length=2)
    author_email: str
    rating: int = Field(..., ge=1, le=5)
    outcome: str = Field(..., description="'genuine', 'mixed', 'scam', 'ppo converted', 'certificate received', 'stipend delayed', 'asked for fee', 'ghosted'")
    stipend_received: Optional[str] = "Unspecified"
    certificate_received: Optional[str] = "no"
    ppo_conversion: Optional[str] = "no"
    feedback: str = Field(..., min_length=10)
    college: Optional[str] = "Northfield Institute of Technology"
    branch: Optional[str] = "CSE"
    batch: Optional[str] = "2025"


class ReportCreateSchema(BaseModel):
    reporter_name: Optional[str] = "Anonymous Student"
    reporter_email: Optional[str] = ""
    reason: str = Field(..., min_length=5)
    details: str = Field(..., min_length=10)
    screenshot_data: Optional[str] = ""


class QAQuestionSchema(BaseModel):
    author_name: str = Field(..., min_length=2)
    author_role: Optional[str] = "Student"
    question: str = Field(..., min_length=8)


class QAAnswerSchema(BaseModel):
    author_name: str = Field(..., min_length=2)
    author_role: Optional[str] = "Verified Senior"
    answer: str = Field(..., min_length=5)


@router.post("/api/listings/{listing_id}/experiences", status_code=201, summary="Add verified senior review")
def add_review(listing_id: int, payload: ExperienceCreateSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Submits a senior review (strictly 1 review per author per listing) and updates listing risk score."""
    data = payload.model_dump()
    # If authenticated user is a verified senior, mark is_verified = 1
    if user and user.get("is_verified_senior"):
        data["is_verified"] = 1

    try:
        updated_listing = database.add_experience(listing_id, data)
        return updated_listing
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(status_code=409, detail="You have already submitted a senior review for this opportunity.")
        raise HTTPException(status_code=500, detail=f"Failed to submit review: {str(e)}")


@router.post("/api/listings/{listing_id}/report", status_code=201, summary="Report listing as scam")
def report_scam(listing_id: int, payload: ReportCreateSchema, user: Optional[Dict[str, Any]] = Depends(get_current_user)):
    """Submits a community scam report (requires login) and increases listing risk score."""
    if not user:
        raise HTTPException(status_code=401, detail="Please log in to submit a scam report.")
    try:
        updated_listing = database.add_report(listing_id, payload.model_dump())
        return updated_listing
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit report: {str(e)}")


@router.post("/api/reports/{report_id}/upvote", summary="Upvote scam report")
def upvote_scam_report(report_id: int):
    """Upvotes a scam report to confirm community alert authenticity."""
    upvotes = database.upvote_report(report_id)
    if upvotes is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    return {"report_id": report_id, "upvotes": upvotes}


# -------------------------------------------------------------
# Q&A THREADS PER LISTING
# -------------------------------------------------------------

@router.get("/api/listings/{listing_id}/qa", summary="Get Q&A threads for listing")
def get_qa_threads(listing_id: int):
    """Returns community questions and answers for a listing."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing.get("qa_threads", [])


@router.post("/api/listings/{listing_id}/qa", status_code=201, summary="Ask a question about listing")
def post_qa_question(listing_id: int, payload: QAQuestionSchema):
    """Submits a student question to the listing's Q&A thread."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return database.add_qa_question(listing_id, payload.author_name, payload.author_role or "Student", payload.question)


@router.post("/api/qa/{thread_id}/answer", summary="Answer a listing question")
def post_qa_answer(thread_id: int, payload: QAAnswerSchema):
    """Adds a senior answer to a student question."""
    res = database.add_qa_answer(thread_id, payload.author_name, payload.author_role or "Verified Senior", payload.answer)
    if not res:
        raise HTTPException(status_code=404, detail=f"Thread {thread_id} not found")
    return res
