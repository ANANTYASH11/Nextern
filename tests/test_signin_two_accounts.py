import os
import sys
import time
import requests
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import database

BASE = 'http://localhost:8000'
ts = int(time.time())
email_a = f'acct_a_{ts}@example.com'
email_b = f'acct_b_{ts}@example.com'
pw_a = 'StrongPassA1!'
pw_a_new = 'NewPassA2!'
pw_b = 'StrongPassB1!'

# 1. Admin role must be blocked at sign-up (403)
r_admin = requests.post(f'{BASE}/api/auth/register', json={
    'email': f'bad_admin_{ts}@example.com', 'password': pw_a, 'full_name': 'Bad Admin', 'role': 'admin'
})
assert r_admin.status_code == 403, f'Expected 403 for admin signup, got {r_admin.status_code}'

# 2. Sign up Account A (student) & Account B (recruiter)
reg_a = requests.post(f'{BASE}/api/auth/register', json={
    'email': email_a, 'password': pw_a, 'full_name': 'Account A Student', 'role': 'student'
})
assert reg_a.status_code == 200, reg_a.text
tok_a = reg_a.json()['token']
uid_a = reg_a.json()['user']['id']
assert reg_a.json()['user']['role'] == 'student'
assert reg_a.json()['user']['email_verified'] == 0

reg_b = requests.post(f'{BASE}/api/auth/register', json={
    'email': email_b, 'password': pw_b, 'full_name': 'Account B Recruiter', 'role': 'recruiter'
})
assert reg_b.status_code == 200, reg_b.text
tok_b = reg_b.json()['token']
assert reg_b.json()['user']['role'] == 'recruiter'

# 3. Email verification using real single-use token
v_tok = database.create_auth_token(uid_a, 'verify_email', ttl_minutes=30)
v_res = requests.post(f'{BASE}/api/auth/verify-email', json={'token': v_tok})
assert v_res.status_code == 200 and v_res.json()['user']['email_verified'] == 1
# Single-use: reusing token fails with 400
assert requests.post(f'{BASE}/api/auth/verify-email', json={'token': v_tok}).status_code == 400

# 4. Password reset using real single-use token
r_tok = database.create_auth_token(uid_a, 'reset_password', ttl_minutes=30)
rp_res = requests.post(f'{BASE}/api/auth/reset-password', json={'token': r_tok, 'new_password': pw_a_new})
assert rp_res.status_code == 200
# Old password fails (401), new password succeeds (200)
assert requests.post(f'{BASE}/api/auth/login', json={'email': email_a, 'password': pw_a}).status_code == 401
login_a = requests.post(f'{BASE}/api/auth/login', json={'email': email_a, 'password': pw_a_new})
assert login_a.status_code == 200
tok_a = login_a.json()['token']

# 5. Two-account data isolation
requests.post(f'{BASE}/api/tracker/save/1', headers={'Authorization': f'Bearer {tok_a}'})
requests.post(f'{BASE}/api/tracker/applications', headers={'Authorization': f'Bearer {tok_a}'}, json={
    'listing_id': 1, 'status': 'applied', 'notes': 'Account A private note'
})
saved_a = requests.get(f'{BASE}/api/tracker/saved', headers={'Authorization': f'Bearer {tok_a}'}).json()['saved_listing_ids']
saved_b = requests.get(f'{BASE}/api/tracker/saved', headers={'Authorization': f'Bearer {tok_b}'}).json()['saved_listing_ids']
apps_b = requests.get(f'{BASE}/api/tracker/applications', headers={'Authorization': f'Bearer {tok_b}'}).json()
assert 1 in saved_a, 'Account A should see its saved item'
assert 1 not in saved_b, 'Account B must NOT see Account A saved item'
assert len(apps_b) == 0, 'Account B must NOT see Account A applications'

# 6. Google OAuth honest 503 when unset
assert requests.get(f'{BASE}/api/auth/google', allow_redirects=False).status_code == 503

# 7. Playwright UI test: sign-in form, show password, stay signed in after refresh, logout
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    errors = []
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(f'{BASE}/internships', wait_until='networkidle')
    page.wait_for_timeout(1000)
    if page.locator('#cookie-consent-bar button').count() > 0:
        page.locator('#cookie-consent-bar button').last.click()
        page.wait_for_timeout(3800)

    page.locator('#btn-header-signin').click()
    page.wait_for_timeout(250)
    # Test Show/Hide password toggle
    page.locator('#auth-password').fill(pw_a_new)
    page.locator('#btn-toggle-password').click()
    assert page.locator('#auth-password').get_attribute('type') == 'text'
    page.screenshot(path='scratch/signin_modal_1440.png')

    # Sign in as Account A
    page.locator('#auth-email').fill(email_a)
    page.locator('#btn-auth-submit').click()
    page.wait_for_timeout(900)
    assert page.locator('#header-user-pill').is_visible()

    # Reload and confirm session persists
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(900)
    assert page.locator('#header-user-pill').is_visible(), 'Session should persist after refresh'
    page.screenshot(path='scratch/signin_logged_in_1440.png')

    # Log out
    page.locator('#btn-header-logout').click()
    page.wait_for_timeout(400)
    assert page.locator('#btn-header-signin').is_visible(), 'Should show Sign in after logout'

    browser.close()
    print('All Sign-In, Verification, Reset, Logout, and 2-Account Isolation tests passed! errors:', errors)
