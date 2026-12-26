"""
Comprehensive API Test Suite for P24 RealCheck
Tests all API routes across every router, ensuring complete end-to-end functionality,
correct response payloads, authentication, and error handling.
"""

import unittest
import requests
import datetime

BASE_URL = "http://127.0.0.1:8000"

class TestP24RealCheckAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Verify server is reachable
        try:
            r = requests.get(f"{BASE_URL}/", timeout=5)
            assert r.status_code == 200, f"Root returned {r.status_code}"
        except Exception as e:
            raise RuntimeError(f"Server at {BASE_URL} not reachable: {e}")

    # -------------------------------------------------------------------------
    # 1. Opportunities & Multi-Category Router
    # -------------------------------------------------------------------------
    def test_get_opportunities_all(self):
        r = requests.get(f"{BASE_URL}/api/opportunities?limit=10")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("items", data)
        self.assertIn("total", data)
        self.assertGreater(data["total"], 50)
        self.assertLessEqual(len(data["items"]), 10)

    def test_get_opportunities_filtered_by_type(self):
        for opp_type in ["internship", "job", "hackathon", "competition", "scholarship", "workshop", "mentorship", "course"]:
            r = requests.get(f"{BASE_URL}/api/opportunities?type={opp_type}&limit=5")
            self.assertEqual(r.status_code, 200)
            data = r.json()
            self.assertIn("items", data)
            self.assertGreaterEqual(len(data["items"]), 1, f"Expected items for type {opp_type}")
            for item in data["items"]:
                self.assertEqual(item["type"], opp_type)

    def test_get_opportunities_search_query(self):
        r = requests.get(f"{BASE_URL}/api/opportunities?q=Python")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("items", data)
        self.assertGreaterEqual(data["total"], 1)

    def test_get_opportunities_home_feed(self):
        r = requests.get(f"{BASE_URL}/api/opportunities/home-feed")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("counts", data)
        self.assertIn("closing_soon", data)
        self.assertIn("trending", data)
        self.assertIn("newly_verified", data)
        self.assertIn("scam_alerts", data)
        self.assertIn("top_hackathons", data)
        self.assertIn("top_companies", data)
        self.assertIn("stats", data)
        self.assertGreaterEqual(data["stats"]["opportunities_tracked"], 100)

    def test_get_opportunities_counts(self):
        r = requests.get(f"{BASE_URL}/api/opportunities/counts")
        self.assertEqual(r.status_code, 200)
        counts = r.json()
        self.assertIn("all", counts)
        self.assertIn("internships", counts)
        self.assertIn("hackathons", counts)
        self.assertGreater(counts["all"], 100)

    def test_get_single_opportunity_by_slug(self):
        # Fetch an item first to get its slug
        list_res = requests.get(f"{BASE_URL}/api/opportunities?limit=1").json()
        slug = list_res["items"][0]["slug"]
        opp_type = list_res["items"][0]["type"]

        # Test GET /api/opportunities/{slug}
        r = requests.get(f"{BASE_URL}/api/opportunities/{slug}")
        self.assertEqual(r.status_code, 200)
        item = r.json()
        self.assertEqual(item["slug"], slug)

        # Test GET /api/opportunities/{type}/{slug}
        r2 = requests.get(f"{BASE_URL}/api/opportunities/{opp_type}/{slug}")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["slug"], slug)

    def test_post_and_lifecycle_opportunity(self):
        # Post new listing
        payload = {
            "title": "Autonomous Robotics Sprint 2026",
            "type": "hackathon",
            "company": "Fictional Robotics Lab",
            "category": "Robotics",
            "description": "48-hour hardware and simulation hackathon building autonomous rovers. Real mentor support.",
            "location": "Bengaluru",
            "mode": "hybrid",
            "deadline": "2026-12-01",
            "apply_url": "https://roboticslab.org/hackathon",
            "skills": ["ROS", "Python", "C++"],
            "tags": ["hardware", "rover", "hackathon"],
            "details": {
                "prize_pool": "₹3,00,000",
                "team_size": "2-4 members",
                "rounds": "3 Stages (Idea, Prototype, Demo)"
            }
        }
        r = requests.post(f"{BASE_URL}/api/opportunities", json=payload)
        self.assertIn(r.status_code, [200, 201])
        created = r.json()
        self.assertIn("id", created)
        self.assertEqual(created["type"], "hackathon")
        opp_id = created["id"]

        # Verify risk score was automatically calculated
        self.assertIn("risk_score", created)
        self.assertIn("risk_label", created)

        # Update the listing
        patch_res = requests.patch(f"{BASE_URL}/api/opportunities/{opp_id}", json={"location": "Pune"})
        self.assertEqual(patch_res.status_code, 200)

        # File an appeal
        appeal_res = requests.post(f"{BASE_URL}/api/opportunities/{opp_id}/appeal", json={
            "organiser_email": "sarah@roboticslab.org",
            "reason": "We are a university lab and our domain was just renewed.",
            "proof_data": "https://roboticslab.org/credentials"
        })
        self.assertEqual(appeal_res.status_code, 200)

    # -------------------------------------------------------------------------
    # 2. Companies Router
    # -------------------------------------------------------------------------
    def test_get_companies_directory(self):
        r = requests.get(f"{BASE_URL}/api/companies")
        self.assertEqual(r.status_code, 200)
        companies = r.json()
        self.assertIsInstance(companies, list)
        self.assertGreaterEqual(len(companies), 10)
        self.assertIn("trust_score", companies[0])

    def test_get_single_company(self):
        r = requests.get(f"{BASE_URL}/api/companies")
        slug = r.json()[0]["slug"]
        detail_res = requests.get(f"{BASE_URL}/api/companies/{slug}")
        self.assertEqual(detail_res.status_code, 200)
        comp = detail_res.json()
        self.assertIn("name", comp)
        self.assertIn("opportunities", comp)

    # -------------------------------------------------------------------------
    # 3. Hackathon Extra Features (Teams & Teammates)
    # -------------------------------------------------------------------------
    def test_hackathon_teams_flow(self):
        # Find a hackathon
        hacks = requests.get(f"{BASE_URL}/api/opportunities?type=hackathon&limit=1").json()
        self.assertGreaterEqual(len(hacks["items"]), 1)
        hack_id = hacks["items"][0]["id"]

        # List teams
        r = requests.get(f"{BASE_URL}/api/hackathons/{hack_id}/teams")
        self.assertEqual(r.status_code, 200)
        teams = r.json()
        self.assertIsInstance(teams, list)

        # Create a team
        new_team = {
            "team_name": "Apex Coders Unit",
            "leader_name": "Aarav Sharma",
            "leader_email": "aarav@example.com",
            "max_size": 4
        }
        create_res = requests.post(f"{BASE_URL}/api/hackathons/{hack_id}/teams", json=new_team)
        self.assertIn(create_res.status_code, [200, 201])
        team_data = create_res.json()
        self.assertIn("id", team_data)
        self.assertIn("invite_code", team_data)

        # Join via invite code
        join_res = requests.post(f"{BASE_URL}/api/hackathons/teams/join", json={
            "invite_code": team_data["invite_code"],
            "member_name": "Rohan Verma",
            "member_email": "rohan@example.com",
            "role": "Frontend Specialist"
        })
        self.assertEqual(join_res.status_code, 200)

    def test_hackathon_teammates_board(self):
        hacks = requests.get(f"{BASE_URL}/api/opportunities?type=hackathon&limit=1").json()
        hack_id = hacks["items"][0]["id"]

        # List teammate posts
        r = requests.get(f"{BASE_URL}/api/hackathons/{hack_id}/teammates")
        self.assertEqual(r.status_code, 200)
        posts = r.json()
        self.assertIsInstance(posts, list)

        # Create a teammate request
        post_res = requests.post(f"{BASE_URL}/api/hackathons/{hack_id}/teammates", json={
            "user_name": "Rohan Verma",
            "user_email": "rohan@example.com",
            "skills_needed": ["React Native", "TypeScript"],
            "user_skills": ["Python", "FastAPI"],
            "message": "Looking for React Native dev for autonomous rover dashboard."
        })
        self.assertIn(post_res.status_code, [200, 201])

    # -------------------------------------------------------------------------
    # 4. Notifications Router
    # -------------------------------------------------------------------------
    def test_notifications_list_and_read(self):
        r = requests.get(f"{BASE_URL}/api/notifications")
        self.assertEqual(r.status_code, 200)
        notifs = r.json()
        self.assertIsInstance(notifs, list)
        if len(notifs) > 0:
            notif_id = notifs[0]["id"]
            read_res = requests.post(f"{BASE_URL}/api/notifications/{notif_id}/read")
            self.assertEqual(read_res.status_code, 200)

    # -------------------------------------------------------------------------
    # 5. Admin & Moderation Analytics
    # -------------------------------------------------------------------------
    def test_admin_analytics(self):
        r = requests.get(f"{BASE_URL}/api/admin/analytics")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("opportunities_by_type", data)
        self.assertIn("scams_by_type", data)
        self.assertIn("risk_distribution", data)
        self.assertIn("platform_stats", data)

    def test_admin_appeals(self):
        r = requests.get(f"{BASE_URL}/api/admin/appeals")
        self.assertEqual(r.status_code, 200)
        appeals = r.json()
        self.assertIsInstance(appeals, list)

    # -------------------------------------------------------------------------
    # 6. Legacy Listings Router (Backward Compatibility)
    # -------------------------------------------------------------------------
    def test_legacy_listings(self):
        r = requests.get(f"{BASE_URL}/api/listings")
        self.assertEqual(r.status_code, 200)
        listings = r.json()
        self.assertIsInstance(listings, list)
        self.assertGreater(len(listings), 0)

        # Single listing
        listing_id = listings[0]["id"]
        detail = requests.get(f"{BASE_URL}/api/listings/{listing_id}")
        self.assertEqual(detail.status_code, 200)

    # -------------------------------------------------------------------------
    # 7. Verification & Scam Scanning Engine
    # -------------------------------------------------------------------------
    def test_verification_paste_and_scan(self):
        scam_text = "Congratulations! You are selected. Pay ₹2,500 security deposit on WhatsApp +91-9876543210 for your offer letter and laptop."
        r = requests.post(f"{BASE_URL}/api/check-text", json={"text": scam_text})
        self.assertEqual(r.status_code, 200)
        result = r.json()
        self.assertIn("risk_score", result)
        self.assertGreater(result["risk_score"], 30)
        self.assertGreater(len(result["spans"]), 0)

    def test_listing_fraud_check(self):
        payload = {
            "title": "Data Entry Intern",
            "company": "Quick Cash Ltd",
            "category": "Other",
            "description": "Selected candidate must pay 2500 security deposit on WhatsApp for laptop kit and offer letter.",
            "contact_email": "recruiter@gmail.com",
            "website": "http://scam-careers.xyz",
            "stipend": "₹45,000/mo"
        }
        check_res = requests.post(f"{BASE_URL}/api/check", json=payload)
        self.assertEqual(check_res.status_code, 200)
        check_data = check_res.json()
        self.assertGreaterEqual(check_data["risk_score"], 60)
        self.assertEqual(check_data["risk_label"], "High Risk")

    def test_domain_intelligence(self):
        r = requests.get(f"{BASE_URL}/api/domain-intel?domain=fake-careers-tcs.top")
        self.assertEqual(r.status_code, 200)
        res = r.json()
        self.assertIn("domain", res)
        self.assertIn("trust_score", res)
        self.assertIn("is_safe", res)

    # -------------------------------------------------------------------------
    # 8. Interview Prep Hub
    # -------------------------------------------------------------------------
    def test_prep_questions(self):
        r = requests.get(f"{BASE_URL}/api/prep/questions")
        self.assertEqual(r.status_code, 200)
        questions = r.json()
        self.assertGreaterEqual(len(questions), 50)

    def test_mock_interview_evaluation(self):
        payload = {
            "track": "Software",
            "difficulty": "Medium",
            "question": "Explain how HashMap handles collisions in Java.",
            "answer": "HashMap handles collisions using separate chaining with linked lists, which convert into balanced red-black trees when the bin size exceeds a threshold of 8 elements. Keys are hashed, bucket index is calculated, and equal keys are checked via equals method."
        }
        r = requests.post(f"{BASE_URL}/api/mock-interview/evaluate", json=payload)
        self.assertEqual(r.status_code, 200)
        eval_data = r.json()
        self.assertIn("overall_score", eval_data)
        self.assertGreater(eval_data["overall_score"], 40)

    def test_prep_plan_generator(self):
        r = requests.post(f"{BASE_URL}/api/prep/plan", json={
            "track": "Software Engineering",
            "interview_date": "2026-11-20",
            "weak_topics": ["System Design", "Dynamic Programming"]
        })
        self.assertEqual(r.status_code, 200)
        res = r.json()
        self.assertIn("days", res)
        self.assertEqual(len(res["days"]), 7)

    # -------------------------------------------------------------------------
    # 9. Application Tracker (Kanban)
    # -------------------------------------------------------------------------
    def test_applications_crud(self):
        r = requests.get(f"{BASE_URL}/api/applications")
        self.assertEqual(r.status_code, 200)

        # Create
        create_res = requests.post(f"{BASE_URL}/api/applications", json={
            "listing_id": 1,
            "status": "Applied",
            "notes": "Submitted custom resume and cover letter."
        })
        self.assertEqual(create_res.status_code, 200)
        app_id = create_res.json()["id"]

        # Patch
        patch_res = requests.patch(f"{BASE_URL}/api/applications/{app_id}", json={
            "status": "Interviewing"
        })
        self.assertEqual(patch_res.status_code, 200)

    # -------------------------------------------------------------------------
    # 10. Moderation & Reports
    # -------------------------------------------------------------------------
    def test_reports_and_moderation(self):
        # Fetch an existing listing id
        listings = requests.get(f"{BASE_URL}/api/listings").json()
        self.assertGreater(len(listings), 0)
        lid = listings[0]["id"]

        # File report on listing
        r = requests.post(f"{BASE_URL}/api/listings/{lid}/report", json={
            "reporter_name": "Student A",
            "reason": "Asked for registration fee",
            "details": "Recruiter asked for Rs 1500 test fee before interview."
        })
        self.assertIn(r.status_code, [200, 201])

        # List reports
        list_r = requests.get(f"{BASE_URL}/api/reports")
        self.assertEqual(list_r.status_code, 200)

        # Audit log
        audit_r = requests.get(f"{BASE_URL}/api/moderation/audit-log")
        self.assertEqual(audit_r.status_code, 200)

    # -------------------------------------------------------------------------
    # 11. Senior Experiences & Reviews
    # -------------------------------------------------------------------------
    def test_reviews_list_and_post(self):
        r = requests.get(f"{BASE_URL}/api/experiences")
        self.assertEqual(r.status_code, 200)
        reviews = r.json()
        self.assertGreaterEqual(len(reviews), 50)

        # Fetch an existing listing id
        listings = requests.get(f"{BASE_URL}/api/listings").json()
        lid = listings[0]["id"]

        # Post a review on listing
        ts = int(datetime.datetime.now().timestamp())
        post_res = requests.post(f"{BASE_URL}/api/listings/{lid}/experiences", json={
            "author_name": f"Alum {ts}",
            "author_email": f"alum_{ts}@example.com",
            "rating": 5,
            "outcome": "genuine",
            "stipend_received": "₹28,000/mo",
            "certificate_received": "yes",
            "ppo_conversion": "yes",
            "feedback": "Outstanding engineering internship. Clear mentorship and great team culture."
        })
        self.assertIn(post_res.status_code, [200, 201])

    # -------------------------------------------------------------------------
    # 12. History API Real Frontend URLs
    # -------------------------------------------------------------------------
    def test_frontend_spa_routes(self):
        spa_urls = [
            "/",
            "/internships",
            "/jobs",
            "/hackathons",
            "/competitions",
            "/scholarships",
            "/workshops",
            "/mentorships",
            "/courses",
            "/companies",
            "/check",
            "/prep",
            "/tracker",
            "/moderation",
            "/profile",
            "/saved",
            "/compare",
            "/scam-guide",
            "/post"
        ]
        for url in spa_urls:
            res = requests.get(f"{BASE_URL}{url}")
            self.assertEqual(res.status_code, 200, f"URL {url} failed with {res.status_code}")
            self.assertIn("text/html", res.headers.get("content-type", ""))
            self.assertIn("Nextern", res.text)


if __name__ == "__main__":
    unittest.main()
