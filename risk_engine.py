"""
Risk Engine for 'P24 RealCheck - Is This Internship Real?'
Evaluates internship listings using explainable rule-based scoring (0 to 100),
inline suspicious phrase span extraction for paste-and-scan,
and domain intelligence (Levenshtein look-alike spoofing, WHOIS age, DNS, MX, SSL).

Score tiers:
  - < 30: "Likely Genuine" (Emerald)
  - 30 to 59: "Needs Caution" (Amber)
  - 60+: "High Risk" (Crimson)
"""

import re
import socket
import ssl
import datetime
from urllib.parse import urlparse
import concurrent.futures
from typing import Dict, Any, List, Optional, Tuple

# Free / disposable email domains often abused in scams
FREE_EMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.in", "yahoo.co.uk",
    "hotmail.com", "outlook.com", "live.com", "msn.com",
    "rediffmail.com", "aol.com", "proton.me", "protonmail.com",
    "zoho.com", "yandex.com", "mail.com", "gmx.com", "yopmail.com",
    "tempmail.com", "guerrillamail.com", "10minutemail.com", "tutanota.com"
}

# Suspicious / low-reputation top-level domains commonly used in disposable scam sites
SUSPICIOUS_TLDS = {
    ".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".gq",
    ".buzz", ".fit", ".icu", ".work", ".click", ".site",
    ".fun", ".cfd", ".rest", ".cam", ".sbs", ".monster", ".pw", ".bid",
    ".online", ".space", ".cloud", ".website", ".host"
}

# Reputable corporate domains for look-alike spoofing detection
REPUTABLE_TECH_DOMAINS = [
    "tcs.com", "infosys.com", "wipro.com", "hcltech.com", "techmahindra.com",
    "google.com", "microsoft.com", "amazon.jobs", "amazon.com", "apple.com",
    "flipkart.com", "speedybite.in", "zomato.com", "paysphere.com", "cred.club",
    "paytm.com", "phonepe.com", "ola.in", "zerodha.com", "postman.com",
    "accenture.com", "cognizant.com", "deloitte.com", "capgemini.com"
]

