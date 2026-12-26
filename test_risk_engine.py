"""
Unit Test Suite for 'P24 RealCheck' Risk Verification Engine
Covers 20+ automated unit tests evaluating individual red flags,
positive signals, domain lookalike intelligence, paste-and-scan spans,
and score boundaries.
"""

import unittest
from risk_engine import RiskEngine, DomainIntelligence, scan_text_spans, levenshtein_distance, extract_domain, get_apex_domain


class TestRiskEngine(unittest.TestCase):

    def test_fee_requested_red_flag(self):
        """Rule 1: Upfront registration/security fee triggers +40 red flag."""
        res = RiskEngine.evaluate(
            title="Data Entry Intern",
            company="Acme Corp",
            category="Other",
            description="Candidates must pay a mandatory registration fee of Rs 1,500 before offer letter.",
            stipend="Rs 10,000"
        )
        self.assertGreaterEqual(res["risk_score"], 40)
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Registration or Security Deposit Requested", titles)

    def test_no_interview_red_flag(self):
        """Rule 2: Direct appointment letter without interview triggers +15 red flag."""
        res = RiskEngine.evaluate(
            title="Software Trainee",
            company="QuickDev Labs",
            category="Engineering",
            description="Direct selection without interview. Submit application and get offer letter today.",
            stipend="Rs 15,000"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Direct Offer Without Interview", titles)

    def test_whatsapp_telegram_red_flag(self):
        """Rule 3: WhatsApp/Telegram-only contact triggers +15 red flag."""
        res = RiskEngine.evaluate(
            title="Web Designer",
            company="Digital Studio",
            category="Design",
            description="Send your resume to our recruiter on WhatsApp only at +91-9876543210 for quick screening.",
            stipend="Rs 8,000"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("WhatsApp or Telegram-Only Recruiter Contact", titles)

    def test_free_email_domain_red_flag(self):
        """Rule 4: Disposable/free email domain triggers +15 red flag."""
        res = RiskEngine.evaluate(
            title="Python Developer",
            company="Apex Technologies",
            category="Engineering",
            description="Work on backend APIs and microservices with our core engineering team.",
            contact_email="apextech.careers.hr@gmail.com",
            website="https://apextech.io"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Public Email Domain" in t for t in titles))

    def test_domain_mismatch_red_flag(self):
        """Rule 5: Recruiter email domain not matching company website triggers +10."""
        res = RiskEngine.evaluate(
            title="Cloud Engineer",
            company="CloudMatrix Systems",
            category="Engineering",
            description="Deploy cloud infrastructure using Terraform and Kubernetes on AWS clusters.",
            contact_email="recruiting@external-agency.com",
            website="https://cloudmatrix.io"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Email Domain Mismatch", titles)

    def test_urgency_pressure_red_flag(self):
        """Rule 6: Artificial urgency language triggers +10 red flag."""
        res = RiskEngine.evaluate(
            title="Frontend Intern",
            company="CodeCraft Studio",
            category="Engineering",
            description="Hurry up! Only 2 seats left. Immediate joining required within 24 hours.",
            stipend="Rs 12,000"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Artificial Urgency & Scarcity Tactics", titles)

    def test_vague_description_red_flag(self):
        """Rule 7: Short description under 85 characters triggers +8 red flag."""
        res = RiskEngine.evaluate(
            title="Intern",
            company="Vague Corp",
            category="Other",
            description="Need smart student intern for urgent office work.",
            stipend="Unpaid"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Short or Vague Job Description", titles)

    def test_unrealistic_earnings_red_flag(self):
        """Rule 8: Unrealistic compensation for low-skill tasks triggers +12 red flag."""
        res = RiskEngine.evaluate(
            title="Form Filling Assistant",
            company="FastCash BPO",
            category="Other",
            description="Simple data entry and form filling work. Earn Rs 2,000 daily from home without experience.",
            stipend="Rs 35,000/mo"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Unrealistic Compensation for Low-Skill Tasks", titles)

    def test_suspicious_tld_red_flag(self):
        """Rule 9: High-abuse top-level domain triggers +10 red flag."""
        res = RiskEngine.evaluate(
            title="DevOps Intern",
            company="CloudTech",
            category="Engineering",
            description="Manage container deployments and continuous integration pipelines.",
            website="https://cloudtech-hiring.xyz"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("High-Abuse Top-Level Domain" in t for t in titles))

    def test_lookalike_domain_detection(self):
        """Rule 10: Look-alike domain spoofing known brand triggers +25 red flag."""
        res = RiskEngine.evaluate(
            title="Systems Engineer Trainee",
            company="Spoofed Tech",
            category="Engineering",
            description="Hiring graduates for enterprise software maintenance.",
            website="https://tcs-careers-direct.online"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Look-Alike Domain Spoofing" in t for t in titles))

    def test_scam_reports_penalty(self):
        """Rule 11: Scam reports apply +12 per report, capped at +36."""
        res = RiskEngine.evaluate(
            title="Backend Intern",
            company="DevGroup",
            category="Engineering",
            description="Build RESTful services with Node.js and PostgreSQL database.",
            scam_reports_count=2
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Student Scam Alerts (2 filed)" in t for t in titles))

    def test_whois_age_penalty(self):
        """Rule 12: Domain registered under 180 days ago triggers +15 red flag."""
        cached_whois = {
            "status": "success",
            "age_days": 45,
            "creation_date": "2026-09-01"
        }
        res = RiskEngine.evaluate(
            title="Junior Dev",
            company="FreshStart",
            category="Engineering",
            description="Work with founders on prototype development.",
            website="https://freshstart.dev",
            cached_whois=cached_whois
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Newly Created Domain" in t for t in titles))

    def test_matching_corporate_email_positive(self):
        """Positive Signal 1: Recruiter email matching company website domain yields -15."""
        res = RiskEngine.evaluate(
            title="Software Engineer Intern",
            company="ApexBytes Technologies",
            category="Engineering",
            description="Join our backend infrastructure team building scalable microservices in Go and Python.",
            contact_email="careers@apexbytes.com",
            website="https://apexbytes.com"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Matching Corporate Email Domain", titles)

    def test_official_careers_ats_positive(self):
        """Positive Signal 2: Application via Greenhouse/Workday yields -10."""
        res = RiskEngine.evaluate(
            title="Product Design Intern",
            company="DesignHub",
            category="Design",
            description="Design intuitive user experiences and component libraries in Figma.",
            apply_via="https://boards.greenhouse.io/designhub/jobs/123"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("Official ATS / Careers Portal Application", titles)

    def test_single_senior_review_discount(self):
        """Positive Signal 3: 1 verified senior review yields -8 discount."""
        res = RiskEngine.evaluate(
            title="Data Analyst Intern",
            company="AnalyticsPro",
            category="Data & AI",
            description="Perform cohort analysis and build Tableau dashboards for business metrics.",
            contact_email="hr@gmail.com",
            genuine_reviews_count=1
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertIn("1 Senior Verified Experience", titles)

    def test_multiple_senior_reviews_discount(self):
        """Positive Signal 4: 2 or more verified senior reviews yield -20 discount."""
        res = RiskEngine.evaluate(
            title="Mobile Dev Intern",
            company="AppWorks",
            category="Engineering",
            description="Build native Android applications with Kotlin and Jetpack Compose.",
            contact_email="hr@gmail.com",
            genuine_reviews_count=3
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Seniors Confirmed Authentic" in t for t in titles))

    def test_likely_genuine_tier_classification(self):
        """End-to-end Genuine Listing scores < 30 ('Likely Genuine')."""
        res = RiskEngine.evaluate(
            title="Software Engineering Intern",
            company="Zephyr FinTech Labs",
            category="Engineering",
            description="Design quantitative algorithmic models and high-throughput order routing services.",
            contact_email="campus.hiring@zephyrfin.com",
            website="https://zephyrfin.com",
            stipend="Rs 35,000/mo",
            apply_via="https://zephyrfin.com/careers/interns",
            genuine_reviews_count=2
        )
        self.assertLess(res["risk_score"], 30)
        self.assertEqual(res["risk_label"], "Likely Genuine")

    def test_high_risk_tier_classification(self):
        """End-to-end Blatant Scam scores 60+ ('High Risk')."""
        res = RiskEngine.evaluate(
            title="Immediate Back Office Intern",
            company="QuickHire BPO",
            category="Other",
            description="Direct offer letter! Pay refundable laptop security deposit of Rs 2,500 via GooglePay. Contact recruiter on WhatsApp only +91-9988776655.",
            contact_email="quickhire.bpo@gmail.com",
            website="https://quickhire-jobs.xyz",
            stipend="Rs 35,000/mo",
            scam_reports_count=1
        )
        self.assertGreaterEqual(res["risk_score"], 60)
        self.assertEqual(res["risk_label"], "High Risk")

    def test_paste_and_scan_span_extraction(self):
        """Paste-and-scan accurately extracts suspicious character spans."""
        text = "Congrats! Direct selection for data entry. Pay Rs 1999 registration fee on WhatsApp +91-9876543210."
        scan = RiskEngine.scan_pasted_text(text)
        self.assertGreater(len(scan["spans"]), 0)
        categories = [s["category"] for s in scan["spans"]]
        self.assertIn("no_interview", categories)
        self.assertIn("fee_requested", categories)
        self.assertIn("chat_only", categories)
        # Verify span offsets match the original text
        for s in scan["spans"]:
            self.assertEqual(text[s["start"]:s["end"]], s["text"])

    def test_levenshtein_distance_helper(self):
        """Validates string distance algorithm."""
        self.assertEqual(levenshtein_distance("infosys", "infosys"), 0)
        self.assertEqual(levenshtein_distance("infosys", "infys"), 2)
        self.assertEqual(levenshtein_distance("google", "googl"), 1)

    def test_score_clamping_boundaries(self):
        """Risk score is always bounded between 0 and 100."""
        # Extreme negative score input
        res_low = RiskEngine.evaluate(
            title="SWE Intern", company="Acme", category="Engineering",
            description="Build robust software systems.",
            contact_email="hr@acme.com", website="https://acme.com",
            apply_via="https://acme.com/careers", genuine_reviews_count=10
        )
        self.assertGreaterEqual(res_low["risk_score"], 0)

        # Extreme high score input
        res_high = RiskEngine.evaluate(
            title="Data Entry", company="ScamCo", category="Other",
            description="Direct selection! Pay Rs 5000 fee. WhatsApp only +91-9876543210. Limited seats left! Hurry!",
            contact_email="scam@gmail.com", website="https://scam-hiring.xyz",
            scam_reports_count=5
        )
        self.assertLessEqual(res_high["risk_score"], 100)

    # -------------------------------------------------------------
    # MULTI-CATEGORY OPPORTUNITY FRAUD TESTS (40 TESTS TOTAL)
    # -------------------------------------------------------------

    def test_hackathon_fee_red_flag(self):
        """Rule 22: Hackathon charging mandatory entry/registration fee triggers +35."""
        res = RiskEngine.evaluate(
            title="AI Innovation Hackathon",
            company="Hackathon Organizers",
            category="Engineering",
            description="Participate in our 48-hour hackathon. Mandatory team registration fee of Rs 1,200 per team.",
            opportunity_type="hackathon"
        )
        self.assertGreaterEqual(res["risk_score"], 35)
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Registration Fee" in t for t in titles))

    def test_hackathon_fake_sponsors_red_flag(self):
        """Rule 23: Claiming unverified big-tech sponsorship triggers +20."""
        res = RiskEngine.evaluate(
            title="Global Web3 Hack",
            company="Crypto Club",
            category="Engineering",
            description="Official partner of Google India and Microsoft. Build decentralized smart contracts.",
            opportunity_type="hackathon"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Sponsor" in t for t in titles))

    def test_hackathon_certificate_selling_red_flag(self):
        """Rule 24: Selling guaranteed certificates for fees triggers +30."""
        res = RiskEngine.evaluate(
            title="National Code Challenge",
            company="CodeFest India",
            category="Engineering",
            description="All participants can pay Rs 499 for guaranteed participation certificate and physical medal.",
            opportunity_type="competition"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Certificate" in t for t in titles))

    def test_hackathon_anonymous_host_red_flag(self):
        """Rule 25: Anonymous student group host triggers +20."""
        res = RiskEngine.evaluate(
            title="Night Owl Hackathon",
            company="Independent Student Organisers",
            category="Engineering",
            description="Annual coding weekend for university students.",
            opportunity_type="hackathon"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Anonymous" in t for t in titles))

    def test_hackathon_disproportionate_prize_red_flag(self):
        """Rule 26: Multi-lakh prize pool with free gmail address triggers +25."""
        res = RiskEngine.evaluate(
            title="Mega Tech Challenge",
            company="MegaHack",
            category="Engineering",
            description="Grand prize pool of Rs 50 Lakhs for top 3 teams.",
            contact_email="megahack2026@gmail.com",
            opportunity_type="hackathon",
            details={"prize_amount": 5000000}
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Disproportionate Prize Pool" in t for t in titles))

    def test_job_offer_letter_fee_red_flag(self):
        """Rule 27: Job requiring fee to confirm or issue offer letter triggers +40."""
        res = RiskEngine.evaluate(
            title="Associate Software Engineer",
            company="NextGen IT Solutions",
            category="Engineering",
            description="Selected candidates must deposit Rs 3,500 offer letter confirmation fee.",
            opportunity_type="job"
        )
        self.assertGreaterEqual(res["risk_score"], 40)
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Offer Letter" in t for t in titles))

    def test_job_training_deposit_red_flag(self):
        """Rule 28: Compulsory training deposit triggers +35."""
        res = RiskEngine.evaluate(
            title="Graduate Engineer Trainee",
            company="Apex Core Systems",
            category="Engineering",
            description="Mandatory 1-month induction training fee of Rs 8,000 required before salary disbursal.",
            opportunity_type="job"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Training Deposit" in t for t in titles))

    def test_job_laptop_fee_red_flag(self):
        """Rule 29: Laptop dispatch courier fee triggers +35."""
        res = RiskEngine.evaluate(
            title="Remote React Developer",
            company="Global Workforce Ltd",
            category="Engineering",
            description="Company MacBook Pro provided. Candidate must pay Rs 2,500 laptop courier fee.",
            opportunity_type="job"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Laptop" in t or "Hardware" in t for t in titles))

    def test_job_typing_wfh_scam_red_flag(self):
        """Rule 30: Work from home typing job scam triggers +30."""
        res = RiskEngine.evaluate(
            title="Back Office Assistant",
            company="Speedy BPO Services",
            category="Operations",
            description="Work from home typing job with daily payout of Rs 1,500. No experience needed.",
            opportunity_type="job"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Typing" in t for t in titles))

    def test_job_unrealistic_salary_zero_exp_red_flag(self):
        """Rule 31: Unrealistic salary (20 LPA) with direct selection triggers +25."""
        res = RiskEngine.evaluate(
            title="Junior Data Typist",
            company="Elite Solutions",
            category="Operations",
            description="Salary 20 LPA for fresher with direct selection without interview.",
            opportunity_type="job"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Unrealistic" in t for t in titles))

    def test_scholarship_processing_fee_red_flag(self):
        """Rule 32: Scholarship charging application fee triggers +40."""
        res = RiskEngine.evaluate(
            title="National Merit Scholarship 2026",
            company="National Educational Trust",
            category="Government",
            description="Scholarship of Rs 50,000 per year. Pay Rs 350 application processing fee to apply.",
            opportunity_type="scholarship"
        )
        self.assertGreaterEqual(res["risk_score"], 40)
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Scholarship Processing Fee" in t for t in titles))

    def test_scholarship_bank_pin_otp_red_flag(self):
        """Rule 33: Scholarship asking for ATM PIN or bank OTP triggers +45."""
        res = RiskEngine.evaluate(
            title="Higher Education Merit Grant",
            company="State Aid Foundation",
            category="Government",
            description="To disburse scholarship amount, applicant must provide debit card PIN and account verification.",
            opportunity_type="scholarship"
        )
        self.assertGreaterEqual(res["risk_score"], 45)
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Bank PIN or OTP" in t for t in titles))

    def test_scholarship_spoofed_gov_portal_red_flag(self):
        """Rule 34: Government scholarship on commercial .xyz domain triggers +35."""
        res = RiskEngine.evaluate(
            title="PM National Scholarship Scheme",
            company="Ministry of Education Aid",
            category="Government",
            description="Official Government of India scholarship scheme for college students.",
            website="https://pm-scholarship-portal.xyz",
            opportunity_type="scholarship"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Spoofed Government Scholarship" in t for t in titles))

    def test_course_guaranteed_placement_trap_red_flag(self):
        """Rule 35: Course promising 100% job guarantee without exam triggers +25."""
        res = RiskEngine.evaluate(
            title="Full Stack Bootcamp",
            company="FastTrack Academy",
            category="Engineering",
            description="Join our 4-week program. 100% guaranteed job placement with course or money back.",
            opportunity_type="course"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Guaranteed Job" in t for t in titles))

    def test_course_auto_subscription_trap_red_flag(self):
        """Rule 36: Course with deceptive auto-subscription billing triggers +25."""
        res = RiskEngine.evaluate(
            title="Cloud Architecture Masterclass",
            company="SkillUp Cloud",
            category="Engineering",
            description="Free trial for 7 days followed by mandatory auto-subscription of Rs 2,999/month.",
            opportunity_type="course"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Auto-Subscription" in t for t in titles))

    def test_mentorship_advance_payment_red_flag(self):
        """Rule 37: Unverified mentor requiring advance UPI payment triggers +35."""
        res = RiskEngine.evaluate(
            title="1-on-1 Career Mentorship",
            company="Career Coach",
            category="Management",
            description="Book your slot. Transfer Rs 1,500 in advance via GooglePay before session confirmation.",
            opportunity_type="mentorship"
        )
        titles = [r["title"] for r in res["reasons"]]
        self.assertTrue(any("Advance Payment" in t for t in titles))

    def test_genuine_hackathon_low_risk(self):
        """Rule 38: Free collegiate hackathon with official domain scores Likely Genuine (<30)."""
        res = RiskEngine.evaluate(
            title="HackIIT 2026",
            company="Northfield Institute of Technology E-Cell",
            category="Engineering",
            description="Annual collegiate hackathon open to all enrolled university students. Free participation, mentoring, and prizes.",
            contact_email="hackathon@iitb.ac.in",
            website="https://hackathon.iitb.ac.in",
            apply_via="https://hackathon.iitb.ac.in/register",
            opportunity_type="hackathon"
        )
        self.assertLess(res["risk_score"], 30)
        self.assertEqual(res["risk_label"], "Likely Genuine")

    def test_genuine_job_low_risk(self):
        """Rule 39: Enterprise software job with official ATS portal scores Likely Genuine (<30)."""
        res = RiskEngine.evaluate(
            title="Software Development Engineer I",
            company="CloudMatrix Systems",
            category="Engineering",
            description="Build scalable microservices in Go and Python. Comprehensive benefits and transparent rounds.",
            contact_email="careers@cloudmatrix.io",
            website="https://cloudmatrix.io",
            apply_via="https://cloudmatrix.io/careers/sde-1",
            opportunity_type="job",
            genuine_reviews_count=2
        )
        self.assertLess(res["risk_score"], 30)
        self.assertEqual(res["risk_label"], "Likely Genuine")

    def test_genuine_scholarship_low_risk(self):
        """Rule 40: Legitimate government scholarship on official .gov.in domain scores Likely Genuine (<30)."""
        res = RiskEngine.evaluate(
            title="Central Sector Scheme of Scholarships",
            company="Department of Higher Education",
            category="Government",
            description="Merit-cum-means scholarship for college students. Free application through National Scholarship Portal.",
            contact_email="helpdesk@nsp.gov.in",
            website="https://scholarships.gov.in",
            apply_via="https://scholarships.gov.in/apply",
            opportunity_type="scholarship"
        )
        self.assertLess(res["risk_score"], 30)
        self.assertEqual(res["risk_label"], "Likely Genuine")


if __name__ == "__main__":
    unittest.main()

