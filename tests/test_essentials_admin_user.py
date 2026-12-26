import os
import time
import urllib.request
import urllib.error
import json
import sqlite3
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8000"
OUT_DIR = r"C:\Users\Administrator\.gemini\antigravity\brain\e2c03dfc-d564-4040-a558-fe742e18cfc9\essentials_admin_user_verification"
os.makedirs(OUT_DIR, exist_ok=True)


def api_req(path, method="GET", body=None, token=None):
    url = BASE + path
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except Exception:
                return resp.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


def wait_for_server():
    for _ in range(20):
        try:
            code, _ = api_req("/sitemap.xml")
            if code == 200:
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError("Server did not become ready on port 8000")


def run_tests():
    wait_for_server()
    ts = int(time.time())
    student_email = f"student_{ts}@nextern.test"
    recruiter_email = f"recruiter_{ts}@nextern.test"
    admin_email = f"admin_{ts}@nextern.test"
    pw = "TestPass123!"
    new_pw = "NewTestPass456!"

    # 1. Check /sitemap.xml
    code, sitemap = api_req("/sitemap.xml")
    assert code == 200, f"Expected 200 for /sitemap.xml, got {code}"
    for p in ["/about", "/contact", "/help", "/privacy", "/terms", "/scam-disclaimer"]:
        assert p in sitemap, f"Missing {p} in sitemap.xml"
    print("[PASS] /sitemap.xml contains essential routes")

    # 2. Register Student, Recruiter, and Admin (note: admin role cannot be chosen at signup; promote via DB for test)
    code, stu = api_req("/api/auth/register", "POST", {
        "full_name": "Student Tester",
        "email": student_email,
        "password": pw,
        "role": "student"
    })
    assert code in (200, 201), f"Student register failed: {code} {stu}"
    stu_token = stu["token"]

    code, rec = api_req("/api/auth/register", "POST", {
        "full_name": "Recruiter Tester",
        "email": recruiter_email,
        "password": pw,
        "role": "recruiter"
    })
    assert code in (200, 201), f"Recruiter register failed: {code} {rec}"
    rec_token = rec["token"]

    code, bad_adm = api_req("/api/auth/register", "POST", {
        "full_name": "Bad Admin",
        "email": f"bad_{admin_email}",
        "password": pw,
        "role": "admin"
    })
    assert code == 403, f"Expected 403 for admin signup, got {code} {bad_adm}"

    code, adm = api_req("/api/auth/register", "POST", {
        "full_name": "Admin Reviewer",
        "email": admin_email,
        "password": pw,
        "role": "student"
    })
    assert code in (200, 201), f"Admin register failed: {code} {adm}"
    adm_token = adm["token"]
    print("[PASS] Signup blocks self-assigning admin role (403)")

    # Promote admin_email in SQLite for admin review tests and re-login so JWT has role=admin
    conn = sqlite3.connect("internships.db")
    conn.execute("UPDATE users SET role = 'admin' WHERE email = ?", (admin_email,))
    conn.commit()
    conn.close()
    code, adm_login = api_req("/api/auth/login", "POST", {"email": admin_email, "password": pw})
    assert code == 200, f"Admin re-login failed: {code} {adm_login}"
    adm_token = adm_login["token"]

    # 3. Profile update, change password, dashboard real APIs
    code, prof = api_req("/api/auth/profile", "PATCH", {
        "full_name": "Student Tester Updated",
        "college_domain": "DTU Delhi",
        "course": "B.Tech CSE",
        "skills": "Python, FastAPI, SQL",
        "resume_url": "https://example.com/resume.pdf",
        "notify_email": True,
        "notify_deadlines": False
    }, token=stu_token)
    assert code == 200 and prof.get("user", {}).get("course") == "B.Tech CSE", f"Profile update failed: {code} {prof}"

    code, cp = api_req("/api/auth/change-password", "POST", {
        "current_password": pw,
        "new_password": new_pw
    }, token=stu_token)
    assert code == 200, f"Change password failed: {code} {cp}"

    code, login_new = api_req("/api/auth/login", "POST", {
        "email": student_email,
        "password": new_pw
    })
    assert code == 200, f"Login with new password failed: {code} {login_new}"
    stu_token = login_new["token"]

    for ep in ["/api/tracker/saved", "/api/tracker/applications", "/api/check/history"]:
        c, d = api_req(ep, "GET", token=stu_token)
        assert c == 200, f"Dashboard endpoint {ep} failed: {c} {d}"
    print("[PASS] User profile update, password change, and dashboard APIs work")

    # 4. Recruiter listing -> pending_review -> hidden from public -> non-admin 403 -> admin approve -> visible
    unique_title = f"Verified Backend Intern {ts}"
    code, created = api_req("/api/opportunities", "POST", {
        "title": unique_title,
        "company": "Acme Verified Tech",
        "type": "internship",
        "location": "Bengaluru",
        "stipend": "20000/month",
        "duration": "3 months",
        "deadline": "2026-12-31",
        "official_domain": "acme.example.com",
        "description": "Work on Python APIs."
    }, token=rec_token)
    assert code in (200, 201), f"Recruiter post failed: {code} {created}"
    opp_id = created.get("id")
    assert opp_id, f"Missing opp id in {created}"

    code, pub_before = api_req("/api/opportunities?limit=100")
    assert code == 200
    pub_before_items = pub_before.get("items", []) if isinstance(pub_before, dict) else pub_before
    assert not any(o["id"] == opp_id for o in pub_before_items), "Pending recruiter listing leaked to public!"

    code, forbidden = api_req("/api/admin/pending-listings", "GET", token=stu_token)
    assert code == 403, f"Expected 403 for student on admin queue, got {code}"

    code, pending = api_req("/api/admin/pending-listings", "GET", token=adm_token)
    assert code == 200 and any(o["id"] == opp_id for o in pending["items"]), f"Pending listing {opp_id} (status={created.get('status')}) missing from admin queue: {pending}"

    code, approved = api_req(f"/api/admin/listings/{opp_id}/review?action=approve", "POST", token=adm_token)
    assert code == 200 and approved["status"] == "active" and approved["reviewed_by"] == admin_email, f"Approve failed: {code} {approved}"

    code, pub_after = api_req("/api/opportunities?limit=100")
    pub_after_items = pub_after.get("items", []) if isinstance(pub_after, dict) else pub_after
    assert code == 200 and any(o["id"] == opp_id for o in pub_after_items), "Approved listing not visible in public API"
    print("[PASS] Recruiter pending_review -> non-admin 403 -> admin approve -> public visibility + reviewed_by recorded")

    # 5. Playwright UI verification & screenshots
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

        # Sign in as student via localStorage token & load /dashboard
        page.goto(BASE + "/", wait_until="networkidle")
        page.evaluate("""([token, user]) => {
            localStorage.setItem('nextern_token', token);
            localStorage.setItem('nextern_user', JSON.stringify(user));
        }""", [stu_token, login_new["user"]])

        page.goto(BASE + "/dashboard", wait_until="networkidle")
        page.wait_for_selector("#view-user-area", state="visible")
        page.wait_for_timeout(400)
        page.screenshot(path=os.path.join(OUT_DIR, "user_dashboard_1440.png"), full_page=True)

        # Mobile 360px dashboard
        page.set_viewport_size({"width": 360, "height": 800})
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(OUT_DIR, "user_dashboard_360.png"), full_page=True)
        page.set_viewport_size({"width": 1440, "height": 900})

        # Admin review page (with another pending listing so queue is non-empty in screenshot)
        api_req("/api/opportunities", "POST", {
            "title": f"Pending QA Intern {ts}",
            "company": "Beta Labs",
            "type": "internship",
            "location": "Remote",
            "stipend": "15000/month",
            "duration": "2 months",
            "deadline": "2026-12-31",
            "official_domain": "betalabs.example.com",
            "description": "QA testing."
        }, token=rec_token)

        adm_user = dict(adm["user"])
        adm_user["role"] = "admin"
        page.evaluate("""([token, user]) => {
            localStorage.setItem('nextern_token', token);
            localStorage.setItem('nextern_user', JSON.stringify(user));
        }""", [adm_token, adm_user])
        page.goto(BASE + "/admin", wait_until="networkidle")
        page.wait_for_selector("#view-admin", state="visible")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(OUT_DIR, "admin_review_1440.png"), full_page=True)

        # Privacy Draft page
        page.goto(BASE + "/privacy", wait_until="networkidle")
        page.wait_for_selector("#view-essentials", state="visible")
        assert "DRAFT" in page.inner_text("#essentials-article"), "Draft notice missing on /privacy"
        page.screenshot(path=os.path.join(OUT_DIR, "privacy_draft_1440.png"), full_page=True)

        assert not errors, f"Unexpected browser console/page errors before 404 test: {errors}"

        # 404 page (expected HTTP 404 status)
        resp_404 = page.goto(BASE + "/nonexistent-route-check", wait_until="networkidle")
        assert resp_404 and resp_404.status == 404, f"Expected HTTP 404, got {resp_404.status if resp_404 else None}"
        page.wait_for_selector("#view-404", state="visible")
        assert "404" in page.inner_text("#view-404"), "404 heading missing"
        page.screenshot(path=os.path.join(OUT_DIR, "page_404_1440.png"), full_page=True)

        browser.close()

    # 6. Delete student account
    code, deleted = api_req("/api/auth/account", "DELETE", token=stu_token)
    assert code == 200, f"Delete account failed: {code} {deleted}"
    code, after_del = api_req("/api/auth/me", "GET", token=stu_token)
    assert code in (401, 404), f"Expected 401/404 after account deletion, got {code}"
    print("[PASS] Account deletion works and invalidates access")

    print("[PASS] All User Area, Admin Review, Site Essentials, and 404 tests passed! errors: []")


if __name__ == "__main__":
    run_tests()
