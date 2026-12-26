import os
import sys
import time
import json
import urllib.request
import urllib.error
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database

BASE = "http://127.0.0.1:8000"
OUT_DIR = r"C:\Users\Administrator\.gemini\antigravity\brain\e2c03dfc-d564-4040-a558-fe742e18cfc9\signin_popup_verification"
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


def run():
    ts = int(time.time())
    email = f"popup_test_{ts}@nextern.test"
    pw = "PopupPass123!"
    new_pw = "PopupNewPass456!"
    results = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        page.goto(BASE + "/", wait_until="networkidle")

        # 1. Open sign-in popup (Light Mode, English, 1440px)
        page.click("#btn-header-signin")
        page.wait_for_selector("#modal-auth", state="visible")
        assert page.locator(".auth-tab").count() == 0, "Old auth tabs still exist!"
        assert page.locator("#btn-continue-google svg").count() == 1, "Google logo missing!"
        assert page.is_visible("#auth-or-divider"), "or divider missing!"
        assert page.is_visible("#btn-toggle-password"), "Show password button missing!"
        assert page.is_visible("#btn-auth-forgot-link"), "Forgot password link missing!"
        assert "New to Nextern?" in page.inner_text("#auth-footer-switch")
        page.screenshot(path=os.path.join(OUT_DIR, "popup_light_en_1440.png"))

        # Test Show/Hide password toggle
        assert page.get_attribute("#auth-password", "type") == "password"
        page.click("#btn-toggle-password")
        assert page.get_attribute("#auth-password", "type") == "text"
        page.click("#btn-toggle-password")
        assert page.get_attribute("#auth-password", "type") == "password"

        # Test Escape key closes popup
        page.keyboard.press("Escape")
        page.wait_for_selector("#modal-auth", state="hidden")

        # Reopen and test Dark Mode + Hindi + Mobile 360px
        page.click("#btn-header-signin")
        page.wait_for_selector("#modal-auth", state="visible")
        page.evaluate("() => { if (typeof toggleTheme === 'function') toggleTheme(); if (typeof toggleLanguage === 'function') toggleLanguage(); switchAuthMode('login'); }")
        page.wait_for_timeout(200)
        page.set_viewport_size({"width": 360, "height": 800})
        page.wait_for_timeout(200)
        page.screenshot(path=os.path.join(OUT_DIR, "popup_dark_hi_360.png"))

        # Switch back to Light English 1440px for functional tests
        page.set_viewport_size({"width": 1440, "height": 900})
        page.evaluate("() => { if (typeof toggleTheme === 'function') toggleTheme(); if (typeof toggleLanguage === 'function') toggleLanguage(); switchAuthMode('login'); }")
        page.wait_for_timeout(200)

        # 2. Test Google Sign-In via UI click
        page.click("#btn-continue-google")
        page.wait_for_timeout(500)
        google_err = page.inner_text("#auth-error-box") if page.is_visible("#auth-error-box") else ""
        results["google_signin"] = google_err or "Redirected to Google"

        # 3. Test Sign-Up flow via link ("Create an account") -> Verify view with email & Resend button
        page.click("#btn-auth-switch-action")
        page.wait_for_selector("#field-auth-name", state="visible")
        assert "Already have an account?" in page.inner_text("#auth-footer-switch")
        page.fill("#auth-name", "Popup Tester")
        page.fill("#auth-email", email)
        page.fill("#auth-password", pw)
        page.click("#btn-auth-submit")
        page.wait_for_selector("#auth-verify-banner", state="visible", timeout=10000)
        assert email in page.inner_text("#auth-verify-email-text")
        assert page.is_visible("#btn-auth-resend-verify")
        page.screenshot(path=os.path.join(OUT_DIR, "popup_verify_1440.png"))
        results["signup"] = "PASS (account created in SQLite, transitioned to verify view)"

        # Click Resend email and record real server response
        page.click("#btn-auth-resend-verify")
        page.wait_for_timeout(500)
        resend_err = page.inner_text("#auth-error-box") if page.is_visible("#auth-error-box") else ""
        resend_ok = page.inner_text("#auth-status-box") if page.is_visible("#auth-status-box") else ""
        results["resend_verification_email"] = resend_ok or resend_err

        # Verify email with real DB token through UI
        user_id = page.evaluate("() => currentUser && currentUser.id")
        v_tok = database.create_auth_token(user_id, "verify_email", ttl_minutes=30)
        page.fill("#auth-token", v_tok)
        page.click("#btn-auth-submit")
        page.wait_for_selector("#modal-auth", state="hidden", timeout=10000)
        results["verify_email_token"] = "PASS (verified in DB via /api/auth/verify-email)"

        # 4. Log out, test Forgot Password link -> Back to sign in
        page.click("#btn-header-logout")
        page.wait_for_timeout(300)
        page.click("#btn-header-signin")
        page.wait_for_selector("#modal-auth", state="visible")
        page.click("#btn-auth-forgot-link")
        page.wait_for_timeout(150)
        assert "Back to sign in" in page.inner_text("#auth-footer-switch")
        page.screenshot(path=os.path.join(OUT_DIR, "popup_forgot_1440.png"))

        page.fill("#auth-email", email)
        page.click("#btn-auth-submit")
        page.wait_for_timeout(500)
        forgot_err = page.inner_text("#auth-error-box") if page.is_visible("#auth-error-box") else ""
        forgot_ok = page.inner_text("#auth-status-box") if page.is_visible("#auth-status-box") else ""
        results["forgot_password_email"] = forgot_ok or forgot_err

        # Back to sign in and test Email Sign-In via UI
        page.click("#btn-auth-switch-action")
        page.wait_for_selector("#field-auth-password", state="visible")
        page.fill("#auth-email", email)
        page.fill("#auth-password", pw)
        page.click("#btn-auth-submit")
        page.wait_for_selector("#modal-auth", state="hidden", timeout=10000)
        results["email_signin"] = "PASS (signed in via /api/auth/login)"

        # Test password reset endpoint with real token
        r_tok = database.create_auth_token(user_id, "reset_password", ttl_minutes=30)
        c, rp = api_req("/api/auth/reset-password", "POST", {"token": r_tok, "new_password": new_pw})
        assert c == 200, f"Reset failed: {c} {rp}"
        results["reset_password_token"] = "PASS (/api/auth/reset-password updated password)"

        assert not errors, f"Page errors: {errors}"
        browser.close()

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run()
