import json
import os
import sys
import time
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from routers.neer_chat import detect_student_language, _run_listing_checks

BASE = 'http://localhost:8000'

with open(os.path.join(os.path.dirname(__file__), 'neer_30_questions.json'), 'r', encoding='utf-8') as f:
    QUESTIONS = json.load(f)

assert len(QUESTIONS) == 30, f'Expected 30 questions, got {len(QUESTIONS)}'

# 1. Verify language detection & RiskEngine check across all 30 questions
for item in QUESTIONS:
    detected = detect_student_language(item['q'])
    assert detected == item['lang'], f"Q{item['id']} expected {item['lang']}, got {detected}"
    chk = _run_listing_checks(item['q'])
    score = (chk.get('scan') or {}).get('risk_score', 0)
    assert isinstance(score, int)

print('All 30 EN/HI/Hinglish language & risk-check assertions passed.')

# 2. Verify logged-out rejection (401)
r_unauth = requests.post(f'{BASE}/api/chat/neer', json={'message': QUESTIONS[0]['q']})
assert r_unauth.status_code == 401, f'Expected 401 when logged out, got {r_unauth.status_code}'

# 3. Register user & test authenticated /api/chat/neer + rate limit (15 req / 60s)
email = f'neer_test_{int(time.time())}@example.com'
reg = requests.post(f'{BASE}/api/auth/register', json={
    'email': email, 'password': 'Password123!', 'full_name': 'Neer Tester'
})
assert reg.status_code == 200, reg.text
headers = {'Authorization': f'Bearer {reg.json()["token"]}'}

has_key = bool(os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY') or os.environ.get('OPENAI_API_KEY'))
statuses = []
for i in range(16):
    resp = requests.post(f'{BASE}/api/chat/neer', headers=headers, json={'message': QUESTIONS[i]['q']})
    statuses.append(resp.status_code)
    if i < 15:
        if has_key:
            assert resp.status_code == 200, f'Q{i+1} expected 200, got {resp.status_code}: {resp.text}'
            assert len(resp.json().get('reply', '').strip()) > 0
        else:
            assert resp.status_code == 503, f'Q{i+1} expected honest 503 without API key, got {resp.status_code}'
    else:
        assert resp.status_code == 429, f'16th request should hit rate limit 429, got {resp.status_code}'

print('Authenticated endpoint + rate-limit statuses (16 requests):', statuses)
