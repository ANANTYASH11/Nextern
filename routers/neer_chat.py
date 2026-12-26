"""
Server-side AI Chat Router for Detective Neer (/api/chat/neer).
Reads GEMINI_API_KEY or OPENAI_API_KEY from environment variables only.
Never fakes AI replies if no key is configured.
Integrates existing RiskEngine & DomainIntelligence when offer/listing text is pasted.
"""

import os
import re
import time
from collections import defaultdict, deque
from typing import Dict, Any, List, Optional

import requests
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

import database
from risk_engine import RiskEngine, DomainIntelligence, extract_domain
from routers.auth_tracker import get_current_user

router = APIRouter(prefix="/api/chat", tags=["Detective Neer Chat"])

MAX_MESSAGE_LENGTH = 1500
RATE_LIMIT_MAX_REQUESTS = 15
RATE_LIMIT_WINDOW_SECONDS = 60
_rate_buckets: Dict[str, deque] = defaultdict(deque)

REVIEWED_SCAM_GUIDES = [
    "1. Upfront fee / security deposit / kit fee: Legitimate internships and fresher jobs do not ask candidates to pay registration, training, or laptop deposits.",
    "2. WhatsApp / Telegram-only hiring & no-interview offers: Direct offer letters sent on messaging apps without any technical/HR interview are a primary scam signal.",
    "3. Domain & email verification: Check whether the recruiter uses a corporate domain (not free Gmail/Yahoo or newly registered .xyz/.cfd/.site domains) and verify on the official company careers page.",
    "4. Personal data safety: Never share Aadhaar numbers, PAN, bank account details, UPI PINs, or OTPs during an application."
]

HINGLISH_MARKERS = re.compile(
    r"\b(kya|hai|hain|nahi|nhi|paisa|paise|kaise|karu|karna|chahiye|batao|bataiye|asli|nakli|lagta|milega|maang|rahe|bhai|yaar|theek|sahi|galat|kyu|kyun)\b",
    re.IGNORECASE,
)


def detect_student_language(text: str) -> str:
    """Detects whether the student wrote in Hindi (Devanagari), Hinglish, or English."""
    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"
    if HINGLISH_MARKERS.search(text):
        return "Hinglish"
    return "English"


SYSTEM_PROMPT = (
    "You are Detective Neer, a careful student-run internship and job verification assistant for Nextern. "
    "Reply in the exact language of the student: English if they write in English, Hindi (Devanagari) if they write in Hindi, "
    "or Hinglish (Roman Hindi-English) if they write in Hinglish. "
    "Keep answers short, simple, and practical. "
    "Never call a company safe or fraudulent without concrete evidence. "
    "Always state clearly what you could not verify (such as company registration, HR identity, or undisclosed stipend) "
    "and tell the student one or two practical ways they can check it themselves (like checking official company careers pages, "
    "verifying corporate email domains, or asking for a written offer without any fee). "
    "Do not use emojis, hype, or markdown walls of text."
)


class NeerChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH)


class NeerChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=MAX_MESSAGE_LENGTH)
    history: Optional[List[NeerChatMessage]] = Field(default_factory=list)


def _check_rate_limit(client_ip: str) -> None:
    now = time.time()
    bucket = _rate_buckets[client_ip]
    while bucket and now - bucket[0] > RATE_LIMIT_WINDOW_SECONDS:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT_MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail=f"Too many messages. Please wait {RATE_LIMIT_WINDOW_SECONDS} seconds before asking Neer again."
        )
    bucket.append(now)


def _run_listing_checks(text: str) -> Dict[str, Any]:
    """Run existing RiskEngine & DomainIntelligence on pasted offer/message text."""
    scan_res = RiskEngine.scan_pasted_text(text) if len(text.strip()) >= 5 else None

    domain_match = re.search(
        r"(?:https?://|@)([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})|\b([a-zA-Z0-9-]+\.(?:com|in|org|io|co|net|xyz|top|tk|ml|info|edu|gov\.in|ac\.in))\b",
        text,
        re.IGNORECASE,
    )
    domain_res = None
    if domain_match:
        raw_dom = (domain_match.group(1) or domain_match.group(2) or "").lower()
        clean_dom = extract_domain(raw_dom) or raw_dom
        if clean_dom:
            lookalike = DomainIntelligence.check_lookalike(clean_dom)
            dns_res = DomainIntelligence.check_dns(clean_dom)
            ssl_res = DomainIntelligence.check_ssl(clean_dom)
            whois_res = DomainIntelligence.check_whois_age(clean_dom)
            flags = []
            if lookalike:
                flags.append(lookalike["reason"])
            if not dns_res.get("resolves"):
                flags.append(f"Domain '{clean_dom}' did not resolve via DNS.")
            if not ssl_res.get("has_ssl"):
                flags.append(f"No valid SSL handshake found on {clean_dom}.")
            if whois_res.get("status") == "success" and whois_res.get("age_days") is not None and whois_res["age_days"] < 180:
                flags.append(f"Domain registered {whois_res['age_days']} days ago.")
            domain_res = {
                "domain": clean_dom,
                "flags": flags,
                "whois_status": whois_res.get("status"),
                "dns_resolves": dns_res.get("resolves"),
            }

    return {"scan": scan_res, "domain": domain_res}