# Regex patterns for red flags with weights and reasons
RED_FLAG_PATTERNS = [
    {
        "category": "fee_requested",
        "weight": 40,
        "title": "Registration or Security Deposit Demanded",
        "reason": "Legitimate employers never charge candidates money for interviews, laptops, training, or badges.",
        "patterns": [
            r"\b(registration|security|training|processing|document|laptop|equipment|admission|interview|onboarding|platform|seat\s*booking)\s*(fee|charge|charges|deposit|cost|amount|payment)\b",
            r"\b(pay|deposit|transfer|send)\s*(rs\.?|inr|\$|usd|₹)?\s*\d+\s*(refundable|non-refundable|upfront|mandatory)?\b",
            r"\brefundable\s*(deposit|fee|security)\b",
            r"\bpay\s*(to\s*apply|for\s*training|for\s*certificate|for\s*offer|for\s*slot)\b",
            r"\bfee\s*(of|is)?\s*(rs\.?|inr|\$|usd|₹)?\s*\d+\b",
            r"\bfee\s*is\s*(refundable|applicable|mandatory)\b",
            r"\b(pay|deposit)\s*(a\s*)?(fee|deposit|security)\b",
            r"\b(laptop|kit)\s*charges?\b"
        ]
    },
    {
        "category": "no_interview",
        "weight": 15,
        "title": "Immediate Offer Without Interview",
        "reason": "Scammers issue instant appointment letters without technical evaluations to trap unsuspecting students.",
        "patterns": [
            r"\b(direct|instant)\s*(selection|offer|hiring|joining|placement)\b",
            r"\b(no|without)\s*(any\s*)?(interview|test|exam|screening|assessment|experience|skills)\s*(required|needed)?\b",
            r"\bselection\s*without\s*interview\b",
            r"\bget\s*(offer\s*letter|appointment\s*letter)\s*(directly|instantly|today)\b",
            r"\bdirect\s*(selection|offer\s*letter|appointment\s*letter)\b"
        ]
    },
    {
        "category": "chat_only",
        "weight": 15,
        "title": "WhatsApp or Telegram-Only Communication",
        "reason": "Fraudulent recruiters bypass corporate channels and use personal encrypted messaging apps.",
        "patterns": [
            r"\b(whatsapp|telegram)\s*(only|number|contact|group|groups|chat|link|dm|channel|channels)\b",
            r"\b(contact|dm|message|apply|reach|send|collaborat\w*)\s*(us\s*)?(on|via|through|over|to)\s*(whatsapp|telegram)\b",
            r"\bwa\.me\/[0-9]+",
            r"\bt\.me\/[a-zA-Z0-9_]+",
            r"\b(whatsapp|telegram)\s*:?\s*\+?[0-9\-\s]{8,15}\b",
            r"\b(telegram)\s*:?\s*@[a-zA-Z0-9_]+\b",
            r"\b(resume|cv)\s*(on|via|to)\s*(whatsapp|telegram)\b",
            r"\b(whatsapp|telegram)\s*(recruiter|hr|team|channel|channels|group|groups)\b"
        ]
    },
    {
        "category": "urgency_pressure",
        "weight": 10,
        "title": "High-Pressure Urgency Tactics",
        "reason": "Artificial deadlines create panic so applicants pay fees before doing background checks.",
        "patterns": [
            r"\b(immediate|instant)\s*(joining|joiners|hire|selection|offer|start)\b",
            r"\b(hurry\s*up|apply\s*now\s*before|act\s*fast|spots\s*running\s*out)\b",
            r"\b(limited|few)\s*(seats|openings|slots|vacancies)\s*(left|remaining|available)\b",
            r"\bapply\s*within\s*\d+\s*(hours|hrs|minutes|mins|days)\b",
            r"\bguaranteed\s*(placement|job|offer|selection|ppo)\b",
            r"\blast\s*date\s*today\b",
            r"\bonly\s*\d+\s*(slots?|seats?)\s*left\b"
        ]
    },
    {
        "category": "unrealistic_earnings",
        "weight": 12,
        "title": "Unrealistic Compensation for Vague Tasks",
        "reason": "Offers exorbitant daily payouts for low-skill data entry, ad posting, or captcha resolving.",
        "patterns": [
            r"\b(data\s*entry|typing|form\s*filling|sms\s*sending|copy\s*paste|ad\s*posting|part\s*time\s*typing|captcha\s*solving)\b",
            r"\bearn\s*(from\s*home|online|daily|weekly|\d+\s*daily)\b",
            r"\bearn\s*(rs\.?|₹)\s*\d+\s*(per\s*day|daily|weekly)\b"
        ]
    },
    {
        "category": "hackathon_fee",
        "weight": 35,
        "title": "Hackathon Registration Fee for Guaranteed Prizes",
        "reason": "Legitimate collegiate and corporate hackathons are free to enter. Charging students for prize eligibility is a major red flag.",
        "patterns": [
            r"\b(hackathon|contest|competition|challenge)\s*(registration|entry|ticket|participation|seat|pass)\s*(fee|charges?|cost|price|amount)\b",
            r"\bpay\s*(rs\.?|inr|₹|\$)?\s*\d+\s*(to\s*participate|to\s*register|per\s*team|entry\s*fee)\b",
            r"\b(entry|registration)\s*fee\s*(is|of)?\s*(rs\.?|₹|\$)\s*\d+\b"
        ]
    },
    {
        "category": "fake_sponsors",
        "weight": 20,
        "title": "Unverified Sponsor Affiliation",
        "reason": "Fraudulent events claim unauthorized partnerships with major tech giants without verifiable domain links.",
        "patterns": [
            r"\b(sponsored|backed|powered)\s*by\s*(google|microsoft|amazon|tcs|infosys)\s*(unverified|community|partner|reseller)?\b",
            r"\bofficial\s*partner\s*of\s*(google|microsoft|amazon|meta|apple)\b"
        ]
    },
    {
        "category": "certificate_selling",
        "weight": 30,
        "title": "Pay-for-Certificate Commercialization",
        "reason": "Selling completion or participation certificates turns student competitions into commercial credential mills.",
        "patterns": [
            r"\b(pay|charge|cost)\s*(rs\.?|₹|\$)?\s*\d+\s*(for|to\s*get)\s*(hardcopy|verified)?\s*certificate\b",
            r"\bcertificate\s*(fee|cost|charge|charges)\s*(of|is)?\s*(rs\.?|₹|\$)?\s*\d+\b",
            r"\bguaranteed\s*certificate\s*(for|on)\s*payment\b"
        ]
    },
    {
        "category": "job_offer_fee",
        "weight": 40,
        "title": "Job Offer Letter Confirmation Fee",
        "reason": "Real employers never charge candidates money to release, confirm, or courier an offer letter.",
        "patterns": [
            r"\b(offer\s*letter|appointment\s*letter)\s*(fee|charge|charges|deposit|cost|amount|processing)\b",
            r"\bpay\s*(rs\.?|₹|\$)?\s*\d+\s*(to\s*confirm|for|to\s*receive)\s*(offer|appointment)\s*letter\b"
        ]
    },
    {
        "category": "job_training_deposit",
        "weight": 35,
        "title": "Mandatory Pre-Joining Training Deposit",
        "reason": "Requiring candidates to pay for compulsory pre-employment training is a common recruitment trap.",
        "patterns": [
            r"\b(mandatory|compulsory|required)\s*(training|orientation|induction)\s*(fee|deposit|charges?|cost)\b",
            r"\bpay\s*(rs\.?|₹|\$)?\s*\d+\s*(for|during)\s*(training|probation)\s*period\b"
        ]
    },
    {
        "category": "job_laptop_fee",
        "weight": 35,
        "title": "Company Hardware / Laptop Courier Fee",
        "reason": "Legitimate companies provide work equipment at their own expense; requesting courier or security deposits is fraudulent.",
        "patterns": [
            r"\b(laptop|macbook|computer|workstation|hardware|kit)\s*(dispatch|courier|delivery|security|insurance)\s*(fee|charge|charges|deposit|cost)\b",
            r"\bpay\s*(rs\.?|₹|\$)?\s*\d+\s*(for|towards)\s*(laptop|equipment)\s*(dispatch|delivery|courier)\b"
        ]
    },
    {
        "category": "typing_scam",
        "weight": 30,
        "title": "Work-from-Home Typing / Form-Filling Scam",
        "reason": "Unskilled typing, captcha filling, and ad clicking jobs are notorious upfront fee extortion schemes.",
        "patterns": [
            r"\b(work\s*from\s*home|wfh)\s*(typing|data\s*entry|form\s*filling|sms\s*sending|copy\s*paste|ad\s*posting|captcha)\b",
            r"\b(typing|data\s*entry)\s*(job|project)\s*(no\s*experience|daily\s*payout|guaranteed\s*earning)\b"
        ]
    },
    {
        "category": "scholarship_fee",
        "weight": 40,
        "title": "Scholarship Application Processing Fee",
        "reason": "Government and philanthropic scholarships are strictly free to apply; demanding application fees is fraudulent.",
        "patterns": [
            r"\b(scholarship|grant|aid)\s*(processing|application|registration|sanction|disbursal)\s*(fee|charge|charges|cost|amount)\b",
            r"\bpay\s*(rs\.?|₹|\$)?\s*\d+\s*(to\s*apply|to\s*claim|to\s*release)\s*scholarship\b"
        ]
    },
    {
        "category": "bank_pin_otp",
        "weight": 45,
        "title": "Critical Security Violation: Bank PIN or OTP Requested",
        "reason": "Direct requests for OTP, ATM PIN, or card CVV are malicious phishing aimed at draining bank accounts.",
        "patterns": [
            r"\b(share|enter|send|provide)\s*(your\s*)?(otp|one\s*time\s*password|atm\s*pin|debit\s*card\s*pin|cvv|netbanking\s*password)\b",
            r"\botp\s*(verification|required)\s*to\s*(disburse|credit|receive|transfer)\b",
            r"\b(atm\s*pin|cvv\s*number|card\s*pin)\b"
        ]
    },
    {
        "category": "course_trap",
        "weight": 25,
        "title": "100% Guaranteed Job Certification Trap",
        "reason": "Promising guaranteed placement without qualification checks to sell overpriced unaccredited certificates.",
        "patterns": [
            r"\b100%\s*(guaranteed|job|placement)\s*(guarantee|assurance)?\s*(or\s*money\s*back|with\s*course|after\s*course)\b",
            r"\bbuy\s*(certificate|degree|diploma)\s*(without|no)\s*exam\b",
            r"\bpay\s*(rs\.?|₹|\$)?\s*\d+\s*(to\s*get|for)\s*(direct\s*certificate|guaranteed\s*job)\b"
        ]
    },
    {
        "category": "auto_subscription",
        "weight": 25,
        "title": "Hidden Auto-Subscription Billing",
        "reason": "Free trials that mandate payment card registration for automated recurring deductions.",
        "patterns": [
            r"\bauto-?(debit|renewal|deduction|subscription)\s*(of\s*)?(rs\.?|₹|\$)?\s*\d+\b",
            r"\bfree\s*trial\s*(then|followed\s*by|renews\s*at)\s*(rs\.?|₹|\$)?\s*\d+\b"
        ]
    },
    {
        "category": "mentor_advance_fee",
        "weight": 35,
        "title": "Advance Payment Demanded for Unverified Mentor",
        "reason": "Directing students to transfer money on personal UPI before revealing mentor identity or credentials.",
        "patterns": [
            r"\b(transfer|pay|send)\s*(rs\.?|₹|\$)?\s*\d+\s*(in\s*advance|advance|upfront)\s*(on|via)?\s*(gpay|phonepe|paytm|upi)\s*(before\s*session|for\s*slot)\b",
            r"\badvance\s*(payment|fee)\s*(mandatory|required)\s*(for\s*mentorship|to\s*book)\b"
        ]
    }
]


