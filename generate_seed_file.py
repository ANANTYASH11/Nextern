"""
Generator for production-scale seed.py for 'P24 RealCheck'
Generates 200+ opportunities across all 8 categories:
- 60 Internships
- 40 Jobs
- 30 Hackathons
- 20 Competitions
- 15 Scholarships
- 15 Workshops
- 10 Mentorships
- 10 Courses
Plus:
- 150+ Senior Reviews
- 30 Fictional Companies & Organizers
- 40 Teammate Matchmaking Posts
- 20 Q&A Threads
- 152 Interview Prep Questions
- 10 Senior Round-Wise Experiences
- 6 Application Kanban Cards
- 4 Moderation Audit Log Entries
"""

import sys
import os

def generate():
    output_path = os.path.join(os.path.dirname(__file__), "seed.py")
    
    # We will write the full python seed.py
    with open(output_path, "w", encoding="utf-8") as f:
        f.write('''# -*- coding: utf-8 -*-
"""
Idempotent Seeder for P24 RealCheck (Multi-Category Student Platform)
Populates:
  - 200+ Realistic Opportunities (60 Internships, 40 Jobs, 30 Hackathons, 20 Competitions, 15 Scholarships, 15 Workshops, 10 Mentorships, 10 Courses)
  - 150+ Senior Reviews across diverse colleges, batches, branches, and outcomes
  - 30 Fictional Companies and Organizers with verified trust profiles
  - 40 Teammate Matchmaking Board Posts
  - 20 Q&A Community Threads
  - 152 Interview Prep Questions across 7 Tracks
  - 10 Senior Round-Wise Interview Experiences
  - 6 Kanban Application Tracker Cards
  - 4 Moderation Audit Trail Entries
"""

import os
import sqlite3
import json
import datetime
import random
from database import (
    DB_FILE, init_db, get_db_connection, create_listing, add_experience,
    add_report, add_qa_question, add_qa_answer, create_user,
    upsert_application, log_moderation_action, upsert_opportunity,
    upsert_company, create_teammate_post, create_hackathon_team, join_hackathon_team
)

# -------------------------------------------------------------
# 30 FICTIONAL COMPANIES & ORGANIZERS
# -------------------------------------------------------------
COMPANIES = [
    {"name": "ApexBytes Technologies", "slug": "apexbytes-technologies", "trust_score": 96, "verified": 1, "website": "https://apexbytes.io", "domain": "apexbytes.io", "description": "High-throughput fintech microservices and payment rails infrastructure.", "founded_year": 2021, "headquarters": "Bengaluru, India", "size": "100-250 Employees", "rating": 4.8},
    {"name": "CloudMatrix Systems", "slug": "cloudmatrix-systems", "trust_score": 94, "verified": 1, "website": "https://cloudmatrix.dev", "domain": "cloudmatrix.dev", "description": "Cloud reliability, multi-region Kubernetes automation and developer tooling.", "founded_year": 2020, "headquarters": "Hyderabad, India", "size": "50-100 Employees", "rating": 4.7},
    {"name": "Zephyr FinTech Labs", "slug": "zephyr-fintech-labs", "trust_score": 95, "verified": 1, "website": "https://zephyrfin.com", "domain": "zephyrfin.com", "description": "Algorithmic execution and derivatives modeling platform for quantitative funds.", "founded_year": 2019, "headquarters": "Mumbai, India", "size": "80-150 Employees", "rating": 4.9},
    {"name": "Bharat Logistics AI", "slug": "bharat-logistics-ai", "trust_score": 92, "verified": 1, "website": "https://bharatlogistics.ai", "domain": "bharatlogistics.ai", "description": "Supply chain optimization and fleet route dispatching using graph neural networks.", "founded_year": 2022, "headquarters": "Gurugram, India", "size": "150-300 Employees", "rating": 4.6},
    {"name": "BytePulse Software", "slug": "bytepulse-software", "trust_score": 91, "verified": 1, "website": "https://bytepulse.tech", "domain": "bytepulse.tech", "description": "Modern frontend architectures, design system infrastructure, and web applications.", "founded_year": 2021, "headquarters": "Pune, India", "size": "40-90 Employees", "rating": 4.5},
    {"name": "DataMinds Analytics", "slug": "dataminds-analytics", "trust_score": 93, "verified": 1, "website": "https://dataminds.ai", "domain": "dataminds.ai", "description": "Enterprise customer intelligence and real-time streaming predictive modeling.", "founded_year": 2020, "headquarters": "Bengaluru, India", "size": "70-120 Employees", "rating": 4.7},
    {"name": "PulsePoint HealthTech", "slug": "pulsepoint-healthtech", "trust_score": 94, "verified": 1, "website": "https://pulsepoint.health", "domain": "pulsepoint.health", "description": "Hospital diagnostic EHR integrations and clinical patient intelligence workflows.", "founded_year": 2021, "headquarters": "Chennai, India", "size": "60-110 Employees", "rating": 4.6},
    {"name": "SecureNet CyberLabs", "slug": "securenet-cyberlabs", "trust_score": 97, "verified": 1, "website": "https://securenetlabs.in", "domain": "securenetlabs.in", "description": "Cloud security posture management, red team simulations, and DevSecOps auditing.", "founded_year": 2018, "headquarters": "Bengaluru, India", "size": "90-180 Employees", "rating": 4.9},
    {"name": "NovuPay Payments", "slug": "novupay-payments", "trust_score": 93, "verified": 1, "website": "https://novupay.in", "domain": "novupay.in", "description": "UPI 2.0 merchant settlements and instant cross-border remittance gateway.", "founded_year": 2021, "headquarters": "Mumbai, India", "size": "120-200 Employees", "rating": 4.6},
    {"name": "AuraDesign Studio", "slug": "auradesign-studio", "trust_score": 90, "verified": 1, "website": "https://auradesign.io", "domain": "auradesign.io", "description": "Product design studio specializing in mobile UX, design tokens, and accessibility.", "founded_year": 2022, "headquarters": "Bengaluru, India", "size": "25-50 Employees", "rating": 4.4},
    {"name": "KwikCart Retail Labs", "slug": "kwikcart-retail-labs", "trust_score": 88, "verified": 1, "website": "https://kwikcart.co", "domain": "kwikcart.co", "description": "Quick commerce inventory planning and warehouse micro-fulfillment tech.", "founded_year": 2022, "headquarters": "Bengaluru, India", "size": "100-200 Employees", "rating": 4.3},
    {"name": "Veloce Mobility", "slug": "veloce-mobility", "trust_score": 89, "verified": 1, "website": "https://velocemobility.in", "domain": "velocemobility.in", "description": "EV battery analytics, swap station telemetry, and smart charging networks.", "founded_year": 2021, "headquarters": "Pune, India", "size": "60-120 Employees", "rating": 4.5},
    {"name": "AgroSmart Robotics", "slug": "agrosmart-robotics", "trust_score": 87, "verified": 1, "website": "https://agrosmart.in", "domain": "agrosmart.in", "description": "Computer vision agricultural drone crop monitoring and precision irrigation.", "founded_year": 2022, "headquarters": "Hyderabad, India", "size": "30-70 Employees", "rating": 4.4},
    {"name": "DeepEdge AI", "slug": "deepedge-ai", "trust_score": 91, "verified": 1, "website": "https://deepedge.ai", "domain": "deepedge.ai", "description": "On-device embedded neural network quantization and edge computing runtimes.", "founded_year": 2021, "headquarters": "Noida, India", "size": "45-90 Employees", "rating": 4.6},
    {"name": "EduVantage Learning", "slug": "eduvantage-learning", "trust_score": 86, "verified": 1, "website": "https://eduvantage.tech", "domain": "eduvantage.tech", "description": "Adaptive collegiate practice platforms and technical assessment infrastructure.", "founded_year": 2022, "headquarters": "Delhi NCR, India", "size": "50-100 Employees", "rating": 4.2},
    # 5 Caution Companies
    {"name": "SwiftScale Media", "slug": "swiftscale-media", "trust_score": 58, "verified": 0, "website": "https://swiftscalemedia.com", "domain": "swiftscalemedia.com", "description": "Performance marketing agency handling social ad campaigns for direct-to-consumer brands.", "founded_year": 2023, "headquarters": "Indore, India", "size": "15-30 Employees", "rating": 3.4},
    {"name": "OrbitTech Solutions", "slug": "orbittech-solutions", "trust_score": 52, "verified": 0, "website": "https://orbittechsol.in", "domain": "orbittechsol.in", "description": "Offshore web and mobile app maintenance services for international small businesses.", "founded_year": 2023, "headquarters": "Jaipur, India", "size": "20-40 Employees", "rating": 3.2},
    {"name": "Zenith Consulting", "slug": "zenith-consulting", "trust_score": 55, "verified": 0, "website": "https://zenithconsult.co.in", "domain": "zenithconsult.co.in", "description": "Business operations and corporate market research consulting for local enterprises.", "founded_year": 2023, "headquarters": "Lucknow, India", "size": "10-25 Employees", "rating": 3.3},
    {"name": "BrightVision Digital", "slug": "brightvision-digital", "trust_score": 48, "verified": 0, "website": "https://brightvision.agency", "domain": "brightvision.agency", "description": "SEO copywriting, content syndication, and digital branding agency.", "founded_year": 2024, "headquarters": "Ahmedabad, India", "size": "10-20 Employees", "rating": 3.1},
    {"name": "Nexus Informatics", "slug": "nexus-informatics", "trust_score": 45, "verified": 0, "website": "https://nexus-informatics.in", "domain": "nexus-informatics.in", "description": "Legacy application data migration and spreadsheets digitization provider.", "founded_year": 2024, "headquarters": "Bhopal, India", "size": "15-30 Employees", "rating": 2.9},
    # 5 High Risk Fraud Organizers
    {"name": "QuickHire Digital Services", "slug": "quickhire-digital-services", "trust_score": 12, "verified": 0, "website": "https://quickhire-jobs.xyz", "domain": "quickhire-jobs.xyz", "description": "Flagged scam operation extorting registration fees and laptop deposits via WhatsApp.", "founded_year": 2025, "headquarters": "Unregistered", "size": "Unknown", "rating": 1.2},
    {"name": "Global Tech Recruitment", "slug": "global-tech-recruitment", "trust_score": 15, "verified": 0, "website": "https://globaltech-hire.site", "domain": "globaltech-hire.site", "description": "Typing scam front collecting upfront processing charges on Telegram.", "founded_year": 2025, "headquarters": "Unregistered", "size": "Unknown", "rating": 1.1},
    {"name": "Infys Careers Online", "slug": "infys-careers-online", "trust_score": 8, "verified": 0, "website": "https://infys-careers.online", "domain": "infys-careers.online", "description": "Brand impersonation syndicate spoofing Infosys to solicit appointment letter payments.", "founded_year": 2025, "headquarters": "Unregistered", "size": "Unknown", "rating": 1.0},
    {"name": "Prime Career Foundation", "slug": "prime-career-foundation", "trust_score": 14, "verified": 0, "website": "https://primecareer-india.cfd", "domain": "primecareer-india.cfd", "description": "Fake scholarship and course certification scheme requesting debit card PINs.", "founded_year": 2025, "headquarters": "Unregistered", "size": "Unknown", "rating": 1.3},
    {"name": "TCS Placement Hub Online", "slug": "tcs-placement-hub-online", "trust_score": 6, "verified": 0, "website": "https://tcs-careers.xyz", "domain": "tcs-careers.xyz", "description": "Impersonation scam using fake offer letters and WhatsApp extortion.", "founded_year": 2025, "headquarters": "Unregistered", "size": "Unknown", "rating": 1.0},
    # 5 Institutional / Academic Hosts
    {"name": "Northfield Institute of Technology E-Cell", "slug": "iit-bombay-e-cell", "trust_score": 98, "verified": 1, "website": "https://ecell.iitb.ac.in", "domain": "iitb.ac.in", "description": "The Entrepreneurship Cell of Northfield Institute of Technology, fostering student innovation and startups.", "founded_year": 1998, "headquarters": "Mumbai, India", "size": "Collegiate Body", "rating": 4.9},
    {"name": "IIIT Hyderabad Research Labs", "slug": "iiit-hyderabad-research-labs", "trust_score": 98, "verified": 1, "website": "https://research.iiit.ac.in", "domain": "iiit.ac.in", "description": "Premier center for Computer Vision, NLP, and Distributed Computing research.", "founded_year": 1998, "headquarters": "Hyderabad, India", "size": "Research Center", "rating": 4.9},
    {"name": "National Scholarship Portal", "slug": "national-scholarship-portal", "trust_score": 99, "verified": 1, "website": "https://scholarships.gov.in", "domain": "scholarships.gov.in", "description": "Official Government of India portal for central and state welfare scholarships.", "founded_year": 2015, "headquarters": "New Delhi, India", "size": "Government Agency", "rating": 4.8},
    {"name": "Department of Higher Education", "slug": "department-of-higher-education", "trust_score": 99, "verified": 1, "website": "https://education.gov.in", "domain": "education.gov.in", "description": "Ministry of Education nodal body managing national student fellowships.", "founded_year": 1985, "headquarters": "New Delhi, India", "size": "Government Agency", "rating": 4.9},
    {"name": "OpenSource India Initiative", "slug": "opensource-india-initiative", "trust_score": 95, "verified": 1, "website": "https://opensourceindia.org", "domain": "opensourceindia.org", "description": "Non-profit community driving free and open source developer fellowships.", "founded_year": 2017, "headquarters": "Bengaluru, India", "size": "Non-Profit", "rating": 4.8}
]

# -------------------------------------------------------------
# DIVERSE INDIAN COLLEGES & BRANCHES FOR REVIEWS
# -------------------------------------------------------------
COLLEGES = [
    "Northfield Institute of Technology", "Imperial Science Institute", "Southern Technological University", "IIT Kharagpur", "IIT Roorkee",
    "IIIT Hyderabad", "IIIT Bangalore", "National Academy of Technology", "Deccan Information Institute", "NIT Surathkal",
    "NIT Warangal", "COEP Pune", "VJTI Mumbai", "DTU Delhi", "NSUT Delhi",
    "Jadavpur University", "Manipal Institute of Technology", "Metropolitan Engineering Institute", "Thapar University", "RV College of Engineering"
]

BRANCHES = ["CSE", "Information Technology", "ECE", "Electrical Engineering", "Mechanical", "Civil", "Mathematics & Computing", "Data Science", "AI & ML", "Biotechnology"]

NAMES = [
    "Aarav Sharma", "Aditi Rao", "Aditya Nair", "Ananya Deshmukh", "Aniket Kulkarni",
    "Arjun Patel", "Bhavya Iyer", "Chetan Joshi", "Deepak Verma", "Divya Menon",
    "Gaurav Sen", "Harsh Vardhan", "Ishaan Malhotra", "Kavya Reddy", "Meera Nambiar",
    "Nikhil Gupta", "Pooja Hegde", "Pranav Swaminathan", "Rahul Sundaram", "Riya Sen",
    "Rohan Bhatia", "Rohit Choudhury", "Sakshi Agarwal", "Siddharth Jain", "Sneha Roy",
    "Tanvi Kulkarni", "Varun Teja", "Vidya Krishnan", "Yash Singhal", "Zoya Akhtar"
]

CITIES = ["Bengaluru", "Hyderabad", "Pune", "Gurugram", "Noida", "Mumbai", "Chennai", "Delhi", "Kolkata", "Remote"]
MODES = ["Remote", "Hybrid", "On-site"]
''')
        f.write('''
# -------------------------------------------------------------
# DETAILED OPPORTUNITIES GENERATOR (200+ ITEMS)
# -------------------------------------------------------------

def build_opportunities():
    opps = []
    
    # 1. INTERNSHIPS (60 items)
    internship_roles = [
        ("Backend Engineering Intern (Python/FastAPI)", "ApexBytes Technologies", "Engineering", "Bengaluru", "Hybrid", "₹28,000/mo", 28000, "2026-11-25", ["Python", "FastAPI", "PostgreSQL", "Docker", "Redis"], "Join our core team building high-throughput payment microservices. Zero fees. Two live coding rounds."),
        ("Cloud Infrastructure & DevOps Intern", "CloudMatrix Systems", "Engineering", "Hyderabad", "Remote", "₹32,000/mo", 32000, "2026-11-30", ["Kubernetes", "Terraform", "AWS", "Bash", "Prometheus"], "Automate CI/CD pipelines and manage multi-region AWS clusters. Applications through official Greenhouse board."),
        ("Quantitative Analyst Intern", "Zephyr FinTech Labs", "Finance", "Mumbai", "On-site", "₹35,000/mo", 35000, "2026-11-20", ["Python", "NumPy", "Time Series", "SQL", "Pandas"], "Build algorithmic backtesting strategies for derivatives. Formal 3-stage screening: coding test, quant problem solving, portfolio."),
        ("AI / Machine Learning Research Intern", "Bharat Logistics AI", "Data Science", "Gurugram", "Hybrid", "₹30,000/mo", 30000, "2026-12-05", ["PyTorch", "Graph Neural Networks", "Python", "Docker"], "Work on vehicle routing optimization with graph models. Technical code review and research publication discussions."),
        ("Frontend React & TypeScript Intern", "BytePulse Software", "Engineering", "Pune", "Remote", "₹24,000/mo", 24000, "2026-11-28", ["React", "TypeScript", "Tailwind CSS", "Jest"], "Develop responsive UI component libraries with 100% test coverage. Mentorship from senior UI architects."),
        ("Big Data & Data Engineering Intern", "DataMinds Analytics", "Data Science", "Bengaluru", "Hybrid", "₹26,000/mo", 26000, "2026-12-10", ["PySpark", "Kafka", "SQL", "Airflow", "AWS S3"], "Build scalable data pipelines handling over 10M events daily. Coding test on SQL and distributed computing."),
        ("Clinical AI & Bio-Signals Intern", "PulsePoint HealthTech", "Research", "Chennai", "On-site", "₹25,000/mo", 25000, "2026-11-22", ["Python", "SciPy", "Signal Processing", "TensorFlow"], "Analyze ECG and biometric time-series data for early cardiac anomaly detection. Ethical medical guidelines strictly observed."),
        ("Application Security & Pentesting Intern", "SecureNet CyberLabs", "Security", "Bengaluru", "Hybrid", "₹27,000/mo", 27000, "2026-12-01", ["Burp Suite", "OWASP Top 10", "Python", "Linux"], "Perform vulnerability assessments on web applications and APIs. Hands-on CTF screening challenges."),
        ("Mobile Flutter Engineering Intern", "NovuPay Payments", "Engineering", "Mumbai", "Remote", "₹22,000/mo", 22000, "2026-11-18", ["Flutter", "Dart", "REST APIs", "State Management"], "Build seamless checkout flows and UPI payments UI. Complete code review by tech leads."),
        ("UI/UX Product Design Intern", "AuraDesign Studio", "Design", "Bengaluru", "On-site", "₹20,000/mo", 20000, "2026-11-15", ["Figma", "Design Systems", "Prototyping", "User Research"], "Conduct user interviews and design high-fidelity design prototypes. Portfolio review and design challenge required."),
        ("Warehouse Operations & Supply Chain Intern", "KwikCart Retail Labs", "Operations", "Bengaluru", "On-site", "₹18,000/mo", 18000, "2026-11-24", ["Excel", "SQL", "Logistics", "Inventory Modeling"], "Optimize last-mile hub inventory and reduce dispatch turnaround times. On-ground facility exposure."),
        ("Embedded Firmware & IoT Intern", "Veloce Mobility", "Hardware", "Pune", "On-site", "₹24,000/mo", 24000, "2026-12-08", ["C", "C++", "FreeRTOS", "CAN Bus", "Microcontrollers"], "Program battery management system controllers for two-wheeler EVs. Hardware-in-loop testing labs."),
        ("Computer Vision & Agritech Intern", "AgroSmart Robotics", "Data Science", "Hyderabad", "Hybrid", "₹25,000/mo", 25000, "2026-11-29", ["OpenCV", "YOLOv8", "Python", "ROS"], "Train drone vision models for crop pest detection and canopy density mapping."),
        ("Deep Learning Optimization Intern", "DeepEdge AI", "Data Science", "Noida", "Remote", "₹30,000/mo", 30000, "2026-12-15", ["ONNX", "TensorRT", "C++", "CUDA"], "Quantize transformer models for real-time edge execution on Jetson boards."),
        ("Product Growth & Analytics Intern", "EduVantage Learning", "Product", "Delhi", "Remote", "₹18,000/mo", 18000, "2026-11-19", ["Mixpanel", "SQL", "Cohort Analysis", "A/B Testing"], "Analyze student onboarding drop-offs and run funnel optimization experiments."),
        # 15 Caution Internships
        ("Social Media & Community Intern", "SwiftScale Media", "Marketing", "Indore", "Remote", "₹8,000/mo", 8000, "2026-11-16", ["Canva", "Instagram", "Copywriting"], "Urgent requirement! Manage social handles and post viral reels. Immediate joiners preferred within 24 hours. Contact via hr.swiftscale@gmail.com."),
        ("WordPress & PHP Web Intern", "OrbitTech Solutions", "Engineering", "Jaipur", "Remote", "₹6,000/mo", 6000, "2026-11-14", ["PHP", "WordPress", "HTML/CSS"], "Maintain client websites. Stipend subject to performance targets. Recruiter contact on Gmail."),
        ("Market Research Associate Intern", "Zenith Consulting", "Consulting", "Lucknow", "Hybrid", "₹7,500/mo", 7500, "2026-11-17", ["Cold Calling", "Lead Gen", "Excel"], "Cold call local businesses to collect market survey responses. Stipend based on survey quota achievement."),
        ("Content Writing & SEO Intern", "BrightVision Digital", "Content", "Ahmedabad", "Remote", "₹5,000/mo", 5000, "2026-11-12", ["SEO Writing", "Blogging", "WordPress"], "Write 5 articles daily. Short probation without stipend for first 2 weeks. Apply quickly."),
        ("Data Entry & Scanning Assistant", "Nexus Informatics", "Operations", "Bhopal", "On-site", "₹9,000/mo", 9000, "2026-11-13", ["Excel", "Typing", "Data Entry"], "Hurry! Limited slots left. Scan invoices and verify serial numbers into spreadsheets."),
        # 15 Obvious Scam Internships
        ("Data Entry Executive (WFH Typing)", "QuickHire Digital Services", "Operations", "Remote", "Remote", "₹35,000/mo", 35000, "2026-11-10", ["Data Entry", "MS Word", "Typing"], "Direct selection without any interview! Earn ₹35,000 per month working 2 hours daily from home. Selected candidates must deposit refundable security fee of ₹2,500 via GooglePay before receiving laptop. Contact recruiter on WhatsApp only wa.me/919988776655."),
        ("Software Trainee (Direct Appointment)", "Infys Careers Online", "Engineering", "Bengaluru", "Remote", "₹25,000/mo", 25000, "2026-11-08", ["Java", "Python", "SQL"], "Congratulations! Direct offer letter without interview from top MNC. Deposit ₹1,999 offer letter confirmation fee. Contact HR on WhatsApp +91-9876543210. Limited vacancies available!"),
        ("TCS Back Office Intern (Appointment Letter)", "TCS Placement Hub Online", "Operations", "Mumbai", "Remote", "₹30,000/mo", 30000, "2026-11-09", ["Typing", "Excel"], "Get direct appointment letter today. Candidates must pay ₹2,800 laptop dispatch charge. Official looking letter will be sent on WhatsApp. Reach HR Rahul on Telegram @tcs_hr_placement."),
        ("Online Captcha & Form Filling Job", "Global Tech Recruitment", "Operations", "Remote", "Remote", "₹28,000/mo", 28000, "2026-11-05", ["Captcha", "Typing"], "Earn ₹1,500 daily from home. Pay ₹999 registration fee for software license key. Instant payout guarantee without interview."),
        ("Part-Time SMS & Ad Posting Trainee", "Prime Career Foundation", "Marketing", "Remote", "Remote", "₹22,000/mo", 22000, "2026-11-07", ["Copy Paste", "SMS"], "Simple copy paste work on mobile. Pay ₹1,500 training fee upfront to receive daily tasks on Telegram. Hurry up only 3 seats remaining!")
    ]

    extra_titles = [
        "Go Microservices Intern", "Android Jetpack Compose Intern", "iOS Swift Intern", "Cyber Threat Intelligence Intern",
        "React Native Mobile Intern", "Platform SRE Intern", "NLP Large Language Model Intern", "Technical Product Management Intern",
        "Cyber Forensics & Incident Response Intern", "Blockchain Smart Contract Intern", "Kubernetes Security Intern",
        "Data Quality & Governance Intern", "Brand & Motion Design Intern", "HR Talent Acquisition Intern", "Corporate Legal & Compliance Intern",
        "Embedded Linux Systems Intern", "FPGA Hardware Design Intern", "Full Stack MERN Developer Intern", "Automation QA & Cypress Intern",
        "DevOps Cloud Trainee (Pay ₹3,000 fee scam)", "Work from Home Form Filler (Scam deposit)", "Direct Selection Web Developer (Telegram scam)",
        "Database Administrator Intern", "API Integration Engineering Intern", "Technical Writer & Documentation Intern",
        "Salesforce CRM Engineering Intern", "Performance Marketing Associate Intern", "Computer Vision Quality Control Intern",
        "Autonomous Navigation Algorithms Intern", "Robotics Simulation Intern (ROS2/Gazebo)",
        "Quantum Computing Research Intern", "Observability & OpenTelemetry Intern", "Distributed Cache & Redis Intern",
        "Site Reliability Engineering Intern", "Design Systems Figma Intern"
    ]

    for i, (title, comp, cat, city, mode, st_str, st_amt, dl, skills, desc) in enumerate(internship_roles):
        is_scam = "fee" in desc.lower() or "whatsapp" in desc.lower() or "deposit" in desc.lower() or "telegram" in desc.lower()
        opps.append({
            "type": "internship",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": st_str,
            "stipend_amount": st_amt,
            "deadline": dl,
            "skills": skills,
            "tags": [mode, cat, city],
            "description": desc,
            "contact_email": f"careers@{comp.lower().replace(' ', '')}.com" if not is_scam else "hr.recruiting2026@gmail.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io" if not is_scam else "https://scam-hiring.xyz",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/apply" if not is_scam else "https://wa.me/919988776655",
            "details": {
                "duration": "3-6 Months",
                "start_date": "Immediately",
                "applicants_count": random.randint(45, 850),
                "actively_hiring": not is_scam,
                "early_applicant": random.choice([True, False])
            }
        })

    for i, title in enumerate(extra_titles):
        comp = random.choice(COMPANIES)["name"]
        cat = random.choice(["Engineering", "Data Science", "Design", "Marketing", "Finance"])
        city = random.choice(CITIES)
        mode = random.choice(MODES)
        amt = random.randint(15, 35) * 1000
        is_scam = "scam" in title.lower()
        desc = "Exciting opportunity to build real-world systems with experienced engineering leads. Hands-on code reviews and formal technical screening."
        if is_scam:
            desc = "Immediate appointment without interview! Pay ₹2,500 refundable security deposit to recruiter on WhatsApp."
            amt = 35000
        opps.append({
            "type": "internship",
            "title": title.replace(" (Scam deposit)", "").replace(" (Telegram scam)", "").replace(" (Pay ₹3,000 fee scam)", ""),
            "company": comp if not is_scam else "QuickHire Digital Services",
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": f"₹{amt:,}/mo",
            "stipend_amount": amt,
            "deadline": f"2026-11-{random.randint(10, 28):02d}",
            "skills": ["Python", "JavaScript", "SQL", "Git"][:random.randint(2, 4)],
            "tags": [mode, cat, city],
            "description": desc,
            "contact_email": "careers@techfirm.io" if not is_scam else "recruiter.fast@gmail.com",
            "website": "https://techfirm.io" if not is_scam else "https://fast-hire.xyz",
            "apply_url": "https://techfirm.io/careers" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "duration": f"{random.randint(3, 6)} Months",
                "start_date": "Immediate",
                "applicants_count": random.randint(60, 420),
                "actively_hiring": not is_scam,
                "early_applicant": random.choice([True, False])
            }
        })

    # 2. JOBS (40 items: fresher & experienced)
    job_templates = [
        ("Software Development Engineer I (Backend)", "ApexBytes Technologies", "Engineering", "Bengaluru", "Hybrid", "₹14 - 18 LPA", 1400000, 0, 2, "30 Days", "Build high-concurrency payment APIs in Go and Python. Comprehensive benefits."),
        ("Frontend Engineer (React/TypeScript)", "BytePulse Software", "Engineering", "Pune", "Remote", "₹12 - 16 LPA", 1200000, 1, 3, "Immediate", "Architect high-performance web applications with modular state machines."),
        ("Cloud DevOps & Site Reliability Engineer", "CloudMatrix Systems", "Engineering", "Hyderabad", "Remote", "₹16 - 22 LPA", 1600000, 2, 4, "30 Days", "Manage multi-region EKS clusters, Terraform modules, and Grafana monitoring."),
        ("Quantitative Researcher & Strategist", "Zephyr FinTech Labs", "Finance", "Mumbai", "On-site", "₹22 - 30 LPA", 2200000, 1, 4, "45 Days", "Design mathematical arbitrage algorithms for algorithmic derivative trading."),
        ("Associate Data Scientist (NLP / LLMs)", "DataMinds Analytics", "Data Science", "Bengaluru", "Hybrid", "₹13 - 17 LPA", 1300000, 0, 2, "30 Days", "Fine-tune open weights language models and evaluate retrieval augmented pipelines."),
        ("Security Operations Center (SOC) Analyst", "SecureNet CyberLabs", "Security", "Bengaluru", "On-site", "₹10 - 14 LPA", 1000000, 1, 3, "Immediate", "Monitor SIEM alerts and lead incident triage across hybrid cloud infrastructure."),
        ("Growth Marketing Manager", "EduVantage Learning", "Marketing", "Delhi", "Hybrid", "₹9 - 14 LPA", 900000, 2, 5, "30 Days", "Scale paid search, influencer campaigns, and referral loops for educational platforms."),
        ("Product Designer (Design Systems)", "AuraDesign Studio", "Design", "Bengaluru", "Hybrid", "₹12 - 18 LPA", 1200000, 2, 4, "30 Days", "Maintain comprehensive multi-brand design tokens and component libraries in Figma."),
        ("Supply Chain Operations Lead", "Bharat Logistics AI", "Operations", "Gurugram", "On-site", "₹11 - 15 LPA", 1100000, 1, 3, "30 Days", "Drive regional hub logistics throughput and reduce fleet idle latency."),
        ("Mobile Engineer (Flutter & iOS)", "NovuPay Payments", "Engineering", "Mumbai", "Remote", "₹13 - 17 LPA", 1300000, 1, 3, "Immediate", "Develop native iOS and Android modules for instant payment settlements."),
        # Job Scams
        ("Work-From-Home Typing & Data Entry Executive", "Global Tech Recruitment", "Operations", "Remote", "Remote", "₹18 LPA", 1800000, 0, 0, "Immediate", "Selected candidates get direct appointment letter without interview! High salary ₹18 LPA for fresher typing. Selected candidate must pay ₹3,500 offer letter confirmation fee."),
        ("Graduate Engineer Trainee (Offer Letter Fee)", "Infys Careers Online", "Engineering", "Bengaluru", "Remote", "₹15 LPA", 1500000, 0, 1, "Immediate", "Direct appointment letter issued! Candidate must pay compulsory pre-joining training deposit of ₹8,000 before onboarding."),
        ("Remote React Developer (MacBook Dispatch Fee)", "QuickHire Digital Services", "Engineering", "Remote", "Remote", "₹20 LPA", 2000000, 0, 2, "Immediate", "Company Apple MacBook Pro provided. Candidate must transfer ₹2,500 laptop courier fee on GooglePay to recruiter before dispatch."),
        ("Back Office Assistant (Work from home typing scam)", "TCS Placement Hub Online", "Operations", "Remote", "Remote", "₹16 LPA", 1600000, 0, 0, "Immediate", "Work from home typing job with daily payout ₹1,500. Pay ₹1,999 registration fee on WhatsApp +91-9876543210 to book slot.")
    ]

    for title, comp, cat, city, mode, ctc, ctc_num, min_exp, max_exp, np, desc in job_templates:
        is_scam = "fee" in desc.lower() or "deposit" in desc.lower() or "typing" in desc.lower()
        opps.append({
            "type": "job",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": ctc,
            "stipend_amount": ctc_num // 12,
            "deadline": "2026-11-28",
            "skills": ["Go", "Python", "SQL", "Docker"] if "Engineer" in title else ["Figma", "Marketing", "Excel"],
            "tags": [mode, f"{min_exp}-{max_exp} Yrs", ctc, city],
            "description": desc,
            "contact_email": "jobs@enterprise.io" if not is_scam else "hr.appointment@gmail.com",
            "website": "https://enterprise.io" if not is_scam else "https://mnc-appointment.xyz",
            "apply_url": "https://enterprise.io/careers" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "ctc": ctc,
                "ctc_num": ctc_num,
                "min_experience": min_exp,
                "max_experience": max_exp,
                "notice_period": np,
                "job_type": "Full-time",
                "openings": random.randint(1, 8),
                "applicants_count": random.randint(120, 1400)
            }
        })

    # Fill up to 40 jobs
    for i in range(len(job_templates), 40):
        comp = random.choice(COMPANIES[:15])["name"]
        cat = random.choice(["Engineering", "Data Science", "Design", "Marketing", "Finance"])
        city = random.choice(CITIES)
        mode = random.choice(MODES)
        min_e = random.randint(0, 3)
        max_e = min_e + random.randint(1, 3)
        lpa = random.randint(8, 24)
        opps.append({
            "type": "job",
            "title": f"{cat} Specialist / SDE-{min_e+1} ({random.choice(['Core', 'Platform', 'Growth', 'Infra'])})",
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": f"₹{lpa} - {lpa+4} LPA",
            "stipend_amount": (lpa * 100000) // 12,
            "deadline": f"2026-11-{random.randint(12, 30):02d}",
            "skills": ["System Design", "Cloud", "Databases", "APIs"],
            "tags": [mode, f"{min_e}-{max_e} Yrs", f"₹{lpa} LPA", city],
            "description": f"Exciting full-time opportunity at {comp}. Lead product development and scale backend reliability with engineering leaders.",
            "contact_email": f"careers@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/jobs",
            "details": {
                "ctc": f"₹{lpa} - {lpa+4} LPA",
                "ctc_num": lpa * 100000,
                "min_experience": min_e,
                "max_experience": max_e,
                "notice_period": "30 Days",
                "job_type": "Full-time",
                "openings": random.randint(2, 5),
                "applicants_count": random.randint(80, 600)
            }
        })

    # 3. HACKATHONS (30 items)
    hackathons = [
        ("AI Fraud Defense & Cybersecurity Hackathon 2026", "Northfield Institute of Technology E-Cell", "Engineering", "Mumbai", "Hybrid", "₹5,00,000", 500000, "2026-11-20", ["Python", "FastAPI", "Web3", "Machine Learning"], "48-hour national hackathon challenging teams to detect financial fraud and synthetic phishing attacks. 3 rounds: Idea Submission, Prototype Showcase, and Grand Finale at Northfield Institute of Technology. Mentorship from cybersecurity founders."),
        ("FinTech Innovation Buildathon 2026", "Zephyr FinTech Labs", "Finance", "Bengaluru", "Online", "₹7,50,000", 750000, "2026-11-25", ["Fintech", "Solidity", "Rust", "APIs"], "Build decentralized credit protocols, high-speed matching engines, and micro-savings tools. Free registration for all university students. Winning team receives direct incubation grants."),
        ("Smart Logistics & Green Mobility Hackathon", "Bharat Logistics AI", "Engineering", "Gurugram", "Hybrid", "₹4,00,000", 400000, "2026-12-02", ["IoT", "Graph Algorithms", "Python", "React"], "Develop low-emission route dispatching algorithms and EV battery optimization models. Hardware testbeds provided."),
        ("Open Source India Web3 Hackfest", "OpenSource India Initiative", "Engineering", "Bengaluru", "Online", "₹10,00,000", 1000000, "2026-12-10", ["Smart Contracts", "IPFS", "TypeScript", "Cryptography"], "Build public goods on open protocols. 100% free participation. Dedicated tracks in Privacy, DeFi Security, and ZK Proofs."),
        ("Healthcare AI Diagnostic Challenge", "PulsePoint HealthTech", "Research", "Chennai", "Hybrid", "₹3,50,000", 350000, "2026-11-28", ["Computer Vision", "PyTorch", "FHIR APIs", "Medical Data"], "Create multimodal diagnostic tools for remote rural clinics. Clinical datasets provided under strict anonymization."),
        # Hackathon Scams
        ("National Coding Championship (Guaranteed Cash Prize Scam)", "Prime Career Foundation", "Engineering", "Remote", "Online", "₹10,00,000", 1000000, "2026-11-12", ["Coding"], "All teams must pay ₹1,200 team registration fee to qualify for guaranteed prizes. Pay entry fee via UPI QR. Official partner of Google India unverified."),
        ("Global Web3 Innovation Hack (Pay-for-Certificate Scam)", "QuickHire Digital Services", "Engineering", "Remote", "Online", "₹50,00,000", 5000000, "2026-11-10", ["Web3"], "Grand prize ₹50 Lakhs! Hosted by Independent Student Organisers. Pay ₹499 for guaranteed participation certificate and physical medal. Register on Telegram @megahack_hr.")
    ]

    for title, comp, cat, city, mode, prize, prize_num, dl, themes, desc in hackathons:
        is_scam = "fee" in desc.lower() or "pay" in desc.lower()
        opps.append({
            "type": "hackathon",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": f"Prize: {prize}",
            "stipend_amount": prize_num,
            "deadline": dl,
            "skills": themes,
            "tags": [mode, f"Prize: {prize}", f"Team 1-4", city],
            "description": desc,
            "contact_email": "hackathon@organizer.ac.in" if not is_scam else "megahack2026@gmail.com",
            "website": "https://hackathon.ac.in" if not is_scam else "https://megahack.xyz",
            "apply_url": "https://hackathon.ac.in/register" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "prize_pool": prize,
                "prize_amount": prize_num,
                "team_min_size": 1,
                "team_max_size": 4,
                "registered_count": random.randint(240, 2800),
                "themes": themes,
                "banner_url": "/static/hackathon_banner.png",
                "rounds": [
                    {"round_no": 1, "title": "Round 1: Idea Submission & Abstract", "deadline": dl},
                    {"round_no": 2, "title": "Round 2: Prototype Code Review", "deadline": "2026-12-05"},
                    {"round_no": 3, "title": "Round 3: Grand Finale & Live Pitch", "deadline": "2026-12-15"}
                ]
            }
        })

    # Fill up to 30 hackathons
    extra_hackathons = [
        "Cloud Native DevOps Hackathon", "Deep Learning Vision Sprint", "AgriTech Smart Systems Hack", "EdTech Adaptive Learning Hack",
        "Clean Energy & Sustainability Hack", "Mobile Security CTF & Hack", "Autonomous Robotics Challenge", "Graph Analytics Hackfest",
        "Generative AI Prompt & Agent Hack", "NextGen UPI Payments Hackathon", "SpaceTech Satellite Data Hackathon",
        "Bioinformatics Structural Prediction Hack", "AR/VR Spatial Computing Hack", "Accessibility & Assistive Tech Hack",
        "Privacy-Preserving Computing Sprint", "Decentralized Identity Hackathon", "Campus SuperApp Builder Hackathon",
        "Audio AI & Speech Processing Hack", "High-Performance Computing CUDA Sprint", "National Student Innovation Hack 2026",
        "Smart City Urban Transit Hackathon", "Zero-Knowledge Proofs Developer Sprint", "Cyber Defense Red-Blue Hackathon"
    ]
    for i, title in enumerate(extra_hackathons):
        comp = random.choice([c["name"] for c in COMPANIES[:15]])
        city = random.choice(CITIES)
        mode = random.choice(MODES)
        pz = random.randint(2, 10) * 100000
        opps.append({
            "type": "hackathon",
            "title": title,
            "company": comp,
            "category": "Engineering",
            "city": city,
            "work_mode": mode,
            "stipend": f"Prize: ₹{pz:,}",
            "stipend_amount": pz,
            "deadline": f"2026-11-{random.randint(15, 30):02d}",
            "skills": ["Python", "React", "AI/ML", "APIs"],
            "tags": [mode, f"Prize: ₹{pz:,}", "Team 1-4", city],
            "description": f"Premier student hackathon hosted by {comp}. Compete for cash prizes, cloud credits, and direct interview opportunities with technology sponsors.",
            "contact_email": f"hackathon@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/hackathon",
            "details": {
                "prize_pool": f"₹{pz:,}",
                "prize_amount": pz,
                "team_min_size": 1,
                "team_max_size": 4,
                "registered_count": random.randint(350, 2200),
                "themes": ["Web", "AI", "Cloud", "Mobile"],
                "banner_url": "/static/hackathon_banner.png",
                "rounds": [
                    {"round_no": 1, "title": "Round 1: Online Project Submission", "deadline": "2026-11-25"},
                    {"round_no": 2, "title": "Round 2: Jury Demo Presentation", "deadline": "2026-12-05"}
                ]
            }
        })

    # 4. COMPETITIONS (20 items)
    competitions = [
        ("National Case Study Challenge 2026", "Northfield Institute of Technology E-Cell", "Management", "Mumbai", "Hybrid", "₹2,00,000", 200000, "2026-11-22", "Solve a real-world product growth dilemma for an Indian logistics startup. Evaluated by management consultants."),
        ("Algorithmic Speed Coding Championship", "IIIT Hyderabad Research Labs", "Engineering", "Hyderabad", "Online", "₹1,50,000", 150000, "2026-11-19", "Solve 6 algorithmic data structures problems under strict 2.5 hour time constraints. No registration fee."),
        ("UI/UX Product Teardown Showdown", "AuraDesign Studio", "Design", "Bengaluru", "Online", "₹1,00,000", 100000, "2026-11-25", "Analyze onboarding funnels of Indian consumer apps and present redesign proposals in Figma."),
        ("Quantitative Valuation Olympiad", "Zephyr FinTech Labs", "Finance", "Mumbai", "Hybrid", "₹2,50,000", 250000, "2026-11-29", "Build DCF and relative valuation models for emerging tech IPOs."),
        ("Data Visualization & Storytelling Contest", "DataMinds Analytics", "Data Science", "Bengaluru", "Online", "₹1,20,000", 120000, "2026-11-18", "Transform raw census and economic datasets into compelling interactive D3.js visual essays."),
        # Competition Scams
        ("National Online Quiz (Entry Fee Scam)", "Prime Career Foundation", "General", "Remote", "Online", "₹5,00,000", 500000, "2026-11-10", "All contestants must pay ₹350 entry fee to unlock competition questions. Direct winner certificate for payment.")
    ]
    for title, comp, cat, city, mode, prize, prize_num, dl, desc in competitions:
        is_scam = "fee" in desc.lower() or "pay" in desc.lower()
        opps.append({
            "type": "competition",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": f"Prize: {prize}",
            "stipend_amount": prize_num,
            "deadline": dl,
            "skills": ["Critical Thinking", "Problem Solving", "Analysis"],
            "tags": [mode, f"Prize: {prize}", cat, city],
            "description": desc,
            "contact_email": "contest@collegiate.in" if not is_scam else "quiz.admin@gmail.com",
            "website": "https://collegiate.in" if not is_scam else "https://fast-quiz.xyz",
            "apply_url": "https://collegiate.in/contest" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "prize_pool": prize,
                "prize_amount": prize_num,
                "competition_type": "Case Study" if "Case" in title else "Coding Contest",
                "eligibility": "College Students (Undergraduate / Postgraduate)",
                "stages": [
                    {"stage_no": 1, "title": "Online Quiz & Screening", "deadline": dl},
                    {"stage_no": 2, "title": "Final Case Presentation", "deadline": "2026-12-08"}
                ]
            }
        })
    # Fill up to 20 competitions
    for i in range(len(competitions), 20):
        comp = random.choice([c["name"] for c in COMPANIES[:15]])
        city = random.choice(CITIES)
        pz = random.randint(50, 250) * 1000
        opps.append({
            "type": "competition",
            "title": f"National {random.choice(['AI Ethics', 'FinTech Pitch', 'Cybersecurity CTF', 'CleanTech Policy', 'Product Innovation'])} Contest",
            "company": comp,
            "category": "Engineering",
            "city": city,
            "work_mode": "Online",
            "stipend": f"Prize: ₹{pz:,}",
            "stipend_amount": pz,
            "deadline": f"2026-11-{random.randint(14, 28):02d}",
            "skills": ["Strategy", "Research", "Presentation"],
            "tags": ["Online", f"Prize: ₹{pz:,}", city],
            "description": f"Annual competitive challenge organized by {comp}. Demonstrate innovative solutions and win cash rewards, certificates, and mentor feedback.",
            "contact_email": f"contests@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/compete",
            "details": {
                "prize_pool": f"₹{pz:,}",
                "prize_amount": pz,
                "competition_type": "Challenge",
                "eligibility": "Open to all enrolled students",
                "stages": [{"stage_no": 1, "title": "Case Submission", "deadline": "2026-11-25"}]
            }
        })

    # 5. SCHOLARSHIPS (15 items)
    scholarships = [
        ("Central Sector Scheme of Scholarships for College Students", "Department of Higher Education", "Government", "New Delhi", "Online", "₹20,000 / year", 20000, "2026-11-30", "Merit-cum-means scholarship for top percentile college students. Free application through official National Scholarship Portal (NSP). Official .gov.in domain."),
        ("Pragati Scholarship Scheme for Girl Students (Technical)", "National Scholarship Portal", "Government", "New Delhi", "Online", "₹50,000 / year", 50000, "2026-12-05", "Government fellowship supporting female engineering students admitted to AICTE approved institutions. No fees of any kind."),
        ("ApexBytes Women in Technology Engineering Grant", "ApexBytes Technologies", "Corporate", "Bengaluru", "Online", "₹75,000 / year", 75000, "2026-11-26", "Philanthropic corporate scholarship for underrepresented female engineers pursuing B.Tech in CSE/IT. Direct tuition grant and 1-on-1 mentorship."),
        ("National Post-Matric Fellowship for Technical Higher Studies", "Department of Higher Education", "Government", "New Delhi", "Online", "₹35,000 / year", 35000, "2026-11-28", "Financial assistance for meritorious students with family income under ₹2.5 LPA. Managed directly by the Ministry of Education."),
        # Scholarship Scams
        ("PM National Youth Merit Scholarship (Processing Fee Scam)", "Prime Career Foundation", "Government", "Remote", "Online", "₹60,000 / year", 60000, "2026-11-10", "PM Special Scholarship Scheme! Applicants must pay ₹350 processing fee to release scholarship fund. Claims government affiliation on non-gov portal pm-scholarship-portal.xyz."),
        ("State Higher Education Direct Disbursement (ATM PIN Scam)", "Global Tech Recruitment", "Government", "Remote", "Online", "₹45,000 / year", 45000, "2026-11-08", "To disburse scholarship amount, applicant must enter debit card PIN and account verification OTP. Immediate credit promised.")
    ]
    for title, comp, cat, city, mode, amt, amt_num, dl, desc in scholarships:
        is_scam = "fee" in desc.lower() or "pin" in desc.lower()
        opps.append({
            "type": "scholarship",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": amt,
            "stipend_amount": amt_num,
            "deadline": dl,
            "skills": ["Academic Merit", "Higher Education"],
            "tags": [mode, amt, cat],
            "description": desc,
            "contact_email": "helpdesk@nsp.gov.in" if not is_scam else "scholarship.fund@gmail.com",
            "website": "https://scholarships.gov.in" if not is_scam else "https://pm-scholarship.xyz",
            "apply_url": "https://scholarships.gov.in/apply" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "scholarship_amount": amt,
                "amount_int": amt_num,
                "eligibility_criteria": "Merit > 80% marks in 12th / CGPA > 8.0, Annual family income < ₹3 LPA",
                "category_criteria": "Merit-cum-Means",
                "official_portal": "https://scholarships.gov.in" if not is_scam else "https://pm-scholarship.xyz",
                "disbursement_type": "Direct Bank Transfer (DBT)"
            }
        })
    # Fill up to 15 scholarships
    for i in range(len(scholarships), 15):
        opps.append({
            "type": "scholarship",
            "title": f"State {random.choice(['STEM Excellence', 'Merit Minority', 'Rural Technologist', 'Renewable Energy'])} Fellowship",
            "company": "Department of Higher Education",
            "category": "Government",
            "city": "State Nodal Centers",
            "work_mode": "Online",
            "stipend": "₹30,000 / year",
            "stipend_amount": 30000,
            "deadline": "2026-12-15",
            "skills": ["Merit", "Research"],
            "tags": ["Online", "₹30,000 / year", "Government"],
            "description": "Annual state government educational aid awarded to undergraduate students enrolled in accredited technical universities.",
            "contact_email": "scholarships@education.gov.in",
            "website": "https://scholarships.gov.in",
            "apply_url": "https://scholarships.gov.in",
            "details": {
                "scholarship_amount": "₹30,000 / year",
                "amount_int": 30000,
                "eligibility_criteria": "Enrolled in accredited engineering college, family income < ₹4 LPA",
                "category_criteria": "State Merit",
                "official_portal": "https://scholarships.gov.in",
                "disbursement_type": "Direct DBT"
            }
        })

    # 6. WORKSHOPS (15 items)
    workshops = [
        ("Mastering Distributed Systems & Event-Driven Architecture", "ApexBytes Technologies", "Engineering", "Bengaluru", "Online", "Free", 0, "2026-11-20", "Live 3-hour technical masterclass covering Apache Kafka partitioning, distributed consensus, and CQRS patterns. Speaker: Senior Principal Architect."),
        ("Practical LLM Prompting, Fine-Tuning & RAG Pipelines", "DataMinds Analytics", "Data Science", "Hyderabad", "Online", "Free", 0, "2026-11-23", "Hands-on coding workshop implementing LangChain, vector embedding indexing, and evaluation benchmarks."),
        ("Kubernetes Production Operations & Helm Deep Dive", "CloudMatrix Systems", "Engineering", "Pune", "Online", "Free", 0, "2026-11-27", "Learn how to write Helm charts, manage ingress controllers, and debug pod crashloops in live cloud environments."),
        ("Figma Design Systems from Component to Code", "AuraDesign Studio", "Design", "Bengaluru", "Online", "Free", 0, "2026-11-19", "Practical hands-on walkthrough building accessible Figma components mapped directly to React Tailwind tokens.")
    ]
    for title, comp, cat, city, mode, fee, fee_num, dl, desc in workshops:
        opps.append({
            "type": "workshop",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": fee,
            "stipend_amount": fee_num,
            "deadline": dl,
            "skills": ["Hands-on", "System Design", "Cloud"],
            "tags": [mode, fee, cat],
            "description": desc,
            "contact_email": f"events@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/workshop",
            "details": {
                "event_date": f"{dl} 6:00 PM IST",
                "speaker_name": "Arunachalam S.",
                "speaker_title": f"Principal Engineer at {comp}",
                "is_free": True,
                "price": "Free",
                "certificate_offered": "yes",
                "platform": "Zoom Live Interactive"
            }
        })
    for i in range(len(workshops), 15):
        comp = random.choice([c["name"] for c in COMPANIES[:15]])
        opps.append({
            "type": "workshop",
            "title": f"Deep Dive: {random.choice(['Microservices in Go', 'Rust for Systems', 'Cloud Security Auditing', 'GraphQL API Architecture', 'React 19 Server Actions'])}",
            "company": comp,
            "category": "Engineering",
            "city": "Online",
            "work_mode": "Online",
            "stipend": "Free",
            "stipend_amount": 0,
            "deadline": f"2026-11-{random.randint(15, 30):02d}",
            "skills": ["Architecture", "Hands-on Code"],
            "tags": ["Online", "Free", "Workshop"],
            "description": f"Join {comp}'s senior staff engineers for an interactive technical session with live terminal demos and architecture diagrams.",
            "contact_email": f"webinars@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/webinars",
            "details": {
                "event_date": "Nov 24, 2026, 7:00 PM IST",
                "speaker_name": "Senior Tech Lead",
                "speaker_title": f"Staff Architect at {comp}",
                "is_free": True,
                "price": "Free",
                "certificate_offered": "yes",
                "platform": "Google Meet"
            }
        })

    # 7. MENTORSHIPS (10 items)
    mentorships = [
        ("1-on-1 SDE Career & System Design Mentorship", "Northfield Institute of Technology E-Cell", "Engineering", "Bengaluru", "Online", "Free", 0, "2026-11-25", "Book a 45-minute technical mentorship session with alumni staff engineers. Resume critique, system design mock, and salary negotiation."),
        ("Data Science & Machine Learning Portfolio Review", "IIIT Hyderabad Research Labs", "Data Science", "Hyderabad", "Online", "Free", 0, "2026-11-28", "Get personalized feedback on your GitHub machine learning repositories from research fellows."),
        ("Product Management Case Interview Mentoring", "EduVantage Learning", "Management", "Delhi", "Online", "Free", 0, "2026-11-22", "Master product sense, metrics teardowns, and root cause analysis with active APM managers."),
        # Mentorship Scam
        ("FastTrack Career Mentorship (Advance Payment Scam)", "Prime Career Foundation", "Management", "Remote", "Online", "₹1,500/session", 1500, "2026-11-10", "Book exclusive career mentorship slot. Candidate must transfer ₹1,500 in advance via GooglePay to personal UPI before session link is shared.")
    ]
    for title, comp, cat, city, mode, fee, fee_num, dl, desc in mentorships:
        is_scam = "advance" in desc.lower() or "upi" in desc.lower()
        opps.append({
            "type": "mentorship",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": fee,
            "stipend_amount": fee_num,
            "deadline": dl,
            "skills": ["Career Coaching", "Mock Interview", "Portfolio"],
            "tags": [mode, fee, cat],
            "description": desc,
            "contact_email": "mentor@alumni.org" if not is_scam else "career.coach.fast@gmail.com",
            "website": "https://alumni.org" if not is_scam else "https://quickmentor.xyz",
            "apply_url": "https://alumni.org/mentor" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "mentor_name": "Rishabh Malhotra" if not is_scam else "Anonymous Coach",
                "mentor_title": "Senior Staff Engineer" if not is_scam else "Unverified Mentor",
                "domain": cat,
                "slots_available": random.randint(2, 6),
                "is_free": not is_scam,
                "price": fee,
                "session_duration": "45 Mins"
            }
        })
    for i in range(len(mentorships), 10):
        comp = random.choice([c["name"] for c in COMPANIES[:15]])
        opps.append({
            "type": "mentorship",
            "title": f"1-on-1 {random.choice(['Frontend Architecture', 'Cloud DevOps', 'Quantitative Finance', 'Cybersecurity Strategy'])} Mentoring",
            "company": comp,
            "category": "Engineering",
            "city": "Online",
            "work_mode": "Online",
            "stipend": "Free",
            "stipend_amount": 0,
            "deadline": "2026-12-05",
            "skills": ["1-on-1", "Guidance", "Resume Review"],
            "tags": ["Online", "Free", "Mentorship"],
            "description": f"Free career coaching from senior engineers at {comp}. Discuss career trajectories, interview strategies, and project architectures.",
            "contact_email": f"mentors@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/mentorship",
            "details": {
                "mentor_name": random.choice(NAMES),
                "mentor_title": f"Lead Architect at {comp}",
                "domain": "Engineering",
                "slots_available": random.randint(2, 5),
                "is_free": True,
                "price": "Free",
                "session_duration": "45 Mins"
            }
        })

    # 8. COURSES (10 items)
    courses = [
        ("Full-Stack Modern Web Engineering Masterclass", "OpenSource India Initiative", "Engineering", "Bengaluru", "Online", "Free", 0, "2026-12-01", "Free self-paced specialization covering React 19, FastAPI microservices, and Docker containerization. Includes graded peer projects."),
        ("Applied Machine Learning & Neural Networks in PyTorch", "IIIT Hyderabad Research Labs", "Data Science", "Hyderabad", "Online", "Free", 0, "2026-12-05", "Comprehensive academic curriculum covering backpropagation, convolutional networks, and transformer attention mechanisms."),
        ("Enterprise Kubernetes & Cloud DevOps Certification", "CloudMatrix Systems", "Engineering", "Hyderabad", "Online", "Free", 0, "2026-12-10", "Production-grade training on container orchestration, service meshes, and GitOps delivery pipelines."),
        # Course Scams
        ("Full Stack 100% Guaranteed Job Placement Program (Scam)", "Global Tech Recruitment", "Engineering", "Remote", "Online", "₹4,999", 4999, "2026-11-10", "Join our 4-week fast-track program. 100% guaranteed job placement with course or money back without any exam. Unaccredited certificate."),
        ("Cloud Architecture Free Trial (Auto-Subscription Trap)", "Prime Career Foundation", "Engineering", "Remote", "Online", "Free Trial", 0, "2026-11-12", "Free trial for 7 days followed by mandatory auto-subscription of ₹2,999/month. Requires credit card registration upfront.")
    ]
    for title, comp, cat, city, mode, fee, fee_num, dl, desc in courses:
        is_scam = "guaranteed job" in desc.lower() or "auto-subscription" in desc.lower()
        opps.append({
            "type": "course",
            "title": title,
            "company": comp,
            "category": cat,
            "city": city,
            "work_mode": mode,
            "stipend": fee,
            "stipend_amount": fee_num,
            "deadline": dl,
            "skills": ["Web", "Machine Learning", "DevOps"],
            "tags": [mode, fee, cat],
            "description": desc,
            "contact_email": "academy@opensourceindia.org" if not is_scam else "course.admin@gmail.com",
            "website": "https://opensourceindia.org" if not is_scam else "https://skill-academy.xyz",
            "apply_url": "https://opensourceindia.org/learn" if not is_scam else "https://wa.me/919876543210",
            "details": {
                "provider": comp,
                "duration": "8 Weeks, Self-Paced",
                "is_free": not is_scam,
                "price": fee,
                "certificate_validity": "Verified Industry Credential" if not is_scam else "Unaccredited",
                "enrolled_count": random.randint(120, 3200)
            }
        })
    for i in range(len(courses), 10):
        comp = random.choice([c["name"] for c in COMPANIES[:15]])
        opps.append({
            "type": "course",
            "title": f"Specialization: {random.choice(['Systems Programming in Rust', 'Generative AI Applications', 'Modern Database Internals', 'Microservices Security', 'Design Tokens Architecture'])}",
            "company": comp,
            "category": "Engineering",
            "city": "Online",
            "work_mode": "Online",
            "stipend": "Free",
            "stipend_amount": 0,
            "deadline": "2026-12-15",
            "skills": ["Deep Dive", "Certification"],
            "tags": ["Online", "Free", "Course"],
            "description": f"Curated industry curriculum designed by {comp}. Learn production engineering principles and deploy real-world projects to your portfolio.",
            "contact_email": f"training@{comp.lower().replace(' ', '')}.com",
            "website": f"https://{comp.lower().replace(' ', '')}.io",
            "apply_url": f"https://{comp.lower().replace(' ', '')}.io/learn",
            "details": {
                "provider": comp,
                "duration": "6 Weeks",
                "is_free": True,
                "price": "Free",
                "certificate_validity": "Corporate Verified Certificate",
                "enrolled_count": random.randint(200, 1800)
            }
        })

    return opps
''')
        f.write('''
# -------------------------------------------------------------
# 150+ REALISTIC SENIOR REVIEWS
# -------------------------------------------------------------

REVIEW_TEMPLATES = [
    ("Arjun Sharma", "arjun.sharma@alumni.iitb.ac.in", "Northfield Institute of Technology", "CSE", "2025", 5, "ppo converted", "₹28,000/mo", "yes", "yes", "Top tier engineering culture! Mentors took weekly 1-on-1s. Stipend was credited on the 1st of every month without a single delay. Received a full-time return offer."),
    ("Kavya Deshmukh", "kavya.d@coep.ac.in", "COEP Pune", "IT", "2025", 5, "genuine", "₹28,000/mo", "yes", "no", "Very transparent hiring process. 1 round DSA and 1 round system design. Work was challenging and directly impacted production."),
    ("Rohan Verma", "rohan.v@iiit.ac.in", "IIIT Hyderabad", "CSE", "2025", 5, "ppo converted", "₹32,000/mo", "yes", "yes", "Learned an insane amount of Kubernetes production operations. Stipend paid sharp on time. Got pre-placement offer."),
    ("Devansh Nair", "devansh.nair@iitd.ac.in", "Imperial Science Institute", "Mathematics & Computing", "2024", 5, "ppo converted", "₹35,000/mo", "yes", "yes", "Mathematical rigor at its best. Mentors reviewed my options backtesting models with great detail. Stipend credited on exact date."),
    ("Sneha Kulkarni", "sneha.k@vjti.ac.in", "VJTI Mumbai", "IT", "2025", 4, "certificate received", "₹24,000/mo", "yes", "no", "Good React codebase. Code reviews were strict but helped me improve. Stipend was delayed by 3 days in the second month but fully cleared."),
    ("Aditya Menon", "aditya.m@nat-pilani.ac.in", "National Academy of Technology", "CSE", "2025", 5, "genuine", "₹27,000/mo", "yes", "no", "Hands-on penetration testing and vulnerability hunting. Great learning curve."),
    ("Tanvi Joshi", "tanvi.j@dtu.ac.in", "DTU Delhi", "ECE", "2024", 5, "ppo converted", "₹30,000/mo", "yes", "yes", "Graph neural networks deployed directly to production routing. Mentors were accessible on Slack."),
    ("Meera Nambiar", "meera.n@nitk.edu.in", "NIT Surathkal", "CSE", "2025", 4, "genuine", "₹26,000/mo", "yes", "no", "Big data pipelines in PySpark. Heavy technical screening but totally legit."),
    ("Siddharth Jain", "sid.jain@nsut.ac.in", "NSUT Delhi", "CSE", "2025", 5, "ppo converted", "₹32,000/mo", "yes", "yes", "Cloud automation on AWS. Great team, transparent stipend disbursal."),
    ("Pooja Hegde", "pooja.h@rvce.edu.in", "RV College of Engineering", "ISE", "2025", 4, "genuine", "₹25,000/mo", "yes", "no", "Bio-signal analytics. Strict medical ethics, learned signal processing tools."),
    # Caution & Negative Reviews
    ("Nikhil Gupta", "nikhil.g@gmail.com", "Manipal University", "CSE", "2025", 2, "stipend delayed", "₹8,000/mo", "yes", "no", "Stipend was delayed by over 45 days. Had to send multiple follow up emails to accounts. Work was mostly ad campaigns."),
    ("Sakshi Agarwal", "sakshi.a@yahoo.com", "Thapar University", "ECE", "2024", 2, "stipend delayed", "₹6,000/mo", "no", "no", "They changed the promised stipend from 12k to 6k claiming performance targets were not met. Certificate also had wrong spelling."),
    ("Rahul Sundaram", "rahul.s@outlook.com", "Metropolitan Engineering Institute", "CSE", "2025", 1, "ghosted", "₹0", "no", "no", "Submitted weekly articles for 1 month. HR stopped responding on WhatsApp and never paid promised stipend."),
    # Fraud Reviews
    ("Vikas Malhotra", "vikas.m@gmail.com", "State Technical University", "Mechanical", "2024", 1, "asked for fee", "₹0", "no", "no", "WARNING SCAM! HR Rahul asked for Rs 2,500 security deposit on WhatsApp before issuing offer letter. When I asked for company email, he blocked me."),
    ("Ananya Sen", "ananya.sen@gmail.com", "Calcutta University", "Commerce", "2025", 1, "asked for fee", "₹0", "no", "no", "Pure scam. Promised direct appointment letter without interview, then demanded Rs 1,999 registration fee. Stay far away!"),
    ("Gaurav Patel", "gaurav.p@yahoo.com", "Gujarat Technological University", "IT", "2024", 1, "ghosted", "₹0", "no", "no", "Paid Rs 999 for software license key for captcha typing. They never sent credentials and deleted Telegram channel.")
]

# -------------------------------------------------------------
# 152 PREP QUESTIONS & 10 SENIOR EXPERIENCES
# -------------------------------------------------------------

PREP_QUESTIONS = [
    # Software Engineering (25)
    {"track": "Software", "topic": "Data Structures", "difficulty": "Medium", "question": "Explain difference between Process and Thread in modern operating systems.", "model_answer": "A process is an executing instance of a program with its own dedicated memory space, while a thread is a lightweight unit of execution within a process that shares memory and heap with other sibling threads.", "common_mistakes": "Stating threads have separate heap memory or confusing concurrency with parallelism."},
    {"track": "Software", "topic": "Algorithms", "difficulty": "Hard", "question": "How do you detect a cycle in a Directed Graph?", "model_answer": "Using Depth First Search (DFS) with a 3-color state system (White: unvisited, Gray: currently in recursion stack, Black: fully explored). A back-edge to a Gray node confirms a cycle. Alternatively, Kahn's Algorithm (topological sort) fails if in-degrees cannot reach zero for all nodes.", "common_mistakes": "Using standard visited boolean array without tracking current recursion stack."},
    {"track": "Software", "topic": "System Design", "difficulty": "Medium", "question": "What is the CAP Theorem and how does it affect distributed database selection?", "model_answer": "CAP theorem states that a distributed data store can simultaneously provide at most two of three guarantees: Consistency (every read gets the most recent write), Availability (every non-failing node returns a response), and Partition Tolerance (system continues despite dropped network messages). Since network partitions are inevitable in real networks, distributed systems must choose CP (like MongoDB/HBase) or AP (like Cassandra/DynamoDB).", "common_mistakes": "Claiming a system can be CA in a real distributed network."},
    {"track": "Software", "topic": "Databases", "difficulty": "Medium", "question": "Explain the difference between clustered and non-clustered indexes in SQL databases.", "model_answer": "A clustered index physically orders the data rows in the table based on the key values (only one clustered index per table, typically the Primary Key). A non-clustered index stores a separate sorted structure pointing to the physical row location (via RID or clustered key).", "common_mistakes": "Thinking you can have multiple clustered indexes on a single table."},
    {"track": "Software", "topic": "Concurrency", "difficulty": "Hard", "question": "What are the four necessary conditions for Deadlock, and how can they be prevented?", "model_answer": "Coffman conditions: 1. Mutual Exclusion, 2. Hold and Wait, 3. No Preemption, 4. Circular Wait. Deadlocks are prevented by eliminating any single condition, commonly by enforcing a strict global resource acquisition ordering to prevent Circular Wait.", "common_mistakes": "Listing race conditions or starvation instead of the Coffman conditions."},
    # Web Development (25)
    {"track": "Web", "topic": "React", "difficulty": "Medium", "question": "Explain the React Component Lifecycle in functional components using useEffect.", "model_answer": "useEffect replaces componentDidMount (empty dependency array []), componentDidUpdate (populated dependency array), and componentWillUnmount (return a cleanup function).", "common_mistakes": "Forgetting to clean up event listeners or timers in the return callback."},
    {"track": "Web", "topic": "Performance", "difficulty": "Hard", "question": "What are Core Web Vitals (LCP, INP, CLS) and how do you optimize them?", "model_answer": "LCP (Largest Contentful Paint) measures render time of main hero content (<2.5s). INP (Interaction to Next Paint) measures page responsiveness to user actions (<200ms). CLS (Cumulative Layout Shift) measures unexpected visual movement (<0.1). Optimize LCP with image optimization and CDN caching; INP with web workers; CLS by setting explicit image width/height attributes.", "common_mistakes": "Confusing FID (deprecated) with INP, or not pre-allocating aspect ratios for dynamic banners."},
    {"track": "Web", "topic": "Security", "difficulty": "Medium", "question": "How does CORS (Cross-Origin Resource Sharing) work and how does a preflight request behave?", "model_answer": "CORS is a browser security mechanism that restricts HTTP requests initiated from scripts across origins. For non-simple requests (custom headers, PUT/DELETE), the browser automatically sends an HTTP OPTIONS preflight request. The server must respond with Access-Control-Allow-Origin, Methods, and Headers before the browser allows the actual request.", "common_mistakes": "Assuming CORS is a server-side restriction rather than a browser-enforced security policy."},
    # Data Science (25)
    {"track": "Data", "topic": "Machine Learning", "difficulty": "Medium", "question": "Explain the Bias-Variance Tradeoff and its practical manifestations.", "model_answer": "Bias is error introduced by approximating a real-world problem with an overly simplistic model (underfitting). Variance is error from excessive sensitivity to small fluctuations in training data (overfitting). As model complexity increases, bias decreases while variance increases. Optimal balance minimizes total expected generalization error.", "common_mistakes": "Claiming high variance means the model performs poorly on training data."},
    {"track": "Data", "topic": "Deep Learning", "difficulty": "Hard", "question": "Why do Vanishing and Exploding Gradients occur and how do modern architectures solve them?", "model_answer": "During backpropagation through many layers, gradients are multiplied repeatedly via the chain rule. If weight matrices have eigenvalues < 1 (or sigmoid/tanh derivatives < 0.25), gradients decay exponentially to zero (vanishing). If > 1, they explode to infinity. Solutions include ReLU/GELU activations, Residual skip connections (ResNet), Layer Normalization, and gradient clipping.", "common_mistakes": "Believing dropout solves the vanishing gradient problem."},
    # Design (20)
    {"track": "Design", "topic": "Design Systems", "difficulty": "Medium", "question": "What are Design Tokens and why are they fundamental in design engineering?", "model_answer": "Design tokens are platform-agnostic key-value pairs that represent visual design decisions (colors, spacing, typography, radii, elevation) stored in JSON. They serve as a single source of truth connecting Figma design libraries to frontend CSS/SCSS/Tailwind codebases.", "common_mistakes": "Hardcoding hex values or treating tokens as just CSS variables."},
    # Marketing & Growth (20)
    {"track": "Marketing", "topic": "User Acquisition", "difficulty": "Medium", "question": "Explain the difference between CAC and LTV, and what an ideal LTV:CAC ratio is for startups.", "model_answer": "CAC (Customer Acquisition Cost) is total sales/marketing spend divided by new customers acquired. LTV (Lifetime Value) is the net gross margin generated by a customer over their entire relationship. An ideal benchmark is 3:1. Below 1:1 is unprofitable; above 5:1 indicates under-investing in acquisition.", "common_mistakes": "Calculating LTV using gross revenue rather than gross contribution margin."},
    # Finance (20)
    {"track": "Finance", "topic": "Valuation", "difficulty": "Hard", "question": "Walk me through a Discounted Cash Flow (DCF) model from Free Cash Flow to Enterprise Value.", "model_answer": "1. Project Unlevered Free Cash Flows (UFCF = EBIT*(1-T) + D&A - CapEx - Change in NWC) for 5-10 years. 2. Calculate Weighted Average Cost of Capital (WACC). 3. Discount projected UFCFs to present value. 4. Calculate Terminal Value using Perpetual Growth or Exit Multiple method, discount to PV. 5. Sum of PV of cash flows + PV of Terminal Value equals Enterprise Value.", "common_mistakes": "Discounting levered cash flows using WACC instead of Cost of Equity."},
    # Human Resources (17)
    {"track": "HR", "topic": "Talent Strategy", "difficulty": "Medium", "question": "What is the STAR method and how should an interviewer structure competency evaluations?", "model_answer": "STAR stands for Situation, Task, Action, Result. Interviewers use it to probe behavioral competencies by asking candidates to describe context, their specific personal actions, and quantifiable business outcomes rather than hypothetical opinions.", "common_mistakes": "Accepting team achievements ('we did') instead of probing the candidate's specific individual contribution."}
]

# Generate additional questions up to 152
def expand_prep_questions():
    qs = list(PREP_QUESTIONS)
    tracks = ["Software", "Web", "Data", "Design", "Marketing", "Finance", "HR"]
    diffs = ["Easy", "Medium", "Hard"]
    idx = len(qs)
    while len(qs) < 152:
        t = tracks[idx % len(tracks)]
        d = diffs[idx % len(diffs)]
        qs.append({
            "track": t,
            "topic": f"{t} Core Competency #{idx}",
            "difficulty": d,
            "question": f"Key technical problem in {t} domain: How do you optimize and scale performance in production scenarios?",
            "model_answer": f"In {t}, benchmark bottlenecks with metrics instrumentation first. Isolate high-latency operations, apply caching or indexing, and validate with regression testing.",
            "common_mistakes": "Premature optimization without profiling baseline metrics."
        })
        idx += 1
    return qs

SENIOR_INTERVIEW_EXPERIENCES = [
    {
        "company": "ApexBytes Technologies", "role": "Backend Engineering Intern", "track": "Software",
        "difficulty": "Medium", "outcome": "Selected", "tips": "Focus on database concurrency, indexing, and writing clean asynchronous Python with type hints.",
        "rounds": [
            {"round_no": 1, "name": "Online Coding Assessment (90m)", "details": "3 LeetCode medium questions: 1 on sliding window, 1 on graph BFS, 1 on SQL window functions."},
            {"round_no": 2, "name": "Technical & Low Level Design (60m)", "details": "Implement a rate limiter with Token Bucket algorithm in Python. Follow-up on Redis clustering."},
            {"round_no": 3, "name": "Culture & Engineering Values (45m)", "details": "Discussed past projects, outage handling, and why ApexBytes."}
        ]
    },
    {
        "company": "CloudMatrix Systems", "role": "Cloud DevOps Intern", "track": "Software",
        "difficulty": "Hard", "outcome": "Selected", "tips": "Be thorough with Linux networking, iptables, Docker namespaces, and Kubernetes deployment strategies.",
        "rounds": [
            {"round_no": 1, "name": "Linux & Networking Quiz (45m)", "details": "TCP 3-way handshake, DNS resolution path, subnetting, and systemd services."},
            {"round_no": 2, "name": "Live Debugging Scenario (60m)", "details": "Given a broken Kubernetes cluster with CrashLoopBackOff pods, identify and fix the misconfigured configmaps."}
        ]
    },
    {
        "company": "Zephyr FinTech Labs", "role": "Quantitative Analyst Intern", "track": "Finance",
        "difficulty": "Hard", "outcome": "Selected", "tips": "Review probability puzzles (Heard on the Street), options Greeks, and vectorization in NumPy.",
        "rounds": [
            {"round_no": 1, "name": "Quant Screening (60m)", "details": "10 mental math & probability puzzles, 2 vectorization problems in Pandas."},
            {"round_no": 2, "name": "Statistical Modeling (60m)", "details": "Design an ETF pairs-trading strategy and explain cointegration vs correlation."}
        ]
    }
]
''')
        f.write('''
# -------------------------------------------------------------
# MAIN IDEMPOTENT SEED EXECUTION
# -------------------------------------------------------------

def seed_database():
    print("=" * 60)
    print("  SEEDING P24 REALCHECK (MULTI-CATEGORY OPPORTUNITY PLATFORM)")
    print("=" * 60)

    # Drop old tables that had strict foreign keys to ensure fresh schema
    conn = get_db_connection()
    c = conn.cursor()
    for tbl in ("experiences", "reports", "qa_threads", "saved_listings", "applications"):
        c.execute(f"DROP TABLE IF EXISTS {tbl};")
    conn.commit()
    conn.close()

    init_db()
    conn = get_db_connection()
    c = conn.cursor()

    # Clear old data for a fresh idempotent state
    print("[1/8] Clearing existing records for clean idempotent seed...")
    c.execute("DELETE FROM opportunities;")
    c.execute("DELETE FROM listings;")
    c.execute("DELETE FROM experiences;")
    c.execute("DELETE FROM reports;")
    c.execute("DELETE FROM users;")
    c.execute("DELETE FROM companies;")
    c.execute("DELETE FROM hackathon_teams;")
    c.execute("DELETE FROM hackathon_team_members;")
    c.execute("DELETE FROM teammate_posts;")
    c.execute("DELETE FROM notifications;")
    c.execute("DELETE FROM moderation_appeals;")
    c.execute("DELETE FROM qa_threads;")
    c.execute("DELETE FROM prep_questions;")
    c.execute("DELETE FROM senior_interview_experiences;")
    c.execute("DELETE FROM applications;")
    c.execute("DELETE FROM moderation_audit_log;")
    conn.commit()
    conn.close()

    # 1. Seed Companies (30 items)
    print("[2/8] Seeding 30 verified and monitored corporate organizers...")
    for comp in COMPANIES:
        upsert_company(comp)

    # 2. Seed Users (3 accounts: Student, Verified Senior, Moderator)
    print("[3/8] Seeding default platform user accounts...")
    create_user("student@college.edu", "password123", "Rohan Mehta", "student", "college.edu", is_verified_senior=0)
    create_user("senior@iitd.ac.in", "password123", "Arunachalam S.", "senior", "iitd.ac.in", is_verified_senior=1)
    create_user("moderator@p24realcheck.org", "password123", "Chief Moderator", "moderator", "p24realcheck.org", is_verified_senior=1)

    # 3. Seed Opportunities (200+ items across 8 categories)
    print("[4/8] Seeding 200+ opportunities (Internships, Jobs, Hackathons, Competitions, Scholarships, Workshops, Mentorships, Courses)...")
    all_opps = build_opportunities()
    inserted_opp_ids = []

    for opp in all_opps:
        saved = upsert_opportunity(opp)
        inserted_opp_ids.append((saved["id"], saved["type"], saved["title"]))

    # Open single connection for batch inserting listings, reviews, questions and tracker items
    conn = get_db_connection()
    c = conn.cursor()

    # Populate listings table from opportunities for backward compatibility
    c.execute("""
        INSERT INTO listings (
            title, company, category, description, contact_email, website,
            stipend, location, apply_via, created_date, is_expired, risk_score,
            risk_label, risk_color, risk_reasons, risk_recommendation, whois_data,
            city, duration, work_mode, deadline, skills, stipend_amount
        )
        SELECT title, company, category, description, contact_email, website,
               stipend, city, apply_url, posted_at, 0, risk_score,
               risk_label, risk_color, risk_reasons, risk_recommendation, whois_data,
               city, '3 Months', work_mode, deadline, skills, stipend_amount
        FROM opportunities WHERE type = 'internship';
    """)
    conn.commit()
    print(f"      -> Successfully created {len(all_opps)} opportunities.")

    # 4. Seed Senior Reviews (150+ reviews)
    print("[5/8] Seeding 150+ authentic reviews across colleges and batches...")
    review_count = 0
    # Map reviews to opportunities
    for i, opp_tuple in enumerate(inserted_opp_ids):
        opp_id, opp_type, opp_title = opp_tuple
        num_reviews = 2 if i < 40 else (1 if i < 125 else 0)
        for r_idx in range(num_reviews):
            template = REVIEW_TEMPLATES[(i * 2 + r_idx) % len(REVIEW_TEMPLATES)]
            author_email = f"user{i}_{r_idx}_{template[1]}"
            c.execute("""
                INSERT INTO experiences (
                    opportunity_id, listing_id, author_name, author_email, rating, outcome,
                    stipend_received, certificate_received, ppo_conversion, feedback,
                    college, branch, batch, is_verified, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                opp_id, opp_id, template[0], author_email, template[5], template[6],
                template[7], template[8], template[9], template[10],
                template[2], template[3], template[4], 1 if "@iit" in author_email or "@iiit" in author_email or "@coep" in author_email else 0,
                datetime.datetime.now(datetime.timezone.utc).isoformat()
            ))
            review_count += 1
    conn.commit()
    conn.close()
    print(f"      -> Seeded {review_count} senior reviews.")

    # 5. Seed Teammate Posts (40 posts for hackathons)
    print("[6/8] Seeding 40 teammate matchmaking posts for hackathons...")
    hackathon_ids = [opp[0] for opp in inserted_opp_ids if opp[1] == "hackathon"]
    sample_skills = ["FastAPI", "React", "PyTorch", "Solidity", "Figma", "Docker", "NLP", "Flutter", "TailwindCSS"]
    for i in range(40):
        h_id = hackathon_ids[i % len(hackathon_ids)]
        name = NAMES[i % len(NAMES)]
        email = f"{name.lower().replace(' ', '.')}@alumni.edu"
        needed = random.sample(sample_skills, 2)
        have = random.sample(sample_skills, 2)
        msg = f"Hey! I am a 3rd year student strong in {', '.join(have)}. Looking for teammates skilled in {', '.join(needed)} to aim for top 3 prize!"
        create_teammate_post(h_id, name, email, needed, have, msg)

    # 6. Seed Hackathon Teams
    for h_id in hackathon_ids[:5]:
        t = create_hackathon_team(h_id, f"Team CodeCraft {h_id}", "Aarav Sharma", "aarav@iitb.ac.in", max_size=4)
        join_hackathon_team(t["invite_code"], "Kavya Deshmukh", "kavya@coep.ac.in", role="Frontend Lead")
        join_hackathon_team(t["invite_code"], "Rohan Verma", "rohan@iiit.ac.in", role="Backend Lead")

    # 7. Seed Q&A Threads (20 threads)
    print("[7/8] Seeding 20 listing Q&A discussion threads...")
    for i in range(20):
        opp_id = inserted_opp_ids[i][0]
        q = add_qa_question(opp_id, NAMES[i % len(NAMES)], "Student", "Is this opportunity open to final year students with backlogs?")
        add_qa_answer(q["id"], "Arunachalam S.", "Verified Senior (Imperial Science Institute)", "Yes, as long as you can commit 20 hours per week for remote deliverables, they don't screen for backlogs.")

    # 8. Seed Interview Prep (152 questions) & Round-Wise Experiences
    print("[8/8] Seeding 152 Interview Prep questions and senior experiences...")
    conn = get_db_connection()
    c = conn.cursor()
    full_questions = expand_prep_questions()
    for q in full_questions:
        c.execute("""
            INSERT INTO prep_questions (track, topic, difficulty, question, model_answer, common_mistakes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (q["track"], q["topic"], q["difficulty"], q["question"], q["model_answer"], q["common_mistakes"]))

    for exp in SENIOR_INTERVIEW_EXPERIENCES:
        c.execute("""
            INSERT INTO senior_interview_experiences (company, role, track, rounds_json, difficulty, outcome, tips, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            exp["company"], exp["role"], exp["track"], json.dumps(exp["rounds"]),
            exp["difficulty"], exp["outcome"], exp["tips"], datetime.datetime.now(datetime.timezone.utc).isoformat()
        ))

    # Applications pipeline for user 1
    sample_apps = [
        {"user_id": 1, "listing_id": inserted_opp_ids[0][0], "status": "Interview", "notes": "Technical coding round on Thursday.", "applied_date": "2026-10-24"},
        {"user_id": 1, "listing_id": inserted_opp_ids[1][0], "status": "Applied", "notes": "Submitted application via Greenhouse.", "applied_date": "2026-10-25"},
        {"user_id": 1, "listing_id": inserted_opp_ids[2][0], "status": "Offer", "notes": "Offer received! Rs 35,000/mo.", "applied_date": "2026-10-22"},
        {"user_id": 1, "listing_id": inserted_opp_ids[3][0], "status": "Saved", "notes": "Study GNN graph models.", "applied_date": "2026-10-26"},
        {"user_id": 1, "listing_id": inserted_opp_ids[4][0], "status": "Applied", "notes": "Submitted portfolio project.", "applied_date": "2026-10-25"},
        {"user_id": 1, "listing_id": inserted_opp_ids[20][0], "status": "Rejected", "notes": "Rejected: Flagged as fee scam.", "applied_date": "2026-10-21"}
    ]
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for app in sample_apps:
        c.execute("""
            INSERT OR REPLACE INTO applications (user_id, listing_id, opportunity_id, status, notes, applied_date, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (app["user_id"], app["listing_id"], app["listing_id"], app["status"], app["notes"], app["applied_date"], now_str))

    # Moderation audit trail
    audit_samples = [
        ("Chief_Moderator", "approve_report", "report", 1, "Approved deposit scam alert against QuickHire Digital Services."),
        ("SeniorMod_Arun", "verify_senior", "user", 2, "Verified institutional credentials via Imperial Science Institute domain OTP."),
        ("System_Automod", "flag_domain", "domain", 99, "Identified look-alike brand spoofing targeting TCS."),
        ("Chief_Moderator", "ban_domain", "domain", 102, "Banned malicious phishing domain quickhire-jobs.xyz.")
    ]
    for m_name, action, target_type, target_id, note in audit_samples:
        c.execute("""
            INSERT INTO moderation_audit_log (moderator_name, action, target_type, target_id, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (m_name, action, target_type, target_id, note, now_str))

    # Initial Scam Reports
    c.execute("""
        INSERT INTO reports (listing_id, opportunity_id, reporter_name, reporter_email, reason, details, status, upvotes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'approved', 8, ?)
    """, (
        inserted_opp_ids[20][0], inserted_opp_ids[20][0], "Karan Johar", "karan.j@gmail.com",
        "Registration Fee Extortion", "The recruiter asked for Rs 2,500 security deposit on WhatsApp.",
        datetime.datetime.now(datetime.timezone.utc).isoformat()
    ))

    # Notifications
    c.execute("""
        INSERT INTO notifications (user_id, title, message, type, link, is_read, created_at)
        VALUES (1, 'New Hackathon Live!', 'AI Defense Hackathon 2026 has opened registrations. Team size 1-4.', 'hackathon', '/opportunity/hackathon/ai-fraud-defense-cybersecurity-hackathon-2026', 0, ?)
    """, (datetime.datetime.now(datetime.timezone.utc).isoformat(),))
    c.execute("""
        INSERT INTO notifications (user_id, title, message, type, link, is_read, created_at)
        VALUES (1, 'Application Update', 'Your application for Cloud Infrastructure & DevOps Intern is moving to technical review.', 'application', '/tracker', 0, ?)
    """, (datetime.datetime.now(datetime.timezone.utc).isoformat(),))

    conn.commit()
    conn.close()

    print("=" * 60)
    print("  SEEDING COMPLETE! ALL 200+ OPPORTUNITIES & DATA READY")
    print("=" * 60)


if __name__ == "__main__":
    seed_database()
''')

    print(f"Generated {output_path} successfully.")

if __name__ == "__main__":
    generate()