@router.post("/neer", summary="Ask Detective Neer (authenticated server-side AI + RiskEngine)")
def ask_detective_neer(
    payload: NeerChatRequest,
    request: Request,
    user: Optional[Dict[str, Any]] = Depends(get_current_user)
):
    if not user:
        raise HTTPException(status_code=401, detail="Please sign in to ask Detective Neer.")

    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(f"user:{user['user_id']}:{client_ip}")

    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    target_lang = detect_student_language(user_msg)
    gemini_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    # Run real listing checks + DB lookup regardless so check metadata is ready
    checks = _run_listing_checks(user_msg)
    db_matches = []
    if len(user_msg) >= 3:
        try:
            words = [w for w in re.findall(r"[A-Za-z0-9]{3,}", user_msg) if w.lower() not in {"the", "and", "for", "this", "that", "with", "from", "what", "should", "ask", "check", "offer", "internship", "job", "scam", "real", "fake"}]
            if words:
                res = database.get_all_opportunities(q=words[0], include_closed=True, page=1, limit=3)
                db_matches = res.get("items", [])
        except Exception:
            db_matches = []

    if not gemini_key and not openai_key:
        raise HTTPException(
            status_code=503,
            detail="AI model is not configured on the server (missing GEMINI_API_KEY or OPENAI_API_KEY environment variable). Please set an API key to enable Detective Neer replies."
        )

    # Build grounded context from RiskEngine, DomainIntelligence, Scam Guides & DB
    context_lines = [f"Detected student language: {target_lang}. Reply in {target_lang}."]
    context_lines.append("Nextern reviewed scam guides:")
    context_lines.extend(REVIEWED_SCAM_GUIDES)

    if db_matches:
        context_lines.append("Matching listings in Nextern database:")
        for m in db_matches:
            tag = "Demo sample" if m.get("is_demo") else "Submitted listing"
            context_lines.append(f"- {m.get('title')} at {m.get('company')} ({tag}, Risk: {m.get('risk_score')}/100, Label: {m.get('risk_label')})")
    else:
        context_lines.append("No matching listing found in Nextern database for this query.")

    if checks["scan"]:
        sc = checks["scan"]
        reasons = [r for r in (sc.get("reasons") or []) if r.get("type") != "positive"]
        context_lines.append(f"Nextern text risk score: {sc.get('risk_score', 0)}/100 ({sc.get('risk_label', 'Unknown')}).")
        if reasons:
            for r in reasons[:5]:
                context_lines.append(f"- Flag: {r.get('title')}: {r.get('description', '')}")
        else:
            context_lines.append("- No known scam phrases matched in the text check.")
    if checks["domain"]:
        dm = checks["domain"]
        context_lines.append(f"Domain inspected: {dm['domain']} (DNS resolves: {dm['dns_resolves']}, WHOIS status: {dm['whois_status']}).")
        for f in dm["flags"]:
            context_lines.append(f"- Domain flag: {f}")
    else:
        context_lines.append("No website or corporate email domain was provided in the message, so domain/WHOIS could not be verified.")

    augmented_prompt = (
        f"Student message:\n{user_msg}\n\n"
        f"Nextern automated check results (use these facts honestly):\n"
        + "\n".join(context_lines)
    )

    history = (payload.history or [])[-6:]

    try:
        if gemini_key:
            contents = []
            for h in history:
                contents.append({
                    "role": "user" if h.role == "user" else "model",
                    "parts": [{"text": h.content}]
                })
            contents.append({"role": "user", "parts": [{"text": augmented_prompt}]})

            resp = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}",
                json={
                    "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                    "contents": contents,
                    "generationConfig": {"temperature": 0.3, "maxOutputTokens": 300}
                },
                timeout=12
            )
            if not resp.ok:
                raise HTTPException(status_code=502, detail=f"AI provider error ({resp.status_code}).")
            data = resp.json()
            reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        else:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for h in history:
                messages.append({"role": h.role, "content": h.content})
            messages.append({"role": "user", "content": augmented_prompt})

            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={"model": "gpt-4o-mini", "messages": messages, "temperature": 0.3, "max_tokens": 300},
                timeout=12
            )
            if not resp.ok:
                raise HTTPException(status_code=502, detail=f"AI provider error ({resp.status_code}).")
            data = resp.json()
            reply = data["choices"][0]["message"]["content"].strip()

        return {
            "reply": reply,
            "checks": checks
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to reach AI model: {str(e)}")