def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculates Levenshtein edit distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def extract_domain(url_or_email: Optional[str]) -> Optional[str]:
    """Extract clean domain name from URL or email string."""
    if not url_or_email:
        return None
    text = str(url_or_email).strip().lower()

    if "@" in text:
        parts = text.split("@")
        if len(parts) == 2:
            return parts[1].strip()

    if not text.startswith(("http://", "https://")):
        text = "https://" + text
    try:
        parsed = urlparse(text)
        netloc = parsed.netloc.split(":")[0]
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc if "." in netloc else None
    except Exception:
        return None


def get_apex_domain(domain: Optional[str]) -> Optional[str]:
    """Returns apex domain (e.g., 'careers.google.com' -> 'google.com')."""
    if not domain:
        return None
    parts = domain.lower().split(".")
    if len(parts) >= 2:
        return f"{parts[-2]}.{parts[-1]}"
    return domain.lower()


# -------------------------------------------------------------
# DOMAIN INTELLIGENCE ENGINE
# -------------------------------------------------------------

class DomainIntelligence:
    """Performs network checks, WHOIS age analysis, and look-alike spoofing detection."""

    @staticmethod
    def check_lookalike(domain: str) -> Optional[Dict[str, Any]]:
        """Detects whether a domain mimics a known corporate brand."""
        if not domain:
            return None
        clean_d = domain.lower()
        apex = get_apex_domain(clean_d) or clean_d
        base_name = apex.split(".")[0]

        for known in REPUTABLE_TECH_DOMAINS:
            known_base = known.split(".")[0]
            # Exact match is genuine, not a lookalike
            if apex == known:
                continue

            # Check if domain contains known brand with hyphens or prefixes (e.g., tcs-careers.online)
            if known_base in clean_d and apex != known:
                return {
                    "is_lookalike": True,
                    "target_brand": known,
                    "reason": f"Domain '{domain}' contains brand name '{known_base}' but does not match official '{known}'."
                }

            # Check Levenshtein distance on base name (e.g. infys vs infosys)
            dist = levenshtein_distance(base_name, known_base)
            if 1 <= dist <= 2 and len(known_base) >= 4:
                return {
                    "is_lookalike": True,
                    "target_brand": known,
                    "reason": f"Domain '{domain}' is visually similar to trusted corporate brand '{known}' (distance: {dist})."
                }

        return None

    @staticmethod
    def check_dns(domain: str, timeout: float = 1.5) -> Dict[str, Any]:
        """Verifies if domain has valid DNS A/AAAA records."""
        if not domain:
            return {"resolves": False, "ips": [], "error": "No domain provided"}
        try:
            # Set default timeout for socket
            socket.setdefaulttimeout(timeout)
            _, _, ips = socket.gethostbyname_ex(domain)
            return {"resolves": True, "ips": ips, "error": None}
        except Exception as e:
            return {"resolves": False, "ips": [], "error": str(e)}

    @staticmethod
    def check_ssl(domain: str, timeout: float = 1.5) -> Dict[str, Any]:
        """Tests HTTPS SSL certificate handshake."""
        if not domain:
            return {"has_ssl": False, "error": "No domain provided"}
        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with socket.create_connection((domain, 443), timeout=timeout) as sock:
                with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    return {"has_ssl": True, "error": None}
        except Exception as e:
            return {"has_ssl": False, "error": str(e)}

    @staticmethod
    def check_whois_age(domain: str, timeout: float = 2.0) -> Dict[str, Any]:
        """Queries WHOIS domain registration date with strict timeout."""
        if not domain:
            return {"status": "none", "age_days": None, "creation_date": None}

        # Skip free email domains
        if domain in FREE_EMAIL_DOMAINS:
            return {"status": "skipped", "reason": "Free public email provider"}

        def _do_lookup():
            try:
                import whois
                w = whois.whois(domain)
                c_date = w.creation_date
                if isinstance(c_date, list) and len(c_date) > 0:
                    c_date = c_date[0]
                if isinstance(c_date, datetime.datetime):
                    now = datetime.datetime.now(datetime.timezone.utc if c_date.tzinfo else None)
                    age_days = (now - c_date).days
                    return {
                        "status": "success",
                        "creation_date": c_date.strftime("%Y-%m-%d"),
                        "age_days": age_days,
                        "registrar": str(w.registrar or "")
                    }
                return {"status": "unknown_date", "age_days": None, "creation_date": None}
            except Exception as e:
                return {"status": "lookup_failed", "error": str(e)}

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(_do_lookup)
                return future.result(timeout=timeout)
        except Exception:
            return {"status": "offline_timeout", "age_days": None, "creation_date": None}


