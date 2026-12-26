"""
Listings Router for 'P24 RealCheck'
Handles internship listings CRUD, company profiles, PDF generation,
and side-by-side listing comparison.
"""

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import database
from pdf_report import generate_risk_report_pdf

router = APIRouter(prefix="/api/listings", tags=["Internship Listings"])
company_router = APIRouter(prefix="/api/companies", tags=["Company Profiles"])


class ListingCreateSchema(BaseModel):
    title: str = Field(..., min_length=2)
    company: str = Field(..., min_length=2)
    category: str = "Engineering"
    description: str = Field(..., min_length=10)
    contact_email: Optional[str] = ""
    website: Optional[str] = ""
    stipend: Optional[str] = "Unpaid"
    location: Optional[str] = "Remote"
    apply_via: Optional[str] = "Website"
    city: Optional[str] = "Bengaluru"
    work_mode: Optional[str] = "Remote"
    duration: Optional[str] = "3 Months"
    deadline: Optional[str] = ""
    skills: Optional[List[str]] = []
    check_whois: Optional[bool] = False


@router.get("", summary="List internships with filters and pagination")
def list_listings(
    q: Optional[str] = Query(None, description="Search keyword"),
    category: Optional[str] = Query(None, description="Category filter"),
    status: Optional[str] = Query(None, description="'active' or 'expired'"),
    risk_label: Optional[str] = Query(None, description="Filter by risk label"),
    work_mode: Optional[str] = Query(None, description="'Remote', 'Hybrid', 'On-site'"),
    city: Optional[str] = Query(None, description="City location filter"),
    sort_by: str = Query("newest", description="'newest', 'safest', 'top_rated', 'highest_risk', 'stipend_high'"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Fetches all listings with aggregated reviews count, avg rating, and scam alerts."""
    return database.get_all_listings(
        q=q,
        category=category,
        status=status,
        risk_label=risk_label,
        work_mode=work_mode,
        city=city,
        sort_by=sort_by,
        limit=limit,
        offset=offset
    )


@router.get("/compare", summary="Compare up to 3 listings side-by-side")
def compare_listings(ids: str = Query(..., description="Comma-separated IDs e.g. 1,2,3")):
    """Returns side-by-side comparison data for up to 3 listings."""
    try:
        id_list = [int(i.strip()) for i in ids.split(",") if i.strip()][:3]
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid listing IDs format.")

    results = []
    for lid in id_list:
        item = database.get_listing_by_id(lid)
        if item:
            results.append(item)
    return results


@router.get("/{listing_id}", summary="Get listing details")
def get_listing(listing_id: int):
    """Retrieves full listing details, reviews, reports, and Q&A threads."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail=f"Listing {listing_id} not found")
    return listing


@router.post("", status_code=201, summary="Create new listing")
def create_new_listing(payload: ListingCreateSchema):
    """Creates a new listing, deduplicates company + title, runs RiskEngine."""
    try:
        created = database.create_listing(payload.model_dump(), check_whois=payload.check_whois)
        return created
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create listing: {str(e)}")


@router.delete("/{listing_id}", summary="Delete listing")
def delete_listing_route(listing_id: int):
    """Deletes listing and cascade-deletes reviews and reports."""
    deleted = database.delete_listing(listing_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Listing {listing_id} not found")
    return {"success": True, "message": f"Listing {listing_id} deleted"}


@router.post("/{listing_id}/toggle-expiry", summary="Toggle active vs expired status")
def toggle_expiry(listing_id: int):
    """Toggles listing active vs expired state."""
    try:
        return database.toggle_listing_expiry(listing_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{listing_id}/pdf", summary="Download Shareable Risk Report PDF")
def download_pdf(listing_id: int):
    """Generates and streams a formal PDF Risk Report."""
    listing = database.get_listing_by_id(listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    pdf_buffer = generate_risk_report_pdf(listing)
    company_slug = "".join(c for c in listing["company"] if c.isalnum() or c in (' ', '_')).replace(' ', '_')
    filename = f"P24_Risk_Report_{company_slug}_{listing_id}.pdf"

    return Response(
        content=pdf_buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# -------------------------------------------------------------
# COMPANY PROFILE ROUTE
# -------------------------------------------------------------

@company_router.get("/{company_name}", summary="Get company trust profile")
@company_router.get("/{company_name}/profile", summary="Get company trust profile (alias)")
def get_company(company_name: str):
    """Fetches trust score, listing history, and aggregated senior feedback for a company."""
    profile = database.get_company_profile(company_name)
    if not profile:
        raise HTTPException(status_code=404, detail=f"No company records found for '{company_name}'")
    return profile