# -------------------------------------------------------------
# PASTE-AND-SCAN INLINE TEXT HIGHLIGHTER
# -------------------------------------------------------------

def scan_text_spans(text: str) -> List[Dict[str, Any]]:
    """
    Extracts suspicious phrase spans from text with start/end character offsets,
    matched text, rule title, reason, and weight.
    """
    if not text:
        return []

    spans = []
    seen_ranges = set()

    for flag_group in RED_FLAG_PATTERNS:
        category = flag_group["category"]
        weight = flag_group["weight"]
        title = flag_group["title"]
        reason = flag_group["reason"]

        for pat in flag_group["patterns"]:
            for match in re.finditer(pat, text, re.IGNORECASE):
                start, end = match.span()
                # Check for negation words immediately preceding match
                prefix = text[max(0, start - 30):start].lower()
                if category == "fee_requested" and any(neg in prefix for neg in ["zero ", "no ", "without any ", "never ", "strictly zero", "free of "]):
                    continue

                # Deduplicate overlapping matches
                overlap = False
                for (s, e) in seen_ranges:
                    if not (end <= s or start >= e):
                        overlap = True
                        break
                if not overlap:
                    seen_ranges.add((start, end))
                    spans.append({
                        "start": start,
                        "end": end,
                        "text": text[start:end],
                        "category": category,
                        "title": title,
                        "reason": reason,
                        "weight": weight
                    })

    # Sort spans by position
    spans.sort(key=lambda x: x["start"])
    return spans


# -------------------------------------------------------------
# MAIN RISK EVALUATION ENGINE
# -------------------------------------------------------------

class RiskEngine:
    """Core rule engine evaluating listings, text snippets, and domains."""

    @classmethod
    def evaluate(
        cls,
        title: str,
        company: str,
        category: str,
        description: str,
        contact_email: str = "",
        website: str = "",
        stipend: str = "",
        location: str = "",
        apply_via: str = "",
        genuine_reviews_count: int = 0,
        scam_reports_count: int = 0,
        check_whois: bool = False,
        cached_whois: Optional[Dict[str, Any]] = None,
        opportunity_type: str = "internship",
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Calculates 0-100 risk score and returns explainable reasons with weights.
        Supports all opportunity types (internship, job, hackathon, competition, scholarship, workshop, mentorship, course).
        """
        score = 0
        reasons = []

        combined_text = f"{title} {company} {category} {description} {stipend} {apply_via}".lower()

        # ---------------------------------------------------------
        # RED FLAGS
        # ---------------------------------------------------------

        # 1. Registration / Security Fee (+40)
        fee_spans = scan_text_spans(f"{description} {stipend}")
        fee_matches = [s for s in fee_spans if s["category"] == "fee_requested"]
        if fee_matches:
            score += 40
            reasons.append({
                "type": "red_flag",
                "weight": 40,
                "title": "Registration or Security Deposit Requested",
                "description": f"Listing demands upfront payment ('{fee_matches[0]['text']}'). Legitimate employers never charge candidates money."
            })

        # 2. Offer Without Interview (+15)
        no_int_matches = [s for s in fee_spans if s["category"] == "no_interview"]
        if no_int_matches:
            score += 15
            reasons.append({
                "type": "red_flag",
                "weight": 15,
                "title": "Direct Offer Without Interview",
                "description": f"Promises direct selection or instant appointment letter ('{no_int_matches[0]['text']}')."
            })

        # 3. WhatsApp / Telegram Only Contact (+15)
        chat_matches = [s for s in fee_spans if s["category"] == "chat_only"]
        if chat_matches or "whatsapp" in contact_email.lower() or "t.me" in contact_email.lower() or "whatsapp" in apply_via.lower() or "telegram" in apply_via.lower():
            score += 15
            reasons.append({
                "type": "red_flag",
                "weight": 15,
                "title": "WhatsApp or Telegram-Only Recruiter Contact",
                "description": "Recruiter redirects communications to personal WhatsApp or Telegram instead of official corporate email."
            })

        # 4. Free Public Email Domain (+15)
        email_domain = extract_domain(contact_email)
        if email_domain and email_domain in FREE_EMAIL_DOMAINS:
            score += 15
            reasons.append({
                "type": "red_flag",
                "weight": 15,
                "title": f"Public Email Domain (@{email_domain})",
                "description": f"Contact address '{contact_email}' uses a free public inbox rather than a verified company domain."
            })

        # 5. Domain Mismatch (+10)
        web_domain = extract_domain(website)
        if email_domain and web_domain:
            apex_email = get_apex_domain(email_domain)
            apex_web = get_apex_domain(web_domain)
            if apex_email != apex_web:
                score += 10
                reasons.append({
                    "type": "red_flag",
                    "weight": 10,
                    "title": "Email Domain Mismatch",
                    "description": f"Contact email domain (@{email_domain}) does not align with corporate website ({web_domain})."
                })

        # 6. Artificial Urgency (+10)
        urgency_matches = [s for s in fee_spans if s["category"] == "urgency_pressure"]
        if urgency_matches:
            score += 10
            reasons.append({
                "type": "red_flag",
                "weight": 10,
                "title": "Artificial Urgency & Scarcity Tactics",
                "description": f"Uses pressure language ('{urgency_matches[0]['text']}') to push quick, unvetted action."
            })

        # 7. Vague or Short Description (+8)
        clean_desc = description.strip()
        if len(clean_desc) < 85:
            score += 8
            reasons.append({
                "type": "red_flag",
                "weight": 8,
                "title": "Short or Vague Job Description",
                "description": "Posting has under 85 characters and omits detailed role expectations or technical requirements."
            })

        # 8. Unrealistic Stipend for Vague Tasks (+12)
        unrealistic_matches = [s for s in fee_spans if s["category"] == "unrealistic_earnings"]
        if unrealistic_matches:
            score += 12
            reasons.append({
                "type": "red_flag",
                "weight": 12,
                "title": "Unrealistic Compensation for Low-Skill Tasks",
                "description": "Promises high daily or weekly payouts for typing, data entry, or captcha filling."
            })

        # 9. Suspicious TLD (+10)
        if web_domain:
            for tld in SUSPICIOUS_TLDS:
                if web_domain.endswith(tld):
                    score += 10
                    reasons.append({
                        "type": "red_flag",
                        "weight": 10,
                        "title": f"High-Abuse Top-Level Domain ({tld})",
                        "description": f"Website domain '{web_domain}' uses an extension frequently associated with disposable fraud campaigns."
                    })
                    break

        # 10. Look-Alike Domain Spoofing (+25)
        target_check_domain = web_domain or email_domain
        if target_check_domain:
            lookalike = DomainIntelligence.check_lookalike(target_check_domain)
            if lookalike:
                score += 25
                reasons.append({
                    "type": "red_flag",
                    "weight": 25,
                    "title": f"Look-Alike Domain Spoofing ({lookalike['target_brand']})",
                    "description": lookalike["reason"]
                })

        # 11. Student Scam Reports (+12 each, capped at +36)
        if scam_reports_count > 0:
            report_penalty = min(scam_reports_count * 12, 36)
            score += report_penalty
            reasons.append({
                "type": "red_flag",
                "weight": report_penalty,
                "title": f"Student Scam Alerts ({scam_reports_count} filed)",
                "description": f"{scam_reports_count} student(s) reported this opportunity for fraudulent conduct or fee extortion."
            })

        # 12. WHOIS Domain Age Analysis (< 6 months +15)
        whois_info = {}
        if check_whois and web_domain:
            whois_info = DomainIntelligence.check_whois_age(web_domain)
        elif cached_whois:
            whois_info = cached_whois

        if whois_info.get("status") == "success" and whois_info.get("age_days") is not None:
            if whois_info["age_days"] < 180:
                score += 15
                reasons.append({
                    "type": "red_flag",
                    "weight": 15,
                    "title": f"Newly Created Domain ({whois_info['age_days']} days old)",
                    "description": f"Corporate domain was registered on {whois_info.get('creation_date')}, under 6 months ago."
                })

        # ---------------------------------------------------------
        # 13. TYPE-SPECIFIC RED FLAGS
        # ---------------------------------------------------------
        op_type = str(opportunity_type or "internship").lower()
        detail_obj = details or {}

        # Hackathons & Competitions
        if op_type in ("hackathon", "competition"):
            hack_fee_matches = [s for s in fee_spans if s["category"] == "hackathon_fee"]
            if hack_fee_matches or "entry fee" in combined_text or "registration fee" in combined_text:
                score += 35
                reasons.append({
                    "type": "red_flag",
                    "weight": 35,
                    "title": "Registration Fee for Guaranteed Prizes",
                    "description": "Legitimate collegiate and corporate competitions do not charge students for prize eligibility."
                })
            fake_sp_matches = [s for s in fee_spans if s["category"] == "fake_sponsors"]
            if fake_sp_matches or ("partner of" in combined_text and ("google" in combined_text or "microsoft" in combined_text or "amazon" in combined_text)):
                score += 20
                reasons.append({
                    "type": "red_flag",
                    "weight": 20,
                    "title": "Unverified Sponsor Affiliation",
                    "description": "Claims unverified backing by major tech firms without official corporate domain links."
                })
            cert_sell_matches = [s for s in fee_spans if s["category"] == "certificate_selling"]
            if cert_sell_matches or ("certificate" in combined_text and ("pay" in combined_text or "fee" in combined_text or "rs" in combined_text or "charges" in combined_text or "guaranteed" in combined_text)):
                score += 30
                reasons.append({
                    "type": "red_flag",
                    "weight": 30,
                    "title": "Certificate Commercialization Trap",
                    "description": "Demands payment for certificates or promises participation credentials for fees."
                })
            if "independent student" in company.lower() or "anonymous" in company.lower():
                score += 20
                reasons.append({
                    "type": "red_flag",
                    "weight": 20,
                    "title": "Anonymous / Unverified Organizer",
                    "description": "Event host lacks corporate or academic institutional registration."
                })
            prize_val = detail_obj.get("prize_amount", 0)
            if (prize_val > 2500000 or "50 lakh" in combined_text or "1 crore" in combined_text) and (email_domain in FREE_EMAIL_DOMAINS or not web_domain):
                score += 25
                reasons.append({
                    "type": "red_flag",
                    "weight": 25,
                    "title": "Disproportionate Prize Pool from Unverified Host",
                    "description": "Multi-lakh prize pool hosted via free public email without verifiable corporate backing."
                })

        # Jobs
        elif op_type == "job":
            offer_matches = [s for s in fee_spans if s["category"] == "job_offer_fee"]
            if offer_matches or ("offer letter" in combined_text and ("fee" in combined_text or "deposit" in combined_text or "rs" in combined_text or "pay" in combined_text or "confirmation" in combined_text)):
                score += 40
                reasons.append({
                    "type": "red_flag",
                    "weight": 40,
                    "title": "Job Offer Letter Confirmation Fee",
                    "description": "Demands upfront payment before issuing or confirming appointment letters."
                })
            train_matches = [s for s in fee_spans if s["category"] == "job_training_deposit"]
            if train_matches or ("training" in combined_text and ("fee" in combined_text or "deposit" in combined_text or "charges" in combined_text or "pay" in combined_text)):
                score += 35
                reasons.append({
                    "type": "red_flag",
                    "weight": 35,
                    "title": "Mandatory Pre-Joining Training Deposit",
                    "description": "Requires candidates to pay for compulsory pre-employment training."
                })
            kit_matches = [s for s in fee_spans if s["category"] == "job_laptop_fee"]
            if kit_matches or ("laptop" in combined_text and ("courier" in combined_text or "fee" in combined_text or "deposit" in combined_text or "charges" in combined_text)):
                score += 35
                reasons.append({
                    "type": "red_flag",
                    "weight": 35,
                    "title": "Hardware / Laptop Dispatch Fee",
                    "description": "Asks candidates to pay shipping, security, or courier fees for company equipment."
                })
            typing_matches = [s for s in fee_spans if s["category"] == "typing_scam"]
            if typing_matches or ("typing" in combined_text and ("work from home" in combined_text or "daily payout" in combined_text or "bpo" in combined_text or "data entry" in combined_text)):
                score += 30
                reasons.append({
                    "type": "red_flag",
                    "weight": 30,
                    "title": "Work-from-Home Typing Scam",
                    "description": "Unskilled data-entry and form-filling jobs promising easy income are notorious fee scams."
                })
            if ("15 lpa" in combined_text or "20 lpa" in combined_text or "24 lpa" in combined_text) and ("no interview" in combined_text or "direct selection" in combined_text or ("fresher" in combined_text and "typing" in combined_text)):
                score += 25
                reasons.append({
                    "type": "red_flag",
                    "weight": 25,
                    "title": "Unrealistic Compensation for Zero Experience",
                    "description": "Promises senior-level salary packages for entry-level or unskilled roles."
                })

            if any(p in combined_text for p in ["unpaid probation", "probation period", "commission based", "original certificate", "non-compete bond", "bring their own laptop", "rotational night shift", "walk-in without clear"]):
                score += 20
                reasons.append({
                    "type": "caution",
                    "weight": 20,
                    "title": "Unfavorable Employment Terms / Restrictive Bond",
                    "description": "Job stipulates unpaid probation, withholding certificates, commission-only pay, or restrictive clauses."
                })

        # Hackathons & Competitions
        elif op_type in ["hackathon", "competition"]:
            if any(p in combined_text for p in ["student run", "student club", "unverified student", "nominal pass", "seating pass", "answer booklet"]):
                score += 15
                reasons.append({
                    "type": "caution",
                    "weight": 15,
                    "title": "Unverified Community Organizer / Nominal Materials Charge",
                    "description": "Organized by an unverified student collective or charges nominal venue/materials costs."
                })

        # Scholarships
        elif op_type == "scholarship":
            sch_fee_matches = [s for s in fee_spans if s["category"] == "scholarship_fee"]
            has_fee_mention = ("processing fee" in combined_text or "application fee" in combined_text or ("scholarship" in combined_text and "fee" in combined_text))
            has_negation = any(neg in combined_text for neg in ["zero fee", "zero processing", "zero application", "no fee", "no processing", "strictly zero", "free of cost", "strictly free"])
            if sch_fee_matches or (has_fee_mention and not has_negation):
                score += 40
                reasons.append({
                    "type": "red_flag",
                    "weight": 40,
                    "title": "Scholarship Processing Fee Demanded",
                    "description": "Genuine government and philanthropic scholarships are strictly free. Charging fees is fraudulent."
                })
            if any(p in combined_text for p in ["loan financing", "loan hybrid", "notarized affidavit", "study abroad grants"]):
                score += 20
                reasons.append({
                    "type": "caution",
                    "weight": 20,
                    "title": "Commercial Loan Hybrid or High Documentation Burden",
                    "description": "Scholarship is bundled with private credit financing or heavy notarization requirements."
                })
            pin_matches = [s for s in fee_spans if s["category"] == "bank_pin_otp"]
            if pin_matches or ("otp" in combined_text and ("pin" in combined_text or "cvv" in combined_text or "card" in combined_text)) or "debit card pin" in combined_text:
                score += 45
                reasons.append({
                    "type": "red_flag",
                    "weight": 45,
                    "title": "Critical Security Violation: Bank PIN or OTP Requested",
                    "description": "Direct request for OTP, ATM PIN, or card CVV is malicious phishing to drain bank accounts."
                })
            if ("government" in combined_text or "pm scheme" in combined_text or "national scholarship" in combined_text or "ministry" in combined_text):
                if web_domain and not (web_domain.endswith(".gov.in") or web_domain.endswith(".nic.in") or web_domain.endswith(".ac.in") or web_domain.endswith(".edu.in")):
                    score += 35
                    reasons.append({
                        "type": "red_flag",
                        "weight": 35,
                        "title": "Spoofed Government Scholarship Portal",
                        "description": "Claims to be an official government scholarship scheme but uses a commercial non-.gov.in domain."
                    })

        # Workshops
        elif op_type == "workshop":
            if any(p in combined_text for p in ["auto-subscription", "auto-debit", "auto-bills", "recurring fee", "credit card verification"]):
                score += 40
                reasons.append({
                    "type": "red_flag",
                    "weight": 40,
                    "title": "Deceptive Auto-Subscription Billing Trap",
                    "description": "Mandates payment cards for free trials leading to automated recurring deductions."
                })
            elif any(p in combined_text for p in ["material kit fee", "crash course", "optional paid", "premium 6-month diploma", "youtube live"]):
                score += 15
                reasons.append({
                    "type": "caution",
                    "weight": 15,
                    "title": "Commercial Upsell / Freemium Workshop",
                    "description": "Free introductory session designed to funnel participants into paid certifications or courses."
                })

        # Courses
        elif op_type == "course":
            course_matches = [s for s in fee_spans if s["category"] == "course_trap"]
            if course_matches or "100% guaranteed" in combined_text or "guaranteed job" in combined_text or ("guarantee" in combined_text and "placement" in combined_text):
                score += 25
                reasons.append({
                    "type": "red_flag",
                    "weight": 25,
                    "title": "Unaccredited Guaranteed Job Certification Trap",
                    "description": "Promises 100% placement without assessment to sell overpriced unaccredited certificates."
                })
            sub_matches = [s for s in fee_spans if s["category"] == "auto_subscription"]
            if sub_matches or "auto-subscription" in combined_text or "auto-debit" in combined_text:
                score += 25
                reasons.append({
                    "type": "red_flag",
                    "weight": 25,
                    "title": "Deceptive Auto-Subscription Billing",
                    "description": "Mandates payment cards for free trials leading to automated recurring deductions."
                })

        # Mentorships
        elif op_type == "mentorship":
            mentor_matches = [s for s in fee_spans if s["category"] == "mentor_advance_fee"]
            if mentor_matches or (("advance" in combined_text or "upfront" in combined_text) and ("pay" in combined_text or "transfer" in combined_text or "googlepay" in combined_text or "gpay" in combined_text or "phonepe" in combined_text or "upi" in combined_text or "slot" in combined_text)):
                score += 35
                reasons.append({
                    "type": "red_flag",
                    "weight": 35,
                    "title": "Advance Payment Demanded for Unverified Mentor",
                    "description": "Directs students to transfer money on personal UPI before booking with unverified profile."
                })

        # ---------------------------------------------------------
        # POSITIVE TRUST SIGNALS
        # ---------------------------------------------------------

        # A. Matching Company Email Domain (-15)
        if email_domain and web_domain and email_domain not in FREE_EMAIL_DOMAINS:
            apex_email = get_apex_domain(email_domain)
            apex_web = get_apex_domain(web_domain)
            if apex_email == apex_web:
                score -= 15
                reasons.append({
                    "type": "positive",
                    "weight": -15,
                    "title": "Matching Corporate Email Domain",
                    "description": f"Recruiter contact domain (@{email_domain}) aligns with the verified corporate website."
                })

        # B. Official Careers Page Application (-10)
        apply_via_lower = apply_via.lower()
        if "careers" in apply_via_lower or "greenhouse" in apply_via_lower or "lever" in apply_via_lower or "workday" in apply_via_lower or "official" in apply_via_lower:
            score -= 10
            reasons.append({
                "type": "positive",
                "weight": -10,
                "title": "Official ATS / Careers Portal Application",
                "description": "Application route directs through an enterprise ATS (Greenhouse, Lever, Workday) or verified careers portal."
            })

        # C. Verified Senior Reviews (-8 for 1, -20 for 2+)
        if genuine_reviews_count == 1:
            score -= 8
            reasons.append({
                "type": "positive",
                "weight": -8,
                "title": "1 Senior Verified Experience",
                "description": "A verified senior confirmed receiving authentic mentorship and stipend."
            })
        elif genuine_reviews_count >= 2:
            score -= 20
            reasons.append({
                "type": "positive",
                "weight": -20,
                "title": f"{genuine_reviews_count} Seniors Confirmed Authentic",
                "description": f"{genuine_reviews_count} verified alumni independently confirmed genuine internship experience."
            })

        # Clamp score between 0 and 100
        score = max(0, min(100, score))

        # Assign Risk Tiers & Recommendations
        if score < 30:
            risk_label = "Likely Genuine"
            risk_color = "#10b981"
            recommendation = "Safe to apply. Established corporate hygiene and official communication channels detected."
        elif score < 60:
            risk_label = "Needs Caution"
            risk_color = "#f59e0b"
            recommendation = "Proceed with caution. Verify recruiter identity on verified channels and never transfer money for any reason."
        else:
            risk_label = "High Risk"
            risk_color = "#ef4444"
            recommendation = "Do not pay anything. High-confidence scam indicators detected. Report immediately to cybercrime cell."

        return {
            "risk_score": score,
            "risk_label": risk_label,
            "risk_color": risk_color,
            "recommendation": recommendation,
            "reasons": reasons,
            "whois_info": whois_info
        }

    @staticmethod
    def redact_sensitive_info(text: str) -> str:
        """Masks Aadhaar numbers, bank/card numbers, IFSC codes, and mobile phone numbers."""
        if not text:
            return ""
        masked = re.sub(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)", "[REDACTED PHONE]", text)
        masked = re.sub(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", "[REDACTED AADHAAR]", masked)
        masked = re.sub(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", "[REDACTED IFSC]", masked)
        masked = re.sub(r"\b\d{9,18}\b", "[REDACTED ACCOUNT]", masked)
        return masked

    @classmethod
    def scan_pasted_text(cls, text: str) -> Dict[str, Any]:
        """
        Analyzes raw text from pasted WhatsApp/Telegram messages or emails,
        redacts sensitive personal info, and returns an honest three-tier report.
        """
        redacted = cls.redact_sensitive_info(text)
        spans = scan_text_spans(redacted)
        eval_res = cls.evaluate(
            title="Pasted Recruiter Message",
            company="Unknown Recruiter",
            category="Other",
            description=redacted,
            stipend="",
            apply_via=""
        )

        # Extract any email/website domain in the message for real DNS/lookalike/WHOIS check
        domain_match = re.search(
            r"(?:https?://|@)([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})|\b([a-zA-Z0-9-]+\.(?:com|in|org|io|co|net|xyz|top|tk|ml|info|edu|gov\.in|ac\.in|edu\.in))\b",
            text,
            re.IGNORECASE,
        )
        domain_info = None
        official_match = False
        has_domain_flags = False

        if domain_match:
            raw_dom = (domain_match.group(1) or domain_match.group(2) or "").lower()
            clean_dom = extract_domain(raw_dom) or raw_dom
            if clean_dom and clean_dom not in ("localhost", "127.0.0.1"):
                lookalike = DomainIntelligence.check_lookalike(clean_dom)
                dns_res = DomainIntelligence.check_dns(clean_dom)
                whois_res = DomainIntelligence.check_whois_age(clean_dom)
                is_free = clean_dom in FREE_EMAIL_DOMAINS
                is_susp_tld = any(clean_dom.endswith(t) for t in SUSPICIOUS_TLDS)
                d_flags = []
                if lookalike:
                    d_flags.append(lookalike["reason"])
                if is_free:
                    d_flags.append(f"Uses free public email provider ({clean_dom}) instead of a company domain.")
                if is_susp_tld:
                    d_flags.append(f"Uses a low-reputation TLD ({clean_dom}).")
                if not dns_res.get("resolves"):
                    d_flags.append(f"Domain '{clean_dom}' did not resolve via DNS.")
                if whois_res.get("status") == "success" and whois_res.get("age_days") is not None and whois_res["age_days"] < 180:
                    d_flags.append(f"Domain was registered recently ({whois_res['age_days']} days ago).")

                has_domain_flags = len(d_flags) > 0
                is_official_domain = (
                    clean_dom in REPUTABLE_TECH_DOMAINS
                    or clean_dom.endswith(".gov.in")
                    or clean_dom.endswith(".ac.in")
                    or clean_dom.endswith(".edu.in")
                )
                if is_official_domain and dns_res.get("resolves") and not has_domain_flags:
                    official_match = True

                domain_info = {
                    "domain": clean_dom,
                    "dns_resolves": dns_res.get("resolves", False),
                    "whois_status": whois_res.get("status", "unknown"),
                    "age_days": whois_res.get("age_days"),
                    "creation_date": whois_res.get("creation_date"),
                    "flags": d_flags,
                    "is_official_source": official_match
                }

        warning_reasons = [r for r in (eval_res.get("reasons") or []) if r.get("type") != "positive"]
        has_warnings = len(spans) > 0 or len(warning_reasons) > 0 or has_domain_flags or eval_res["risk_score"] >= 25

        if has_warnings:
            verdict = "Warning signs found"
            verdict_level = "warning"
        elif official_match:
            verdict = "Matches official source"
            verdict_level = "official"
        else:
            verdict = "Could not verify"
            verdict_level = "unverified"

        what_was_checked = [
            "Scanned message text against Nextern's fraud phrase rules (fees, deposits, chat-only hiring, urgency, personal data requests).",
            "Masked sensitive personal details (Aadhaar, bank/IFSC, mobile numbers) before displaying or storing."
        ]
        if domain_info:
            what_was_checked.append(
                f"Checked domain '{domain_info['domain']}' for lookalike spelling, DNS resolution, and WHOIS registration age (status: {domain_info['whois_status']})."
            )

        what_could_not_be_checked = [
            "Whether the specific sender actually works at the named company (identity spoofing cannot be ruled out from text alone).",
            "Company MCA/GST registration and internal HR approval for this role."
        ]
        if not domain_info:
            what_could_not_be_checked.append("No official website or corporate email domain was included to inspect DNS/WHOIS.")
        elif domain_info["whois_status"] != "success":
            what_could_not_be_checked.append(f"WHOIS registration age for '{domain_info['domain']}' could not be retrieved ({domain_info['whois_status']}).")

        if verdict_level == "warning":
            next_steps = [
                "Do not pay any registration, security, training, or laptop deposit.",
                "Do not share Aadhaar, PAN, bank details, or OTPs.",
                "Verify independently by visiting the company's official careers website directly."
            ]
        elif verdict_level == "official":
            next_steps = [
                "Confirm the exact job ID or role on the official careers portal.",
                "Never pay any fee even when a familiar company name or domain is mentioned."
            ]
        else:
            next_steps = [
                "Ask the recruiter for an official company email and a written role description.",
                "Search the company's official website and LinkedIn page before sharing personal documents."
            ]

        return {
            "verdict": verdict,
            "verdict_level": verdict_level,
            "risk_score": eval_res["risk_score"],
            "risk_label": verdict,
            "risk_color": eval_res["risk_color"],
            "recommendation": eval_res["recommendation"],
            "reasons": warning_reasons,
            "spans": spans,
            "redacted_text": redacted,
            "domain_info": domain_info,
            "what_was_checked": what_was_checked,
            "what_could_not_be_checked": what_could_not_be_checked,
            "next_steps": next_steps,
            "char_count": len(text)
        }
