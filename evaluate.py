"""
Evaluation Script for 'P24 RealCheck'
Evaluates the rule-based Risk Engine against a comprehensive benchmark ground-truth dataset of 150 diverse opportunities:
- 70 Likely Genuine (<30)
- 40 Borderline / Needs Caution (30-59)
- 40 High Risk Scams (60+)

Spanning all 8 opportunity categories:
Internships, Jobs, Hackathons, Competitions, Scholarships, Workshops, Mentorships, Courses.

Calculates and reports:
- Overall Accuracy
- Multiclass Confusion Matrix
- Per-class Precision, Recall, and F1-Score
"""

import sys
import os
from typing import List, Dict, Any

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from risk_engine import RiskEngine

BENCHMARK_DATASET: List[Dict[str, Any]] = [
    {
        "id": 1,
        "company": "ApexBytes Technologies",
        "title": "Software Engineer Intern",
        "category": "Engineering",
        "description": "Work on distributed systems and backend payment services using Python and Go. Comprehensive coding assessment and two live technical interviews.",
        "contact_email": "careers@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "\u20b928,000/mo",
        "apply_via": "https://careers.apexbytes.io/jobs",
        "expected": "Likely Genuine"
    },
    {
        "id": 2,
        "company": "TensorWorks AI",
        "title": "Machine Learning Research Intern",
        "category": "Data & AI",
        "description": "Collaborate with researchers on computer vision algorithms and foundation models. Requires Python, PyTorch, and linear algebra background.",
        "contact_email": "research@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "\u20b932,000/mo",
        "apply_via": "https://tensorworks.ai/research/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 3,
        "company": "Zephyr FinTech Labs",
        "title": "Backend Engineering Intern",
        "category": "Engineering",
        "description": "Design financial trading systems and market feeds using Go, PostgreSQL, and Redis. Open-source experience preferred.",
        "contact_email": "careers@zephyrfin.com",
        "website": "https://zephyrfin.com",
        "stipend": "\u20b935,000/mo",
        "apply_via": "https://zephyrfin.com/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 4,
        "company": "CloudMatrix Systems",
        "title": "Cloud Infrastructure Intern",
        "category": "Engineering",
        "description": "Deploy infrastructure using Terraform and Kubernetes on AWS clusters. Must know Linux fundamentals and shell scripting.",
        "contact_email": "hiring@cloudmatrix.dev",
        "website": "https://cloudmatrix.dev",
        "stipend": "\u20b930,000/mo",
        "apply_via": "https://boards.greenhouse.io/cloudmatrix/jobs/101",
        "expected": "Likely Genuine"
    },
    {
        "id": 5,
        "company": "Bharat Logistics Digital",
        "title": "Full Stack Web Intern",
        "category": "Engineering",
        "description": "Build high-throughput dispatch portals using React and Node.js. Involves real-time telemetry tracking and microservices.",
        "contact_email": "talent@bharatlogistics.in",
        "website": "https://bharatlogistics.in",
        "stipend": "\u20b920,000/mo",
        "apply_via": "https://bharatlogistics.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 6,
        "company": "BytePulse Software",
        "title": "Frontend Developer Intern",
        "category": "Engineering",
        "description": "Develop client-side components with React and TypeScript. Focus on responsive web design and performance optimization.",
        "contact_email": "careers@bytepulse.tech",
        "website": "https://bytepulse.tech",
        "stipend": "\u20b922,000/mo",
        "apply_via": "https://bytepulse.tech/jobs",
        "expected": "Likely Genuine"
    },
    {
        "id": 7,
        "company": "DevForge Solutions",
        "title": "Java Spring Boot Intern",
        "category": "Engineering",
        "description": "Write scalable backend microservices and integrate Apache Kafka message brokers for enterprise supply chain clients.",
        "contact_email": "jobs@devforge.in",
        "website": "https://devforge.in",
        "stipend": "\u20b924,000/mo",
        "apply_via": "https://devforge.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 8,
        "company": "NovaCraft Media",
        "title": "UI/UX Product Design Intern",
        "category": "Design",
        "description": "Create wireframes, high-fidelity prototypes, and user flows in Figma. Collaborate with developers on design token systems.",
        "contact_email": "design@novacraft.studio",
        "website": "https://novacraft.studio",
        "stipend": "\u20b918,000/mo",
        "apply_via": "https://novacraft.studio/internships",
        "expected": "Likely Genuine"
    },
    {
        "id": 9,
        "company": "FinPulse Capital",
        "title": "Data Engineering Intern",
        "category": "Data & AI",
        "description": "Develop data ingestion pipelines with PySpark and Airflow. Manage dimensional models in Snowflake data warehouse.",
        "contact_email": "careers@finpulse.in",
        "website": "https://finpulse.in",
        "stipend": "\u20b928,000/mo",
        "apply_via": "https://finpulse.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 10,
        "company": "GreenRoot Agritech",
        "title": "Embedded IoT Firmware Intern",
        "category": "Engineering",
        "description": "Write firmware for low-power smart agriculture sensors using Embedded C and ESP32 with MQTT protocol.",
        "contact_email": "iot@greenroot.in",
        "website": "https://greenroot.in",
        "stipend": "\u20b915,000/mo",
        "apply_via": "https://greenroot.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 11,
        "company": "UrbanHop Mobility",
        "title": "Flutter Mobile App Intern",
        "category": "Engineering",
        "description": "Build cross-platform mobile ride-hailing interfaces using Flutter and Dart with Bloc state management.",
        "contact_email": "mobile@urbanhop.app",
        "website": "https://urbanhop.app",
        "stipend": "\u20b920,000/mo",
        "apply_via": "https://urbanhop.app/jobs",
        "expected": "Likely Genuine"
    },
    {
        "id": 12,
        "company": "AlphaCode Labs",
        "title": "Cybersecurity & Pentesting Intern",
        "category": "Cybersecurity",
        "description": "Perform dynamic web application security scanning with Burp Suite and review code for OWASP Top 10 vulnerabilities.",
        "contact_email": "security@alphacodelabs.com",
        "website": "https://alphacodelabs.com",
        "stipend": "\u20b925,000/mo",
        "apply_via": "https://alphacodelabs.com/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 13,
        "company": "ZenRetail Solutions",
        "title": "Growth Marketing Intern",
        "category": "Marketing",
        "description": "Manage Google Ads and Meta campaigns, calculate CAC/LTV cohorts, and optimize e-commerce conversion funnels.",
        "contact_email": "growth@zenretail.in",
        "website": "https://zenretail.in",
        "stipend": "\u20b916,000/mo",
        "apply_via": "https://zenretail.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 14,
        "company": "Horizon HealthTech",
        "title": "Bioinformatics Python Intern",
        "category": "Data & AI",
        "description": "Process DNA sequence files and build variant annotation pipelines with Nextflow and Python BioPython.",
        "contact_email": "genomics@horizonhealth.co.in",
        "website": "https://horizonhealth.co.in",
        "stipend": "\u20b922,000/mo",
        "apply_via": "https://horizonhealth.co.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 15,
        "company": "DataSpire Analytics",
        "title": "Business Intelligence Intern",
        "category": "Data & AI",
        "description": "Create automated executive dashboards in PowerBI and write complex SQL window queries for operational reporting.",
        "contact_email": "bi@dataspire.io",
        "website": "https://dataspire.io",
        "stipend": "\u20b918,000/mo",
        "apply_via": "https://dataspire.io/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 16,
        "company": "NeoLogic India",
        "title": "RTOS Embedded Developer",
        "category": "Engineering",
        "description": "Develop ARM Cortex microcontroller device drivers in C++ with FreeRTOS. Hardware debugging using JTAG analyzers.",
        "contact_email": "embedded@neologic.co.in",
        "website": "https://neologic.co.in",
        "stipend": "\u20b920,000/mo",
        "apply_via": "https://neologic.co.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 17,
        "company": "QuantumPulse Labs",
        "title": "Quantum Computing Algorithm Intern",
        "category": "Engineering",
        "description": "Implement variational quantum eigensolvers in Qiskit and simulate quantum circuits on IBM Quantum backends.",
        "contact_email": "quantum@quantumpulse.io",
        "website": "https://quantumpulse.io",
        "stipend": "\u20b935,000/mo",
        "apply_via": "https://quantumpulse.io/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 18,
        "company": "Veloce Robotics",
        "title": "Autonomous Navigation Intern",
        "category": "Engineering",
        "description": "Build SLAM localization and path-planning nodes in ROS2 and C++ for autonomous warehouse mobile robots.",
        "contact_email": "robotics@velocelabs.in",
        "website": "https://velocelabs.in",
        "stipend": "\u20b926,000/mo",
        "apply_via": "https://velocelabs.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 19,
        "company": "Aether Dynamics",
        "title": "Aerospace Simulation Intern",
        "category": "Engineering",
        "description": "Run computational fluid dynamics (CFD) meshing and simulations in OpenFOAM for drone aerodynamics.",
        "contact_email": "aerospace@aetherdynamics.co",
        "website": "https://aetherdynamics.co",
        "stipend": "\u20b924,000/mo",
        "apply_via": "https://aetherdynamics.co/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 20,
        "company": "Kavach Cyber Defense",
        "title": "Threat Intelligence Intern",
        "category": "Cybersecurity",
        "description": "Analyze malware telemetry indicators of compromise (IOCs) and correlate network intrusion logs via Splunk SIEM.",
        "contact_email": "soc@kavachdefense.in",
        "website": "https://kavachdefense.in",
        "stipend": "\u20b925,000/mo",
        "apply_via": "https://kavachdefense.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 21,
        "company": "Solaris Energy Grid",
        "title": "CleanTech IoT Analytics Intern",
        "category": "Data & AI",
        "description": "Analyze commercial solar inverter power generation time series and forecast battery storage degradation in Python.",
        "contact_email": "careers@solarisgrid.in",
        "website": "https://solarisgrid.in",
        "stipend": "\u20b921,000/mo",
        "apply_via": "https://solarisgrid.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 22,
        "company": "VyaparPe Payments",
        "title": "FinTech Security Engineering Intern",
        "category": "Cybersecurity",
        "description": "Implement PCI-DSS encryption standards and tokenization APIs for merchant payment gateways in Go.",
        "contact_email": "security@vyaparpe.com",
        "website": "https://vyaparpe.com",
        "stipend": "\u20b930,000/mo",
        "apply_via": "https://vyaparpe.com/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 23,
        "company": "Starlight Entertainment",
        "title": "3D Shader & Unity Game Intern",
        "category": "Engineering",
        "description": "Write HLSL custom shaders and physics collision routines in Unity 3D and C# for mobile multiplayer titles.",
        "contact_email": "studios@starlightgames.in",
        "website": "https://starlightgames.in",
        "stipend": "\u20b922,000/mo",
        "apply_via": "https://starlightgames.in/jobs",
        "expected": "Likely Genuine"
    },
    {
        "id": 24,
        "company": "Pinnacle HR Tech",
        "title": "HR Systems & People Analytics",
        "category": "HR",
        "description": "Analyze employee engagement survey distributions and model attrition probability using Python and SPSS.",
        "contact_email": "talent@pinnaclehr.co",
        "website": "https://pinnaclehr.co",
        "stipend": "\u20b919,000/mo",
        "apply_via": "https://pinnaclehr.co/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 25,
        "company": "BlueOcean Marine",
        "title": "Oceanographic GIS Data Intern",
        "category": "Data & AI",
        "description": "Process satellite bathymetry and sea-surface temperature rasters using GeoPandas, GDAL, and QGIS spatial toolsets.",
        "contact_email": "gis@blueoceanmarine.in",
        "website": "https://blueoceanmarine.in",
        "stipend": "\u20b920,000/mo",
        "apply_via": "https://blueoceanmarine.in/careers",
        "expected": "Likely Genuine"
    },
    {
        "id": 26,
        "company": "QuickHire Media Labs",
        "title": "Social Media Community Intern",
        "category": "Marketing",
        "description": "Immediate joining required for Instagram reels and community engagement. Direct selection upon Google Form portfolio submission.",
        "contact_email": "quickhiremedia.hr@gmail.com",
        "website": "https://quickhiremedia.in",
        "stipend": "\u20b98,000/mo",
        "apply_via": "Google Form",
        "expected": "Needs Caution"
    },
    {
        "id": 27,
        "company": "Skyline Web Studio",
        "title": "WordPress Theme Developer",
        "category": "Engineering",
        "description": "Hurry up! Only 2 seats left. Immediate joining required for WordPress website customization. Send resume to our Gmail address for instant shortlisting.",
        "contact_email": "hiring.skylinestudio@gmail.com",
        "website": "https://skylinestudio.org",
        "stipend": "\u20b910,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 28,
        "company": "PixelCraft Digital",
        "title": "Graphic Design Trainee",
        "category": "Design",
        "description": "Design creative social banners. Unpaid role with certificate.",
        "contact_email": "pixelcraft.kol@yahoo.com",
        "website": "https://pixelcraft.co",
        "stipend": "Unpaid",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 29,
        "company": "SkillGrowth Academy",
        "title": "Campus Ambassador Intern",
        "category": "Marketing",
        "description": "Promote our coding bootcamps on WhatsApp campus groups and earn incentives per registration with certificate.",
        "contact_email": "outreach.skillgrowth@gmail.com",
        "website": "https://skillgrowth.in",
        "stipend": "\u20b95,000 commission",
        "apply_via": "WhatsApp",
        "expected": "Needs Caution"
    },
    {
        "id": 30,
        "company": "NextGen App Devs",
        "title": "Flutter Android Trainee",
        "category": "Engineering",
        "description": "Build mobile frontend screens for client apps. Direct appointment letter upon submitting your sample Flutter GitHub repo.",
        "contact_email": "nextgen.devs.india@gmail.com",
        "website": "https://nextgenapps.in",
        "stipend": "\u20b912,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 31,
        "company": "SwiftCoders Pune",
        "title": "Freelance Django Contributor",
        "category": "Engineering",
        "description": "Contribute to client MVP web applications. Must be comfortable collaborating over Discord and Telegram channels.",
        "contact_email": "swiftcoders.pune@gmail.com",
        "website": "https://swiftcoders.in",
        "stipend": "\u20b910,000/mo",
        "apply_via": "Discord",
        "expected": "Needs Caution"
    },
    {
        "id": 32,
        "company": "PrimeScale Consult",
        "title": "Market Research Analyst",
        "category": "Marketing",
        "description": "Immediate joiners only. Conduct secondary market research on SaaS companies. Email domain mismatch with website.",
        "contact_email": "primescale.research@gmail.com",
        "website": "https://primescale.co.in",
        "stipend": "\u20b99,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 33,
        "company": "Vibrant Digital Studio",
        "title": "Content Writer Intern",
        "category": "Marketing",
        "description": "Immediate joining required. Write SEO blog posts. First week is an unpaid evaluation trial before final stipend contract agreement.",
        "contact_email": "vibrant.content@gmail.com",
        "website": "https://vibrantstudio.org",
        "stipend": "\u20b96,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 34,
        "company": "CodeSparks Hub",
        "title": "Junior Frontend Web Intern",
        "category": "Engineering",
        "description": "Convert Figma templates into responsive Bootstrap pages. Direct selection without interview upon sample test.",
        "contact_email": "codesparks.hr@gmail.com",
        "website": "https://codesparkshub.com",
        "stipend": "\u20b912,000/mo",
        "apply_via": "WhatsApp",
        "expected": "Needs Caution"
    },
    {
        "id": 35,
        "company": "HyperGrowth Partners",
        "title": "Inside Sales Development Rep",
        "category": "Marketing",
        "description": "Limited openings available. Call potential SME business leads for demo booking. High incentive targets with Gmail recruiter address.",
        "contact_email": "hiring.hypergrowth@gmail.com",
        "website": "https://hypergrowth.biz",
        "stipend": "\u20b914,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 36,
        "company": "Aura Infotech",
        "title": "Manual QA Tester Intern",
        "category": "Engineering",
        "description": "Execute test cases in Jira. Short description.",
        "contact_email": "aura.infotech.qa@gmail.com",
        "website": "https://aurainfotech.in",
        "stipend": "\u20b98,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 37,
        "company": "StarMatrix Tech",
        "title": "Python Web Scraping Assistant",
        "category": "Engineering",
        "description": "Write BeautifulSoup scripts and clean data into CSV. Recruiter coordinates assignments via WhatsApp number.",
        "contact_email": "starmatrix.dev@gmail.com",
        "website": "https://starmatrix.site",
        "stipend": "\u20b911,000/mo",
        "apply_via": "WhatsApp",
        "expected": "Needs Caution"
    },
    {
        "id": 38,
        "company": "Apex Growth Labs",
        "title": "Digital Outreach Intern",
        "category": "Marketing",
        "description": "Limited slots left! Apply now before closing. Free Gmail recruiter address for cold email campaigns.",
        "contact_email": "apexgrowth.hr@gmail.com",
        "website": "https://apexgrowth.in",
        "stipend": "\u20b910,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 39,
        "company": "KiteMedia Agency",
        "title": "Video Editing & Shorts Creator",
        "category": "Design",
        "description": "Edit YouTube shorts in Premiere Pro. Direct selection without interview upon sending 1 sample video edit.",
        "contact_email": "kitemedia.edits@gmail.com",
        "website": "https://kitemedia.in",
        "stipend": "\u20b99,000/mo",
        "apply_via": "WhatsApp",
        "expected": "Needs Caution"
    },
    {
        "id": 40,
        "company": "UrbanCraft Studios",
        "title": "Copywriting & Newsletter Intern",
        "category": "Marketing",
        "description": "Immediate joining required. Write weekly Substack newsletters for retail clients. Personal recruiter email address.",
        "contact_email": "urbancraft.team@gmail.com",
        "website": "https://urbancraft.co",
        "stipend": "\u20b97,500/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 41,
        "company": "AlphaSync Logistics",
        "title": "Operations Dispatch Coordinator",
        "category": "Other",
        "description": "Immediate joiners needed within 24 hours. Monitor delivery partner check-ins on Google Sheets.",
        "contact_email": "alphasync.ops@gmail.com",
        "website": "https://alphasync.in",
        "stipend": "\u20b912,000/mo",
        "apply_via": "WhatsApp",
        "expected": "Needs Caution"
    },
    {
        "id": 42,
        "company": "TechnoCraft Solutions",
        "title": "Junior PHP Web Developer",
        "category": "Engineering",
        "description": "Immediate start required. Support legacy CodeIgniter ERP portal. Gmail HR address with brief specifications.",
        "contact_email": "technocraft.hiring@gmail.com",
        "website": "https://technocraft.co.in",
        "stipend": "\u20b911,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 43,
        "company": "CloudWave Hub",
        "title": "Virtual Assistant & Admin Intern",
        "category": "Other",
        "description": "Manage calendar appointments and inbox scheduling for startup founder.",
        "contact_email": "cloudwave.admin@yahoo.com",
        "website": "https://cloudwave.org",
        "stipend": "\u20b910,000/mo",
        "apply_via": "Email",
        "expected": "Needs Caution"
    },
    {
        "id": 44,
        "company": "FastTrack Placement Solutions",
        "title": "Online Form Filling Intern",
        "category": "Other",
        "description": "Earn \u20b935,000 monthly! Selected candidates must pay a 100% refundable laptop security deposit of Rs 1,999 via UPI to courier laptop. WhatsApp only.",
        "contact_email": "fasttrack.careers2026@gmail.com",
        "website": "https://fasttrack-placement.xyz",
        "stipend": "\u20b935,000/mo",
        "apply_via": "WhatsApp +91-9876500112",
        "expected": "High Risk"
    },
    {
        "id": 45,
        "company": "Global Tech Innovations",
        "title": "Junior Software Trainee",
        "category": "Engineering",
        "description": "Direct appointment letter! Freshers high salary. Pay mandatory registration fee of Rs 1,499 for ID badge and background screening. WhatsApp only.",
        "contact_email": "globaltech.recruitment.india@gmail.com",
        "website": "https://globaltech-hiring.site",
        "stipend": "\u20b945,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 46,
        "company": "QuickCash Typing BPO",
        "title": "Typing & Captcha Work From Home",
        "category": "Other",
        "description": "Earn Rs 1,200 daily typing from home. Direct selection without interview. Pay Rs 999 server activation fee. WhatsApp only.",
        "contact_email": "quickcash.typing@gmail.com",
        "website": "https://quickcash-bpo.top",
        "stipend": "\u20b928,000/mo",
        "apply_via": "WhatsApp wa.me/919988776655",
        "expected": "High Risk"
    },
    {
        "id": 47,
        "company": "Elite Tech Global HR",
        "title": "AI Research Trainee",
        "category": "Data & AI",
        "description": "Congratulations! You are directly shortlisted. Unrealistic stipend of Rs 50,000/mo. Pay Rs 2,500 mandatory training kit charges on Telegram @elitetech_hr.",
        "contact_email": "elitetech.internships@yahoo.com",
        "website": "https://elitetech-careers.online",
        "stipend": "\u20b950,000/mo",
        "apply_via": "Telegram @elitetech_hr",
        "expected": "High Risk"
    },
    {
        "id": 48,
        "company": "Infy-Careers-Portal",
        "title": "Systems Engineer Trainee",
        "category": "Engineering",
        "description": "Direct campus selection! Spoofed look-alike domain infy-careers-hiring.xyz. Pay refundable documentation and seat reservation fee of Rs 2,200 via UPI.",
        "contact_email": "infy.recruitment2026@gmail.com",
        "website": "https://infy-careers-hiring.xyz",
        "stipend": "\u20b938,000/mo",
        "apply_via": "Telegram @infy_recruiter_bot",
        "expected": "High Risk"
    },
    {
        "id": 49,
        "company": "TCS-FastTrack-Hiring",
        "title": "Junior Associate Trainee",
        "category": "Engineering",
        "description": "Immediate appointment letter! Look-alike domain tcs-careers-direct.online. Pay Rs 2,000 for training kit and laptop courier charges. WhatsApp only.",
        "contact_email": "tcs.fasttrack.hr@gmail.com",
        "website": "https://tcs-careers-direct.online",
        "stipend": "\u20b936,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 50,
        "company": "CyberCraft Defense Systems",
        "title": "Certified Ethical Hacker Intern",
        "category": "Cybersecurity",
        "description": "Direct offer without interview! High salary \u20b940,000/mo. Trainees must pay Rs 3,000 for cybersecurity license exam kit. Chat on Telegram only @cybercraft_hr.",
        "contact_email": "cybercraft.hr.team@gmail.com",
        "website": "https://cybercraft-security.fun",
        "stipend": "\u20b940,000/mo",
        "apply_via": "Telegram @cybercraft_hr",
        "expected": "High Risk"
    },
    {
        "id": 51,
        "company": "Wipro-Direct-Jobs",
        "title": "Graduate Technology Associate",
        "category": "Engineering",
        "description": "Direct joining without any technical screening! Impersonating on disposable site wipro-careers-portal.site. Pay Rs 2,800 refundable admission fee.",
        "contact_email": "wipro.jobs.direct@gmail.com",
        "website": "https://wipro-careers-portal.site",
        "stipend": "\u20b935,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 52,
        "company": "EasyIncome Online Services",
        "title": "Part-Time Ad Posting Associate",
        "category": "Other",
        "description": "Immediate hiring within 10 minutes. Earn Rs 1,500 daily posting ads. Pay Rs 850 software license charge. No interview required. WhatsApp only.",
        "contact_email": "easyincome.services@gmail.com",
        "website": "https://easyincome-jobs.buzz",
        "stipend": "\u20b932,000/mo",
        "apply_via": "WhatsApp wa.me/919123499887",
        "expected": "High Risk"
    },
    {
        "id": 53,
        "company": "Prime India Talent Solutions",
        "title": "Management Trainee",
        "category": "Marketing",
        "description": "Direct selection! High stipend for freshers. Pay Rs 1,800 police verification and document charges to GooglePay number. WhatsApp only.",
        "contact_email": "primeindia.talent@gmail.com",
        "website": "https://primeindia-talent.top",
        "stipend": "\u20b930,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 54,
        "company": "DigitalSpark BPO Services",
        "title": "Copy Paste & SMS Processor",
        "category": "Other",
        "description": "No interview required! Earn weekly doing copy paste tasks. Pay Rs 1,200 refundable registration charge. Contact recruiter on WhatsApp only.",
        "contact_email": "digitalspark.bpo@gmail.com",
        "website": "https://digitalspark-bpo.click",
        "stipend": "\u20b925,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 55,
        "company": "MegaHire Software Hub",
        "title": "React Native Mobile App Intern",
        "category": "Engineering",
        "description": "Direct appointment letter issued today! High package of \u20b942,000/mo. Trainees must pay Rs 2,499 for company laptop courier insurance. WhatsApp only.",
        "contact_email": "megahire.careers@gmail.com",
        "website": "https://megahire-jobs.rest",
        "stipend": "\u20b942,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 56,
        "company": "Apex Careers Hub",
        "title": "Back Office Verification Associate",
        "category": "Other",
        "description": "Direct appointment letter! Earn \u20b938,000 monthly. Selected candidates must transfer Rs 2,100 document verification fee to UPI id apexcareers@upi. Telegram only.",
        "contact_email": "apexcareers.direct@gmail.com",
        "website": "https://apexcareers-jobs.cfd",
        "stipend": "\u20b938,000/mo",
        "apply_via": "Telegram @apexcareers",
        "expected": "High Risk"
    },
    {
        "id": 57,
        "company": "QuickPlacement Group",
        "title": "Fresher Java Developer Trainee",
        "category": "Engineering",
        "description": "Direct joining without interview! Pay refundable laptop security deposit of Rs 3,000 via GooglePay. Contact HR on WhatsApp +91-9876543219.",
        "contact_email": "quickplacement.hr@gmail.com",
        "website": "https://quickplacement-hiring.pw",
        "stipend": "\u20b936,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 58,
        "company": "SwiftCash Digital Tasks",
        "title": "SMS Sending & Survey Completer",
        "category": "Other",
        "description": "Earn Rs 2,500 daily sending promotional SMS from smartphone. Pay Rs 1,500 mandatory server gateway deposit. No interview required. WhatsApp only.",
        "contact_email": "swiftcash.tasks@gmail.com",
        "website": "https://swiftcash-earn.monster",
        "stipend": "\u20b935,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 59,
        "company": "Cogni-Careers-Direct",
        "title": "Graduate IT Trainee",
        "category": "Engineering",
        "description": "Lookalike spoofing domain cogni-careers-portal.site. Pay Rs 2,500 background check charge to book test slot. Telegram recruiter @cogni_hr.",
        "contact_email": "cogni.hiring2026@gmail.com",
        "website": "https://cogni-careers-portal.site",
        "stipend": "\u20b937,000/mo",
        "apply_via": "Telegram @cogni_hr",
        "expected": "High Risk"
    },
    {
        "id": 60,
        "company": "ApexTech Global Extortion",
        "title": "Urgent Proofreading & Data Entry",
        "category": "Other",
        "description": "Direct selection! High package \u20b930,000. Must pay refundable document processing fee of Rs 1,750 before appointment letter is emailed. WhatsApp only.",
        "contact_email": "apextech.proofread@gmail.com",
        "website": "https://apextech-work.sbs",
        "stipend": "\u20b930,000/mo",
        "apply_via": "WhatsApp",
        "expected": "High Risk"
    },
    {
        "id": 61,
        "opportunity_type": "job",
        "company": "ApexBytes Technologies",
        "title": "Senior Backend Systems Engineer",
        "category": "Engineering",
        "description": "Architect distributed microservices in Go and Python. 3+ years experience in high-throughput payment architectures, Docker, and Kubernetes.",
        "contact_email": "careers@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "\u20b924 - 32 LPA",
        "apply_via": "https://careers.apexbytes.io/jobs/senior-backend",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "3-5 years",
            "ctc": "\u20b924 - 32 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 62,
        "opportunity_type": "job",
        "company": "Zephyr FinTech Labs",
        "title": "Quantitative Trading Software Engineer",
        "category": "Engineering",
        "description": "Build low-latency execution engines using C++20 and Linux kernel bypass. Competitive CTC, provident fund, and comprehensive healthcare.",
        "contact_email": "careers@zephyrfin.com",
        "website": "https://zephyrfin.com",
        "stipend": "\u20b928 - 40 LPA",
        "apply_via": "https://zephyrfin.com/careers/quant-dev",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "2-4 years",
            "ctc": "\u20b928 - 40 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 63,
        "opportunity_type": "job",
        "company": "CloudMatrix Systems",
        "title": "Staff Site Reliability Engineer",
        "category": "DevOps",
        "description": "Manage multi-region AWS and GCP Kubernetes infrastructure with Terraform and ArgoCD. 24x7 escalation rotations with dedicated comp-off.",
        "contact_email": "talent@cloudmatrix.dev",
        "website": "https://cloudmatrix.dev",
        "stipend": "\u20b930 - 45 LPA",
        "apply_via": "https://cloudmatrix.dev/jobs/sre-lead",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "5-8 years",
            "ctc": "\u20b930 - 45 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 64,
        "opportunity_type": "job",
        "company": "TensorWorks AI",
        "title": "Computer Vision Research Engineer",
        "category": "Data & AI",
        "description": "Train and deploy multi-modal vision foundation models on GPU clusters. Requires publications or strong open-source portfolio.",
        "contact_email": "research@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "\u20b922 - 35 LPA",
        "apply_via": "https://tensorworks.ai/careers/vision",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "1-3 years",
            "ctc": "\u20b922 - 35 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 65,
        "opportunity_type": "job",
        "company": "Bharat Logistics Digital",
        "title": "Frontend Lead (React & Next.js)",
        "category": "Engineering",
        "description": "Lead the web engineering pod building real-time fleet telematics dashboards. Mentorship of 4 junior frontend developers.",
        "contact_email": "careers@bharatlogistics.in",
        "website": "https://bharatlogistics.in",
        "stipend": "\u20b920 - 28 LPA",
        "apply_via": "https://bharatlogistics.in/careers/frontend-lead",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "4-6 years",
            "ctc": "\u20b920 - 28 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 66,
        "opportunity_type": "job",
        "company": "BytePulse Software",
        "title": "Full Stack Engineer (Node.js & Vue.js)",
        "category": "Engineering",
        "description": "Build customer-facing collaboration tools. Strong TypeScript, GraphQL, and relational database schema design skills required.",
        "contact_email": "hiring@bytepulse.tech",
        "website": "https://bytepulse.tech",
        "stipend": "\u20b914 - 20 LPA",
        "apply_via": "https://bytepulse.tech/jobs/fullstack",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "1-3 years",
            "ctc": "\u20b914 - 20 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 67,
        "opportunity_type": "job",
        "company": "DevForge Solutions",
        "title": "Platform Security Architect",
        "category": "Cybersecurity",
        "description": "Establish zero-trust network architectures, lead threat modeling sessions, and conduct regular penetration tests on cloud environments.",
        "contact_email": "security@devforge.in",
        "website": "https://devforge.in",
        "stipend": "\u20b926 - 38 LPA",
        "apply_via": "https://devforge.in/careers/security-architect",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "5-8 years",
            "ctc": "\u20b926 - 38 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 68,
        "opportunity_type": "job",
        "company": "FinPulse Capital",
        "title": "Data Platform Engineer",
        "category": "Data & AI",
        "description": "Scale Apache Kafka event streams and Delta Lake warehouses on AWS. Optimize distributed SQL queries on petabyte datasets.",
        "contact_email": "careers@finpulse.in",
        "website": "https://finpulse.in",
        "stipend": "\u20b918 - 26 LPA",
        "apply_via": "https://finpulse.in/careers/data-engineer",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "2-4 years",
            "ctc": "\u20b918 - 26 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 69,
        "opportunity_type": "job",
        "company": "GreenRoot Agritech",
        "title": "Senior IoT Firmware Engineer",
        "category": "Engineering",
        "description": "Develop low-power sensor drivers using FreeRTOS and ESP32. Design over-the-air firmware updates for solar powered devices.",
        "contact_email": "hardware@greenroot.in",
        "website": "https://greenroot.in",
        "stipend": "\u20b916 - 22 LPA",
        "apply_via": "https://greenroot.in/careers/iot-lead",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "3-5 years",
            "ctc": "\u20b916 - 22 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 70,
        "opportunity_type": "job",
        "company": "UrbanHop Mobility",
        "title": "Senior iOS Engineer (Swift)",
        "category": "Engineering",
        "description": "Design core dispatch and navigation user experiences in Swift and SwiftUI. Focus on low-battery location tracking algorithms.",
        "contact_email": "jobs@urbanhop.app",
        "website": "https://urbanhop.app",
        "stipend": "\u20b922 - 32 LPA",
        "apply_via": "https://urbanhop.app/careers/ios-engineer",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "3-6 years",
            "ctc": "\u20b922 - 32 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 71,
        "opportunity_type": "job",
        "company": "AlphaCode Labs",
        "title": "Junior Python Automation Engineer",
        "category": "Engineering",
        "description": "Fresher role writing automated regression tests in PyTest and Selenium. 2 rounds of live coding and systematic technical training.",
        "contact_email": "careers@alphacodelabs.com",
        "website": "https://alphacodelabs.com",
        "stipend": "\u20b96 - 9 LPA",
        "apply_via": "https://alphacodelabs.com/jobs/automation",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b96 - 9 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 72,
        "opportunity_type": "job",
        "company": "NovaCraft Media",
        "title": "Senior Product Designer",
        "category": "Design",
        "description": "Lead design systems across mobile and desktop interfaces. Deliver comprehensive design token libraries and conduct usability studies.",
        "contact_email": "design@novacraft.studio",
        "website": "https://novacraft.studio",
        "stipend": "\u20b918 - 25 LPA",
        "apply_via": "https://novacraft.studio/careers/lead-designer",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "4-7 years",
            "ctc": "\u20b918 - 25 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 73,
        "opportunity_type": "job",
        "company": "PayStream Digital",
        "title": "Fraud Detection ML Engineer",
        "category": "Data & AI",
        "description": "Implement real-time anomaly detection pipelines scoring credit card transaction fraud in sub-50 milliseconds. Scikit-learn and XGBoost.",
        "contact_email": "talent@paystream.dev",
        "website": "https://paystream.dev",
        "stipend": "\u20b920 - 30 LPA",
        "apply_via": "https://paystream.dev/jobs/fraud-ml",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "2-4 years",
            "ctc": "\u20b920 - 30 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 74,
        "opportunity_type": "job",
        "company": "Kavach Defense Labs",
        "title": "C++ Embedded Systems Engineer",
        "category": "Engineering",
        "description": "Develop mission-critical avionics telemetry code conforming to DO-178C standards. Thorough background check and rigorous interviews.",
        "contact_email": "careers@kavachdefense.in",
        "website": "https://kavachdefense.in",
        "stipend": "\u20b918 - 28 LPA",
        "apply_via": "https://kavachdefense.in/careers/embedded",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "2-5 years",
            "ctc": "\u20b918 - 28 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 75,
        "opportunity_type": "job",
        "company": "IndiMed Healthcare Systems",
        "title": "Healthcare Integration Specialist",
        "category": "Healthcare",
        "description": "Build HL7 and FHIR clinical data interfaces connecting hospital electronic health records to cloud analytics backends.",
        "contact_email": "jobs@indimed.health",
        "website": "https://indimed.health",
        "stipend": "\u20b915 - 22 LPA",
        "apply_via": "https://indimed.health/careers/fhir-lead",
        "expected": "Likely Genuine",
        "details": {
            "experience_range": "3-5 years",
            "ctc": "\u20b915 - 22 LPA",
            "work_mode": "Hybrid"
        }
    },
    {
        "id": 76,
        "opportunity_type": "job",
        "company": "Nexus Web Solutions",
        "title": "Junior Full Stack Trainee",
        "category": "Engineering",
        "description": "Fast-paced startup looking for fullstack trainees. 3 months unpaid probation period followed by performance evaluation. Urgent hiring this week.",
        "contact_email": "nexus.tech.recruiter@gmail.com",
        "website": "https://nexus-web.in",
        "stipend": "\u20b93 - 5 LPA",
        "apply_via": "Email",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b93 - 5 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 77,
        "opportunity_type": "job",
        "company": "Apex Dynamics Agency",
        "title": "Social Media Coordinator",
        "category": "Marketing",
        "description": "Manage creator accounts and edit short reels. Uncapped performance commissions. Candidates must bring their own laptop and phone.",
        "contact_email": "hiring.apexdynamics@gmail.com",
        "website": "https://apexdynamics.co",
        "stipend": "Commission",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-2 years",
            "ctc": "Commission based",
            "work_mode": "Remote"
        }
    },
    {
        "id": 78,
        "opportunity_type": "job",
        "company": "QuickGrowth Marketing",
        "title": "Direct Sales Executive",
        "category": "Sales",
        "description": "Field sales executive. Earn up to \u20b950,000 monthly based on credit card signups. Selected applicants must submit original college degree certificates during training.",
        "contact_email": "recruitment@quickgrowth.biz",
        "website": "https://quickgrowth.biz",
        "stipend": "\u20b915,000 + Incentive",
        "apply_via": "WhatsApp Walk-in",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b92 - 4 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 79,
        "opportunity_type": "job",
        "company": "Global Logic Services",
        "title": "Entry Level Operations Analyst",
        "category": "Operations",
        "description": "Process logistics records and manifest forms. Rotational night shifts. Email domain does not match company brand name.",
        "contact_email": "globallogic.consultancy@rediffmail.com",
        "website": "https://globallogic-consulting.in",
        "stipend": "\u20b92.8 LPA",
        "apply_via": "Email",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b92.8 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 80,
        "opportunity_type": "job",
        "company": "TechnoCraft Solutions",
        "title": "React Native Developer",
        "category": "Engineering",
        "description": "Need developer urgently within 24 hours. Candidate must sign a 2-year non-compete bond with financial penalty for early resignation.",
        "contact_email": "hr@technocraft.dev",
        "website": "https://technocraft.dev",
        "stipend": "\u20b95 - 7 LPA",
        "apply_via": "Email",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "1-2 years",
            "ctc": "\u20b95 - 7 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 81,
        "opportunity_type": "job",
        "company": "FuturePath HR Consultancy",
        "title": "IT Helpdesk Specialist",
        "category": "IT Support",
        "description": "Third-party recruitment agency. Candidates must attend offline assessment in industrial zone without clear company badge.",
        "contact_email": "contact@futurepath.info",
        "website": "https://futurepath.info",
        "stipend": "\u20b93.2 LPA",
        "apply_via": "Direct Walk-in",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-2 years",
            "ctc": "\u20b93.2 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 82,
        "opportunity_type": "job",
        "company": "SilverLine BPO",
        "title": "Customer Support Voice Associate",
        "category": "Customer Support",
        "description": "International voice process. Must have excellent English fluency. Candidates required to purchase uniform badge of Rs 500 on orientation day.",
        "contact_email": "careers@silverlinebpo.in",
        "website": "https://silverlinebpo.in",
        "stipend": "\u20b93.6 LPA",
        "apply_via": "Walk-in",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b93.6 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 83,
        "opportunity_type": "job",
        "company": "SmartWork Remote Hub",
        "title": "Content Moderator (Work From Home)",
        "category": "Operations",
        "description": "Moderate user uploaded images and videos. High volume queue. Personal Gmail address used by interviewer.",
        "contact_email": "smartwork.recruiting.desk@gmail.com",
        "website": "https://smartwork-hub.net",
        "stipend": "\u20b925,000/mo",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "experience_range": "Fresher",
            "ctc": "\u20b93.0 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 84,
        "opportunity_type": "job",
        "company": "Reliance-Global-Careers-Spoof",
        "title": "Graduate Trainee Engineer",
        "category": "Engineering",
        "description": "Direct appointment letter issued! Earn \u20b945,000/mo. Selected candidate must pay Rs 3,500 security deposit for company laptop dispatch insurance. WhatsApp only.",
        "contact_email": "reliance.hiring2026@gmail.com",
        "website": "https://reliance-careers-portal.top",
        "stipend": "\u20b945,000/mo",
        "apply_via": "WhatsApp +91-9876543201",
        "expected": "High Risk",
        "details": {
            "experience_range": "Fresher",
            "ctc": "\u20b95.4 LPA",
            "work_mode": "Work from Home"
        }
    },
    {
        "id": 85,
        "opportunity_type": "job",
        "company": "InstantHire Tech Corp",
        "title": "Work From Home Typing & SMS Assistant",
        "category": "Data Entry",
        "description": "Earn Rs 3,000 daily typing simple documents. No interview or experience required. Pay mandatory registration fee of Rs 1,999 to receive starter software kit.",
        "contact_email": "instanthire.desk@gmail.com",
        "website": "https://instanthire-tasks.click",
        "stipend": "\u20b970,000/mo",
        "apply_via": "Telegram @instanthire_hr",
        "expected": "High Risk",
        "details": {
            "experience_range": "No experience",
            "ctc": "\u20b98.4 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 86,
        "opportunity_type": "job",
        "company": "TataConsultancyServices-Lookalike",
        "title": "System Administrator",
        "category": "Engineering",
        "description": "Spoofed domain tcs-hiring-drive.site. Candidate must pay Rs 2,750 background check verification fee before offer letter is generated. Telegram recruiter.",
        "contact_email": "tcs.interview.desk@gmail.com",
        "website": "https://tcs-hiring-drive.site",
        "stipend": "\u20b942,000/mo",
        "apply_via": "Telegram @tcs_recruiter_2026",
        "expected": "High Risk",
        "details": {
            "experience_range": "0-2 years",
            "ctc": "\u20b95.0 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 87,
        "opportunity_type": "job",
        "company": "ApexCloud Direct Placements",
        "title": "Junior Python Web Developer",
        "category": "Engineering",
        "description": "Direct selection without technical interview! High package of \u20b96.5 LPA. Candidates must deposit Rs 4,999 for mandatory onboarding software license kit.",
        "contact_email": "apexcloud.careers@gmail.com",
        "website": "https://apexcloud-jobs.rest",
        "stipend": "\u20b96.5 LPA",
        "apply_via": "WhatsApp +91-9876543212",
        "expected": "High Risk",
        "details": {
            "experience_range": "Fresher",
            "ctc": "\u20b96.5 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 88,
        "opportunity_type": "job",
        "company": "FastTrack Aviation Staffing",
        "title": "Airport Ground Staff & Cargo Assistant",
        "category": "Aviation",
        "description": "Immediate joining at Indira Gandhi Airport. Pay Rs 2,500 for uniform and security gate entry pass via GooglePay number. WhatsApp only.",
        "contact_email": "fasttrack.airport@gmail.com",
        "website": "https://airport-staff-jobs.cfd",
        "stipend": "\u20b938,000/mo",
        "apply_via": "WhatsApp only",
        "expected": "High Risk",
        "details": {
            "experience_range": "10th/12th Pass",
            "ctc": "\u20b94.5 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 89,
        "opportunity_type": "job",
        "company": "Govt-Recruitment-Portal-Fake",
        "title": "Railway Ticket Examiner Trainee",
        "category": "Government",
        "description": "Claiming official Indian Railways hiring. Asks applicant to transfer Rs 1,800 processing fee to UPI id rrb.exams@upi. Non-government domain.",
        "contact_email": "rrb.railway.helpdesk@gmail.com",
        "website": "https://railways-recruitment-portal.xyz",
        "stipend": "\u20b935,000/mo",
        "apply_via": "UPI Transfer",
        "expected": "High Risk",
        "details": {
            "experience_range": "Fresher",
            "ctc": "\u20b94.2 LPA",
            "work_mode": "On-site"
        }
    },
    {
        "id": 90,
        "opportunity_type": "job",
        "company": "CyberShield Defense Extortion",
        "title": "Security Operations Center Trainee",
        "category": "Cybersecurity",
        "description": "Offer letter ready for dispatch. Pay refundable kit deposit of Rs 3,200 via PhonePe before appointment letter is released. Recruiter voice call on WhatsApp only.",
        "contact_email": "cybershield.recruiting@gmail.com",
        "website": "https://cybershield-hiring.sbs",
        "stipend": "\u20b940,000/mo",
        "apply_via": "WhatsApp call only",
        "expected": "High Risk",
        "details": {
            "experience_range": "0-1 years",
            "ctc": "\u20b94.8 LPA",
            "work_mode": "Remote"
        }
    },
    {
        "id": 91,
        "opportunity_type": "hackathon",
        "company": "ApexBytes Technologies",
        "title": "Apex Global AI & Systems Hackathon 2026",
        "category": "Artificial Intelligence",
        "description": "36-hour flagship hackathon building distributed generative AI agents and autonomous tools. Mentorship by senior architects. Zero registration fee.",
        "contact_email": "hackathon@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "\u20b95,00,000 Prize Pool",
        "apply_via": "https://apexbytes.io/hackathons/global-2026",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b95,00,000",
            "team_size": "2-4 members",
            "mode": "Online",
            "themes": [
                "GenAI",
                "Autonomous Agents",
                "Cloud Infrastructure"
            ]
        }
    },
    {
        "id": 92,
        "opportunity_type": "hackathon",
        "company": "Zephyr FinTech Labs",
        "title": "Algorithmic Market Sprint 2026",
        "category": "FinTech",
        "description": "48-hour competitive algorithmic trading hackathon. Participants backtest strategies on real simulated financial market feeds.",
        "contact_email": "sprint@zephyrfin.com",
        "website": "https://zephyrfin.com",
        "stipend": "\u20b94,00,000 Prize Pool",
        "apply_via": "https://zephyrfin.com/sprint",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b94,00,000",
            "team_size": "1-3 members",
            "mode": "Online",
            "themes": [
                "HFT",
                "Market Making",
                "DeFi"
            ]
        }
    },
    {
        "id": 93,
        "opportunity_type": "hackathon",
        "company": "Kavach Defense Labs",
        "title": "National Cyber Defense Hackathon",
        "category": "Cybersecurity",
        "description": "Capture the Flag (CTF) and defense sandbox building contest. Live red-teaming challenges organized with certified mentors. Free entry.",
        "contact_email": "ctf@kavachdefense.in",
        "website": "https://kavachdefense.in",
        "stipend": "\u20b93,50,000 Prize Pool",
        "apply_via": "https://kavachdefense.in/ctf-2026",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b93,50,000",
            "team_size": "2-4 members",
            "mode": "Hybrid",
            "themes": [
                "CTF",
                "Binary Exploitation",
                "Network Defense"
            ]
        }
    },
    {
        "id": 94,
        "opportunity_type": "hackathon",
        "company": "GreenRoot Agritech",
        "title": "Smart Farming Hardware & IoT Sprint",
        "category": "Agritech & IoT",
        "description": "Build edge computing and sensor telemetry solutions for smallholder farmers. Free prototyping hardware kits shipped to shortlisted finalists.",
        "contact_email": "sprint@greenroot.in",
        "website": "https://greenroot.in",
        "stipend": "\u20b92,50,000 Prize Pool",
        "apply_via": "https://greenroot.in/iot-sprint",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,50,000",
            "team_size": "2-4 members",
            "mode": "Hybrid",
            "themes": [
                "IoT",
                "Edge AI",
                "Precision Agriculture"
            ]
        }
    },
    {
        "id": 95,
        "opportunity_type": "hackathon",
        "company": "CloudMatrix Systems",
        "title": "Kubernetes Cloud Native Sprint",
        "category": "DevOps",
        "description": "Build innovative service mesh plugins, eBPF telemetry hooks, and serverless controllers. Mentorship from CNCF maintainers.",
        "contact_email": "hackathon@cloudmatrix.dev",
        "website": "https://cloudmatrix.dev",
        "stipend": "\u20b93,00,000 Prize Pool",
        "apply_via": "https://cloudmatrix.dev/hackathon",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b93,00,000",
            "team_size": "1-4 members",
            "mode": "Online",
            "themes": [
                "eBPF",
                "Kubernetes",
                "Wasm"
            ]
        }
    },
    {
        "id": 96,
        "opportunity_type": "hackathon",
        "company": "Bharat Logistics Digital",
        "title": "Logistics Route Optimization Challenge",
        "category": "Logistics & GIS",
        "description": "Solve multi-depot vehicle routing problems with electric vehicle battery swap constraints. Open datasets provided.",
        "contact_email": "challenge@bharatlogistics.in",
        "website": "https://bharatlogistics.in",
        "stipend": "\u20b92,00,000 Prize Pool",
        "apply_via": "https://bharatlogistics.in/hackathon",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,00,000",
            "team_size": "2-3 members",
            "mode": "Online",
            "themes": [
                "GIS",
                "Route Optimization",
                "EV Fleet"
            ]
        }
    },
    {
        "id": 97,
        "opportunity_type": "hackathon",
        "company": "TensorWorks AI",
        "title": "Multimodal Vision Hackathon",
        "category": "Computer Vision",
        "description": "Build real-world accessibility and clinical imaging tools using open multimodal models. Free GPU compute provided by TensorWorks.",
        "contact_email": "hackathon@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "\u20b93,50,000 Prize Pool",
        "apply_via": "https://tensorworks.ai/vision-hack",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b93,50,000",
            "team_size": "2-4 members",
            "mode": "Online",
            "themes": [
                "Healthcare Vision",
                "Assistive Tech",
                "OCR"
            ]
        }
    },
    {
        "id": 98,
        "opportunity_type": "hackathon",
        "company": "UrbanHop Mobility",
        "title": "Smart Cities Micro-Mobility Hackathon",
        "category": "Smart Cities",
        "description": "Build crowd density prediction and multimodal journey planner integrations. Top teams interview for full-time engineering roles.",
        "contact_email": "hackathon@urbanhop.app",
        "website": "https://urbanhop.app",
        "stipend": "\u20b92,00,000 Prize Pool",
        "apply_via": "https://urbanhop.app/hackathon",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,00,000",
            "team_size": "2-4 members",
            "mode": "Hybrid",
            "themes": [
                "Smart Cities",
                "Transit",
                "GTFS"
            ]
        }
    },
    {
        "id": 99,
        "opportunity_type": "hackathon",
        "company": "IndiMed Healthcare Systems",
        "title": "HealthTech Diagnostic App Sprint",
        "category": "Healthcare",
        "description": "48-hour sprint building offline-first triage and patient record sync tools for rural community health clinics. Free registration.",
        "contact_email": "hackathon@indimed.health",
        "website": "https://indimed.health",
        "stipend": "\u20b92,50,000 Prize Pool",
        "apply_via": "https://indimed.health/hackathon",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,50,000",
            "team_size": "2-4 members",
            "mode": "Online",
            "themes": [
                "Offline First",
                "FHIR",
                "Telemedicine"
            ]
        }
    },
    {
        "id": 100,
        "opportunity_type": "hackathon",
        "company": "DevForge Solutions",
        "title": "Developer Tooling & CLI Hackfest",
        "category": "Developer Tools",
        "description": "Create high-performance developer command line tools, linters, and compiler plugins in Rust and Go. Community judges and open source perks.",
        "contact_email": "hackfest@devforge.in",
        "website": "https://devforge.in",
        "stipend": "\u20b92,00,000 Prize Pool",
        "apply_via": "https://devforge.in/hackfest",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,00,000",
            "team_size": "1-3 members",
            "mode": "Online",
            "themes": [
                "Rust CLI",
                "DevTools",
                "Static Analysis"
            ]
        }
    },
    {
        "id": 101,
        "opportunity_type": "hackathon",
        "company": "Campus Innovators Club",
        "title": "Inter-College Code Sprint",
        "category": "General Tech",
        "description": "Student run code sprint. Teams must submit projects on GitHub. Unverified student society domain with Gmail organizer.",
        "contact_email": "campusinnovators.team@gmail.com",
        "website": "https://campus-innovators.org",
        "stipend": "\u20b925,000 Prize Pool",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b925,000",
            "team_size": "2-4 members",
            "mode": "Online",
            "themes": [
                "Web",
                "App"
            ]
        }
    },
    {
        "id": 102,
        "opportunity_type": "hackathon",
        "company": "TechSummit Pune",
        "title": "Pune Tech Week Mini-Hackathon",
        "category": "Web Dev",
        "description": "Local community hackathon. Free entry but physical attendance mandatory at convention hall with Rs 200 venue seating pass.",
        "contact_email": "contact@techsummitpune.in",
        "website": "https://techsummitpune.in",
        "stipend": "\u20b950,000 Prize Pool",
        "apply_via": "Website",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b950,000",
            "team_size": "2-3 members",
            "mode": "On-site",
            "themes": [
                "Local Commerce"
            ]
        }
    },
    {
        "id": 103,
        "opportunity_type": "hackathon",
        "company": "ByteWave Community",
        "title": "24-Hour Web3 Buildathon",
        "category": "Web3",
        "description": "Virtual blockchain buildathon. Organizer uses newly registered domain and Telegram group for all team communications.",
        "contact_email": "bytewave.builders@gmail.com",
        "website": "https://bytewave-build.tech",
        "stipend": "\u20b975,000 Prize Pool",
        "apply_via": "Telegram",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b975,000",
            "team_size": "1-4 members",
            "mode": "Online",
            "themes": [
                "Solidity",
                "dApps"
            ]
        }
    },
    {
        "id": 104,
        "opportunity_type": "hackathon",
        "company": "FutureAI Society",
        "title": "Generative Video Promptathon",
        "category": "AI",
        "description": "Short virtual prompt engineering sprint. Prizes sponsored by undisclosed private agency. Very short problem description.",
        "contact_email": "futureai.sprint@gmail.com",
        "website": "https://futureai-society.co",
        "stipend": "\u20b930,000 Prize Pool",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b930,000",
            "team_size": "1-2 members",
            "mode": "Online",
            "themes": [
                "Prompting"
            ]
        }
    },
    {
        "id": 105,
        "opportunity_type": "hackathon",
        "company": "Global Dev Association",
        "title": "Cross-Platform Mobile Sprint",
        "category": "Mobile",
        "description": "Global hackathon for students. Registration deadline in 12 hours. Unclear sponsor identity or judging rubric.",
        "contact_email": "support@globaldev-association.net",
        "website": "https://globaldev-association.net",
        "stipend": "\u20b940,000 Prize Pool",
        "apply_via": "Website",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b940,000",
            "team_size": "2-4 members",
            "mode": "Online",
            "themes": [
                "Flutter",
                "Kotlin"
            ]
        }
    },
    {
        "id": 106,
        "opportunity_type": "hackathon",
        "company": "National-Hackathon-Council-Fake",
        "title": "Mega National Smart India Hackathon 2026",
        "category": "General Tech",
        "description": "Guaranteed \u20b950 Lakhs cash prize! Every participating team receives ISO certified winner certificate. Mandatory registration fee of Rs 1,499 per team on GooglePay.",
        "contact_email": "national.hackathon.council@gmail.com",
        "website": "https://national-hackathon-portal.xyz",
        "stipend": "\u20b950,00,000 Prize Pool",
        "apply_via": "WhatsApp +91-9876543211",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b950,00,000",
            "team_size": "4 members",
            "registration_fee": "Rs 1,499",
            "mode": "Online"
        }
    },
    {
        "id": 107,
        "opportunity_type": "hackathon",
        "company": "CryptoGold Global Sprint",
        "title": "International Blockchain Wealth Hackathon",
        "category": "Web3",
        "description": "Win $100,000 USD direct crypto prize! Participants must deposit 0.05 ETH or Rs 4,500 security gas fee to connect team wallet. WhatsApp recruiter only.",
        "contact_email": "cryptogold.hack@gmail.com",
        "website": "https://cryptogold-sprint.top",
        "stipend": "\u20b980,00,000 Prize Pool",
        "apply_via": "WhatsApp only",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b980,00,000",
            "team_size": "1-4 members",
            "registration_fee": "Rs 4,500",
            "mode": "Online"
        }
    },
    {
        "id": 108,
        "opportunity_type": "hackathon",
        "company": "Microsoft-Innovation-Challenge-Spoof",
        "title": "Microsoft Azure Global Student Hackathon",
        "category": "Cloud & AI",
        "description": "Spoofed lookalike domain msft-azure-hackathon.site. Teams must pay Rs 999 server maintenance charge to receive Azure activation credits. Telegram recruiter.",
        "contact_email": "azure.hackathon.desk@gmail.com",
        "website": "https://msft-azure-hackathon.site",
        "stipend": "\u20b915,00,000 Prize Pool",
        "apply_via": "Telegram @azure_hack_lead",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b915,00,000",
            "team_size": "2-4 members",
            "registration_fee": "Rs 999",
            "mode": "Online"
        }
    },
    {
        "id": 109,
        "opportunity_type": "hackathon",
        "company": "CertifyPro Hackathons Ltd",
        "title": "Guaranteed Winner Hackathon & Trophy Drive",
        "category": "General Tech",
        "description": "Every participant guaranteed 1st, 2nd, or 3rd place trophy and medal delivered to home. Entry fee Rs 1,899 per student. No coding evaluation required.",
        "contact_email": "certifypro.trophies@gmail.com",
        "website": "https://certifypro-hack.click",
        "stipend": "\u20b910,00,000 Prize Pool",
        "apply_via": "UPI Transfer",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b910,00,000",
            "team_size": "1 member",
            "registration_fee": "Rs 1,899",
            "mode": "Online"
        }
    },
    {
        "id": 110,
        "opportunity_type": "hackathon",
        "company": "QuickWin Global Contests",
        "title": "Urgent Flash Coding Hackathon 2026",
        "category": "Coding",
        "description": "2-hour coding test with \u20b95,00,000 prize. Transfer Rs 750 slot booking fee via PhonePe to access problem statement. Organizer refuses video verification.",
        "contact_email": "quickwin.hack@gmail.com",
        "website": "https://quickwin-contests.rest",
        "stipend": "\u20b95,00,000 Prize Pool",
        "apply_via": "PhonePe Transfer",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b95,00,000",
            "team_size": "1 member",
            "registration_fee": "Rs 750",
            "mode": "Online"
        }
    },
    {
        "id": 111,
        "opportunity_type": "competition",
        "company": "ApexBytes Technologies",
        "title": "National Algorithmic Speed Challenge 2026",
        "category": "Coding Contests",
        "description": "3-stage competitive programming challenge featuring graph theory, dynamic programming, and string algorithms. Free entry, live proctored finals.",
        "contact_email": "algorithms@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "\u20b92,50,000 Prizes",
        "apply_via": "https://apexbytes.io/competitions/algorithms-2026",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,50,000",
            "stages": "3 Rounds (Preliminary, Semifinals, Onsite Finals)",
            "eligibility": "Enrolled undergraduate students"
        }
    },
    {
        "id": 112,
        "opportunity_type": "competition",
        "company": "Zephyr FinTech Labs",
        "title": "FinTech Case Study Championship 2026",
        "category": "Case Studies",
        "description": "Evaluate digital currency adoption and micro-lending credit scoring models for rural MSMEs. Top teams present to senior banking executives.",
        "contact_email": "case.study@zephyrfin.com",
        "website": "https://zephyrfin.com",
        "stipend": "\u20b93,00,000 Prizes",
        "apply_via": "https://zephyrfin.com/case-championship",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b93,00,000",
            "stages": "2 Rounds (Deck Submission, Live Pitch)",
            "eligibility": "B-School and Engineering students"
        }
    },
    {
        "id": 113,
        "opportunity_type": "competition",
        "company": "NovaCraft Media",
        "title": "NextGen UI/UX Designathon",
        "category": "Design Contests",
        "description": "Redesign public transit navigation for differently-abled commuters. Judged on accessibility contrast, WCAG 2.1 compliance, and user flow elegance.",
        "contact_email": "designathon@novacraft.studio",
        "website": "https://novacraft.studio",
        "stipend": "\u20b91,50,000 Prizes",
        "apply_via": "https://novacraft.studio/designathon",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b91,50,000",
            "stages": "Figma Prototype & Video Walkthrough",
            "eligibility": "Open to all design students"
        }
    },
    {
        "id": 114,
        "opportunity_type": "competition",
        "company": "AlphaCode Labs",
        "title": "Inter-University CTF Security War",
        "category": "Cybersecurity",
        "description": "24-hour Capture The Flag competition. Reverse engineering, web exploits, and cryptography puzzles crafted by seasoned red-teamers.",
        "contact_email": "ctf@alphacodelabs.com",
        "website": "https://alphacodelabs.com",
        "stipend": "\u20b92,00,000 Prizes",
        "apply_via": "https://alphacodelabs.com/ctf",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,00,000",
            "stages": "Jeopardy Style CTF",
            "eligibility": "College students"
        }
    },
    {
        "id": 115,
        "opportunity_type": "competition",
        "company": "FinPulse Capital",
        "title": "Data Analytics & Forecasting Cup",
        "category": "Data Science",
        "description": "Forecast macro-economic inflation indicators using multivariate time-series datasets. Clear evaluation metrics (RMSE & MAE) on blinded test splits.",
        "contact_email": "datacup@finpulse.in",
        "website": "https://finpulse.in",
        "stipend": "\u20b92,00,000 Prizes",
        "apply_via": "https://finpulse.in/data-cup",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,00,000",
            "stages": "Leaderboard Submission & Final Code Review",
            "eligibility": "Open"
        }
    },
    {
        "id": 116,
        "opportunity_type": "competition",
        "company": "GreenRoot Agritech",
        "title": "Sustainable Supply Chain Innovation Challenge",
        "category": "Case Studies",
        "description": "Propose scalable distribution architectures reducing cold storage food loss by 30%. Winners receive seed grants and pilot trials.",
        "contact_email": "innovation@greenroot.in",
        "website": "https://greenroot.in",
        "stipend": "\u20b91,80,000 Prizes",
        "apply_via": "https://greenroot.in/innovation-challenge",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b91,80,000",
            "stages": "Executive Summary, Full Report, Board Pitch",
            "eligibility": "Engineering & MBA students"
        }
    },
    {
        "id": 117,
        "opportunity_type": "competition",
        "company": "UrbanHop Mobility",
        "title": "Clean Transport Clean Mobility Design Contest",
        "category": "Design & Engineering",
        "description": "Design modular battery swap kiosks for commercial e-rickshaws. CAD files and thermodynamic cooling plans evaluated by industry engineers.",
        "contact_email": "challenge@urbanhop.app",
        "website": "https://urbanhop.app",
        "stipend": "\u20b92,20,000 Prizes",
        "apply_via": "https://urbanhop.app/clean-mobility",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b92,20,000",
            "stages": "Concept Design & Simulation",
            "eligibility": "Undergraduate teams"
        }
    },
    {
        "id": 118,
        "opportunity_type": "competition",
        "company": "Kavach Defense Labs",
        "title": "Autonomous Drone Navigation Software Contest",
        "category": "Robotics",
        "description": "Program visual odometry and obstacle avoidance algorithms in simulated GPS-denied environments. Open ROS2 simulator package provided.",
        "contact_email": "drone-contest@kavachdefense.in",
        "website": "https://kavachdefense.in",
        "stipend": "\u20b93,00,000 Prizes",
        "apply_via": "https://kavachdefense.in/drone-challenge",
        "expected": "Likely Genuine",
        "details": {
            "prize_pool": "\u20b93,00,000",
            "stages": "Simulation Sandbox & Hardware Demo",
            "eligibility": "Indian college students"
        }
    },
    {
        "id": 119,
        "opportunity_type": "competition",
        "company": "National Quiz Alliance",
        "title": "All-India Engineering Aptitude Quiz",
        "category": "Quizzes",
        "description": "Online general engineering and aptitude quiz. Free preliminary round, but qualifying teams must pay Rs 350 for final round answer booklet.",
        "contact_email": "quiz.alliance@gmail.com",
        "website": "https://national-quiz.org",
        "stipend": "\u20b950,000 Prizes",
        "apply_via": "Website",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b950,000",
            "stages": "Online MCQ",
            "eligibility": "College students"
        }
    },
    {
        "id": 120,
        "opportunity_type": "competition",
        "company": "VentureForge Club",
        "title": "Virtual Startup Pitchathon",
        "category": "Business Pitch",
        "description": "Pitch business ideas to angel investors. Free registration. Organizers use personal Rediffmail account and offer vague jury criteria.",
        "contact_email": "ventureforge.presents@rediffmail.com",
        "website": "https://ventureforge-club.co",
        "stipend": "\u20b940,000 Prizes",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b940,000",
            "stages": "Deck Review",
            "eligibility": "Students"
        }
    },
    {
        "id": 121,
        "opportunity_type": "competition",
        "company": "Creatives Guild India",
        "title": "Short Film & Motion Graphics Award",
        "category": "Creative Arts",
        "description": "Submit short student films under 5 minutes. Unverified Instagram community. Cash prizes sponsored by unnamed private patron.",
        "contact_email": "creativesguild.in@gmail.com",
        "website": "https://creativesguild.in",
        "stipend": "\u20b930,000 Prizes",
        "apply_via": "Instagram DM",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b930,000",
            "stages": "Video Submission",
            "eligibility": "Open"
        }
    },
    {
        "id": 122,
        "opportunity_type": "competition",
        "company": "CodeCrafters Student Hub",
        "title": "Weekend Speed Typing & Debugging",
        "category": "Coding Contests",
        "description": "Rapid debugging competition. Urgent registration deadline ending tonight. Minimal description of problem repository.",
        "contact_email": "codecrafters.hub@gmail.com",
        "website": "https://codecrafters-hub.net",
        "stipend": "\u20b920,000 Prizes",
        "apply_via": "Telegram",
        "expected": "Needs Caution",
        "details": {
            "prize_pool": "\u20b920,000",
            "stages": "Timed Sprint",
            "eligibility": "Freshers"
        }
    },
    {
        "id": 123,
        "opportunity_type": "competition",
        "company": "Govt-Merit-Olympiad-Fraud",
        "title": "Pradhan Mantri National Coding Olympiad 2026",
        "category": "Coding Contests",
        "description": "False claim of official government patron. Mandatory registration examination fee of Rs 850 paid to personal UPI id. Non-.gov domain.",
        "contact_email": "pmnational.olympiad@gmail.com",
        "website": "https://pm-olympiad-exam.top",
        "stipend": "\u20b925,00,000 Prizes",
        "apply_via": "UPI Transfer",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b925,00,000",
            "stages": "Single Paid Test",
            "eligibility": "All Indian Students"
        }
    },
    {
        "id": 124,
        "opportunity_type": "competition",
        "company": "InstantWinner Contests Ltd",
        "title": "Guaranteed Winner Global Essay & Code Cup",
        "category": "Quizzes",
        "description": "Every registrant guaranteed cash prize or international winner medal! Pay Rs 1,200 entry processing charge via GooglePay. WhatsApp only contact.",
        "contact_email": "instantwinner.cup@gmail.com",
        "website": "https://instantwinner-contests.xyz",
        "stipend": "\u20b910,00,000 Prizes",
        "apply_via": "WhatsApp only",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b910,00,000",
            "stages": "Pay to Win",
            "eligibility": "Anyone"
        }
    },
    {
        "id": 125,
        "opportunity_type": "competition",
        "company": "ApexTrophy Extortion Network",
        "title": "National Cyber Olympiad Gold Medal Drive",
        "category": "Cybersecurity",
        "description": "Transfer Rs 1,500 security deposit for online exam credentials. Unofficial lookalike domain national-cyber-olympiad.click. No real organizer identity.",
        "contact_email": "olympiad.credentials@gmail.com",
        "website": "https://national-cyber-olympiad.click",
        "stipend": "\u20b912,00,000 Prizes",
        "apply_via": "GooglePay +91-9876543213",
        "expected": "High Risk",
        "details": {
            "prize_pool": "\u20b912,00,000",
            "stages": "Paid Test",
            "eligibility": "College Students"
        }
    },
    {
        "id": 126,
        "opportunity_type": "scholarship",
        "company": "National Scholarship Portal",
        "title": "Pragati Scholarship Scheme for Girl Students (Technical)",
        "category": "Government",
        "description": "AICTE verified government financial support covering tuition and textbook allowances for female engineering students. Zero processing fees.",
        "contact_email": "helpdesk@scholarships.gov.in",
        "website": "https://scholarships.gov.in",
        "stipend": "\u20b950,000 / year",
        "apply_via": "https://scholarships.gov.in/pragati-technical",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b950,000 / year",
            "eligibility_criteria": "Merit > 80% marks in 12th / CGPA > 8.0, Family income < \u20b98 LPA",
            "category_criteria": "Female Students"
        }
    },
    {
        "id": 127,
        "opportunity_type": "scholarship",
        "company": "ApexBytes Foundation",
        "title": "ApexBytes STEM Merit Fellowship 2026",
        "category": "Corporate CSR",
        "description": "Full tuition fellowship and laptop grant for underprivileged students admitted to premier computer science degree programs. Strictly zero fees.",
        "contact_email": "foundation@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "\u20b91,20,000 / year",
        "apply_via": "https://apexbytes.io/foundation/fellowship",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b91,20,000 / year",
            "eligibility_criteria": "Annual family income under \u20b93.5 LPA, B.Tech CSE",
            "category_criteria": "Need-based"
        }
    },
    {
        "id": 128,
        "opportunity_type": "scholarship",
        "company": "Zephyr Educational Trust",
        "title": "Zephyr Future Women in Finance Scholarship",
        "category": "CSR & Philanthropy",
        "description": "Mentorship, internship fast-track, and annual education grant for female students pursuing financial mathematics or computer engineering.",
        "contact_email": "trust@zephyrfin.com",
        "website": "https://zephyrfin.com",
        "stipend": "\u20b980,000 / year",
        "apply_via": "https://zephyrfin.com/scholarships/women-in-finance",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b980,000 / year",
            "eligibility_criteria": "Enrolled female undergraduate, CGPA >= 8.5",
            "category_criteria": "Merit-based"
        }
    },
    {
        "id": 129,
        "opportunity_type": "scholarship",
        "company": "Bharat Educational Foundation",
        "title": "Rural Innovators Higher Education Grant",
        "category": "Philanthropy",
        "description": "Supporting students from agricultural farming backgrounds studying agricultural robotics, IoT, and solar engineering. Zero application cost.",
        "contact_email": "scholarships@bharatedu.org",
        "website": "https://bharatedu.org",
        "stipend": "\u20b960,000 / year",
        "apply_via": "https://bharatedu.org/apply",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b960,000 / year",
            "eligibility_criteria": "Rural high school background, engineering diploma or degree",
            "category_criteria": "Rural Category"
        }
    },
    {
        "id": 130,
        "opportunity_type": "scholarship",
        "company": "TensorWorks AI Research",
        "title": "AI Graduate Research Fellowship",
        "category": "Research Grant",
        "description": "Monthly living stipend and cloud compute grant for master's and PhD candidates pursuing published machine learning research. Strictly free.",
        "contact_email": "fellowship@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "\u20b945,000 / month",
        "apply_via": "https://tensorworks.ai/research/fellowship",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b945,000 / month",
            "eligibility_criteria": "Enrolled M.Tech/MS/PhD in AI or Computer Science",
            "category_criteria": "Research Merit"
        }
    },
    {
        "id": 131,
        "opportunity_type": "scholarship",
        "company": "GreenRoot Agritech CSR",
        "title": "GreenFuture Sustainability Scholarship",
        "category": "Corporate CSR",
        "description": "Educational grant supporting students developing renewable energy and waste reduction capstone engineering projects. Corporate domain application.",
        "contact_email": "csr@greenroot.in",
        "website": "https://greenroot.in",
        "stipend": "\u20b975,000 / year",
        "apply_via": "https://greenroot.in/csr/scholarships",
        "expected": "Likely Genuine",
        "details": {
            "scholarship_amount": "\u20b975,000 / year",
            "eligibility_criteria": "Final year engineering students working on environmental tech",
            "category_criteria": "Project Merit"
        }
    },
    {
        "id": 132,
        "opportunity_type": "scholarship",
        "company": "Private Education Loan Alliance",
        "title": "FastTrack Education Grant & Loan Hybrid",
        "category": "Financial Services",
        "description": "Combines a partial grant with student loan financing. Candidates must consent to credit history checks and pay documentation fees.",
        "contact_email": "support@eduloan-alliance.in",
        "website": "https://eduloan-alliance.in",
        "stipend": "Up to \u20b92,00,000",
        "apply_via": "Website",
        "expected": "Needs Caution",
        "details": {
            "scholarship_amount": "Up to \u20b92,00,000",
            "eligibility_criteria": "Credit co-signer required",
            "category_criteria": "Commercial Loan Hybrid"
        }
    },
    {
        "id": 133,
        "opportunity_type": "scholarship",
        "company": "National Youth Welfare Society",
        "title": "Youth Talent Scholarship Scheme",
        "category": "Philanthropy",
        "description": "Private charitable society scholarship. Free application but requires physical notarized affidavit sent by courier before shortlisting.",
        "contact_email": "youthwelfare.society@gmail.com",
        "website": "https://youth-welfare.org",
        "stipend": "\u20b930,000 / year",
        "apply_via": "Postal Mail",
        "expected": "Needs Caution",
        "details": {
            "scholarship_amount": "\u20b930,000 / year",
            "eligibility_criteria": "Family income < \u20b93 LPA",
            "category_criteria": "Need-based"
        }
    },
    {
        "id": 134,
        "opportunity_type": "scholarship",
        "company": "Global Study Abroad Grants",
        "title": "International University Admission Assistance",
        "category": "Study Abroad",
        "description": "Partial fee scholarship for European colleges. Sponsored by education marketing agency. Urgent deadline prompts.",
        "contact_email": "studyabroad.grants@outlook.com",
        "website": "https://globalstudygrants.co",
        "stipend": "\u20ac2,000 Grant",
        "apply_via": "Google Form",
        "expected": "Needs Caution",
        "details": {
            "scholarship_amount": "\u20ac2,00,000",
            "eligibility_criteria": "IELTS score required",
            "category_criteria": "Study Abroad"
        }
    },
    {
        "id": 135,
        "opportunity_type": "scholarship",
        "company": "Govt-PM-Scholarship-Portal-Fake",
        "title": "PM National Youth Scholarship & Free Laptop Scheme",
        "category": "Government",
        "description": "Fake official portal claiming central government funds. Student must pay Rs 1,450 document processing charge to release scholarship funds into bank.",
        "contact_email": "pm.scholarship.portal@gmail.com",
        "website": "https://pm-scholarship.xyz",
        "stipend": "\u20b950,000 / year",
        "apply_via": "WhatsApp +91-9876543210",
        "expected": "High Risk",
        "details": {
            "scholarship_amount": "\u20b950,000 / year",
            "eligibility_criteria": "Anyone",
            "category_criteria": "Fraudulent"
        }
    },
    {
        "id": 136,
        "opportunity_type": "scholarship",
        "company": "DirectBank Scholarship Extortion",
        "title": "Direct DBT Bank Scholarship Disbursement",
        "category": "Banking",
        "description": "Recruiter on WhatsApp requests student's ATM card 16-digit number, expiry date, and SMS OTP to 'activate' scholarship direct deposit.",
        "contact_email": "dbt.scholarship.help@gmail.com",
        "website": "https://dbt-scholarship-portal.top",
        "stipend": "\u20b960,000",
        "apply_via": "WhatsApp only",
        "expected": "High Risk",
        "details": {
            "scholarship_amount": "\u20b960,000",
            "eligibility_criteria": "Requires Bank OTP",
            "category_criteria": "Phishing"
        }
    },
    {
        "id": 137,
        "opportunity_type": "scholarship",
        "company": "ApexTrust Global Grants Scam",
        "title": "Guaranteed International Education Fellowship",
        "category": "Philanthropy",
        "description": "Guaranteed scholarship grant of \u20b91,00,000 for all college applicants. Must transfer Rs 2,200 non-refundable registration tax to UPI id before offer letter.",
        "contact_email": "apextrust.fellowship@gmail.com",
        "website": "https://apextrust-grants.click",
        "stipend": "\u20b91,00,000",
        "apply_via": "UPI Transfer",
        "expected": "High Risk",
        "details": {
            "scholarship_amount": "\u20b91,00,000",
            "eligibility_criteria": "No verification",
            "category_criteria": "Advance Fee Fraud"
        }
    },
    {
        "id": 138,
        "opportunity_type": "workshop",
        "company": "CloudMatrix Systems",
        "title": "Building Production Kubernetes & eBPF Telemetry",
        "category": "Cloud Architecture",
        "description": "Interactive 3-hour masterclass with live terminal sandboxes. Instructor is a certified Kubernetes administrator. Free attendance.",
        "contact_email": "workshops@cloudmatrix.dev",
        "website": "https://cloudmatrix.dev",
        "stipend": "Free",
        "apply_via": "https://cloudmatrix.dev/workshops/ebpf",
        "expected": "Likely Genuine",
        "details": {
            "duration": "3 Hours",
            "speaker": "Aravind Nair (Lead SRE)",
            "free_or_paid": "Free",
            "certificate": "Yes (Attendance)"
        }
    },
    {
        "id": 139,
        "opportunity_type": "workshop",
        "company": "ApexBytes Technologies",
        "title": "Modern Go Microservices & Concurrent Systems",
        "category": "Software Engineering",
        "description": "Hands-on coding workshop on goroutines, channels, and zero-allocation JSON parsers. Code repository shared with all registrants.",
        "contact_email": "academy@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "Free",
        "apply_via": "https://apexbytes.io/workshops/go-systems",
        "expected": "Likely Genuine",
        "details": {
            "duration": "4 Hours",
            "speaker": "Vikram Seth (Principal Architect)",
            "free_or_paid": "Free",
            "certificate": "Yes"
        }
    },
    {
        "id": 140,
        "opportunity_type": "workshop",
        "company": "TensorWorks AI",
        "title": "Fine-Tuning Open Source LLMs on Custom Datasets",
        "category": "Artificial Intelligence",
        "description": "Learn LoRA and QLoRA quantization, dataset curation, and evaluation techniques using PyTorch and HuggingFace. Free Google Colab notebooks provided.",
        "contact_email": "workshops@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "Free",
        "apply_via": "https://tensorworks.ai/workshops/llm-finetuning",
        "expected": "Likely Genuine",
        "details": {
            "duration": "3.5 Hours",
            "speaker": "Dr. Meera Iyer (AI Researcher)",
            "free_or_paid": "Free",
            "certificate": "Yes"
        }
    },
    {
        "id": 141,
        "opportunity_type": "workshop",
        "company": "AlphaCode Labs",
        "title": "Web Application Penetration Testing & OWASP Top 10",
        "category": "Cybersecurity",
        "description": "Live vulnerability demonstration exploiting SQL injection, SSRF, and broken access controls in safe lab targets. Free webinar.",
        "contact_email": "webinars@alphacodelabs.com",
        "website": "https://alphacodelabs.com",
        "stipend": "Free",
        "apply_via": "https://alphacodelabs.com/webinars/owasp",
        "expected": "Likely Genuine",
        "details": {
            "duration": "2.5 Hours",
            "speaker": "Karan Malhotra (OSCP)",
            "free_or_paid": "Free",
            "certificate": "Yes"
        }
    },
    {
        "id": 142,
        "opportunity_type": "workshop",
        "company": "NovaCraft Media",
        "title": "Design Systems at Scale with Figma Variables",
        "category": "Product Design",
        "description": "Build multi-brand design token hierarchies, dark theme variables, and component variants. Live interactive design clinic.",
        "contact_email": "academy@novacraft.studio",
        "website": "https://novacraft.studio",
        "stipend": "Free",
        "apply_via": "https://novacraft.studio/workshops/design-tokens",
        "expected": "Likely Genuine",
        "details": {
            "duration": "2 Hours",
            "speaker": "Priya Nambiar (Design Lead)",
            "free_or_paid": "Free",
            "certificate": "Yes"
        }
    },
    {
        "id": 143,
        "opportunity_type": "workshop",
        "company": "GrowthHacker Academy",
        "title": "1-Day Digital Marketing Bootcamp",
        "category": "Marketing",
        "description": "Learn SEO and paid ads strategy. Nominal Rs 299 material kit fee. Organizers aggressively promote premium 6-month diploma.",
        "contact_email": "growthhacker.bootcamp@gmail.com",
        "website": "https://growthhacker-academy.in",
        "stipend": "\u20b9299 Fee",
        "apply_via": "Website",
        "expected": "Needs Caution",
        "details": {
            "duration": "6 Hours",
            "speaker": "Guest Marketer",
            "free_or_paid": "Paid (\u20b9299)",
            "certificate": "Digital Badge"
        }
    },
    {
        "id": 144,
        "opportunity_type": "workshop",
        "company": "CodeSprint Community",
        "title": "Flutter Cross-Platform Crash Course",
        "category": "Mobile Dev",
        "description": "Weekend crash course on Flutter state management. Free session on YouTube Live with optional Rs 199 verified certificate.",
        "contact_email": "codesprint.live@gmail.com",
        "website": "https://codesprint-live.co",
        "stipend": "Free / \u20b9199 Certificate",
        "apply_via": "YouTube",
        "expected": "Needs Caution",
        "details": {
            "duration": "4 Hours",
            "speaker": "Community Contributor",
            "free_or_paid": "Freemium",
            "certificate": "Optional Paid"
        }
    },
    {
        "id": 145,
        "opportunity_type": "workshop",
        "company": "Fake-Google-Developer-Workshops",
        "title": "Official Google AI Certification Bootcamp",
        "category": "AI & Cloud",
        "description": "Fake Google Developer branding on google-workshops-direct.site. Demands Rs 1,999 for 'mandatory Google Cloud exam voucher'. Telegram coordinator.",
        "contact_email": "google.cloud.bootcamp@gmail.com",
        "website": "https://google-workshops-direct.site",
        "stipend": "\u20b91,999 Fee",
        "apply_via": "Telegram @google_bootcamp_coord",
        "expected": "High Risk",
        "details": {
            "duration": "2 Days",
            "speaker": "Impersonator",
            "free_or_paid": "Paid (\u20b91,999)",
            "certificate": "Fake Google Certificate"
        }
    },
    {
        "id": 146,
        "opportunity_type": "workshop",
        "company": "AutoSub Subscription Trap",
        "title": "Free Full Stack Web Development Webinar",
        "category": "Web Dev",
        "description": "Free webinar requiring credit card verification for entry. Silently auto-bills student credit card Rs 4,999 monthly recurring fee after 3 days.",
        "contact_email": "webinar.access@gmail.com",
        "website": "https://webinar-free-stream.top",
        "stipend": "Free*",
        "apply_via": "Credit Card Form",
        "expected": "High Risk",
        "details": {
            "duration": "1 Hour",
            "speaker": "Automated Bot",
            "free_or_paid": "Hidden Subscription Trap",
            "certificate": "None"
        }
    },
    {
        "id": 147,
        "opportunity_type": "workshop",
        "company": "GuaranteedJob Placement Workshop",
        "title": "1-Day Direct Job Offer Letter Workshop",
        "category": "Career",
        "description": "Attend 2-hour career session and receive guaranteed \u20b96 LPA software engineer appointment letter on spot. Pay Rs 2,500 seat reservation fee via UPI.",
        "contact_email": "placement.workshop@gmail.com",
        "website": "https://direct-offer-workshop.xyz",
        "stipend": "\u20b92,500 Fee",
        "apply_via": "UPI Transfer",
        "expected": "High Risk",
        "details": {
            "duration": "2 Hours",
            "speaker": "Recruiter",
            "free_or_paid": "Paid (\u20b92,500)",
            "certificate": "Fake Job Letter"
        }
    },
    {
        "id": 148,
        "opportunity_type": "mentorship",
        "company": "ApexBytes Technologies",
        "title": "1-on-1 Engineering Resume & System Design Mentoring",
        "category": "Career Guidance",
        "description": "Verified Senior Staff Engineers provide free 45-minute 1-on-1 portfolio reviews, mock coding critiques, and career roadmapping. Zero fees.",
        "contact_email": "mentorship@apexbytes.io",
        "website": "https://apexbytes.io",
        "stipend": "Free",
        "apply_via": "https://apexbytes.io/mentorship",
        "expected": "Likely Genuine",
        "details": {
            "domain": "Systems & Cloud",
            "slots": "20 per month",
            "free_or_paid": "Free",
            "mentor_experience": "7+ years"
        }
    },
    {
        "id": 149,
        "opportunity_type": "course",
        "company": "TensorWorks AI Academy",
        "title": "Foundational Deep Learning & Neural Architectures",
        "category": "Machine Learning",
        "description": "Comprehensive 8-week certification course covering CNNs, Transformers, and optimization. Real coding assignments with automated test grading. Free.",
        "contact_email": "academy@tensorworks.ai",
        "website": "https://tensorworks.ai",
        "stipend": "Free",
        "apply_via": "https://tensorworks.ai/courses/deep-learning",
        "expected": "Likely Genuine",
        "details": {
            "provider": "TensorWorks AI",
            "duration": "8 Weeks",
            "free_or_paid": "Free",
            "certificate_validity": "Lifetime Verified"
        }
    },
    {
        "id": 150,
        "opportunity_type": "course",
        "company": "DirectPlacement Courses Scam",
        "title": "Guaranteed 100% Placement Software Engineering Diploma",
        "category": "Career Courses",
        "description": "Pay Rs 14,999 advance security deposit for 2-week video course with guaranteed \u20b98 LPA MNC placement. WhatsApp voice recruiter only.",
        "contact_email": "guaranteed.jobs.courses@gmail.com",
        "website": "https://guaranteed-placement-courses.xyz",
        "stipend": "\u20b914,999 Fee",
        "apply_via": "WhatsApp only",
        "expected": "High Risk",
        "details": {
            "provider": "Fake Academy",
            "duration": "2 Weeks",
            "free_or_paid": "Paid (\u20b914,999)",
            "certificate_validity": "Fraudulent"
        }
    }
]


def run_evaluation():
    """Runs evaluation benchmark on 150 ground-truth labelled cases."""
    print("======================================================================")
    print("  RISK ENGINE EVALUATION REPORT (150 LABELLED BENCHMARK OPPORTUNITIES)")
    print("======================================================================")

    classes = ["Likely Genuine", "Needs Caution", "High Risk"]
    confusion_matrix = {c_true: {c_pred: 0 for c_pred in classes} for c_true in classes}

    correct_predictions = 0
    total_samples = len(BENCHMARK_DATASET)
    mismatches = []

    for item in BENCHMARK_DATASET:
        opp_type = item.get("opportunity_type") or item.get("type") or "internship"
        eval_result = RiskEngine.evaluate(
            title=item["title"],
            company=item["company"],
            category=item.get("category", "Other"),
            description=item["description"],
            contact_email=item.get("contact_email", ""),
            website=item.get("website", ""),
            stipend=item.get("stipend", ""),
            apply_via=item.get("apply_via", ""),
            check_whois=False,
            opportunity_type=opp_type,
            details=item.get("details", {})
        )

        pred_label = eval_result["risk_label"]
        true_label = item["expected"]

        confusion_matrix[true_label][pred_label] += 1

        if pred_label == true_label:
            correct_predictions += 1
        else:
            mismatches.append({
                "id": item["id"],
                "type": opp_type,
                "company": item["company"],
                "title": item["title"],
                "expected": true_label,
                "predicted": pred_label,
                "score": eval_result["risk_score"],
                "reasons": eval_result["reasons"]
            })

    accuracy = (correct_predictions / total_samples) * 100

    print(f"\nTotal Samples: {total_samples}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Overall Accuracy: {accuracy:.2f}%\n")

    # Print Confusion Matrix
    print("CONFUSION MATRIX:")
    print("-----------------------------------------------------------------------")
    print(f"{'True \\ Pred':<18} | {'Likely Genuine':<16} | {'Needs Caution':<16} | {'High Risk':<16}")
    print("-----------------------------------------------------------------------")
    for c_true in classes:
        row_str = f"{c_true:<18} | "
        for c_pred in classes:
            row_str += f"{confusion_matrix[c_true][c_pred]:<16} | "
        print(row_str[:-2])
    print("-----------------------------------------------------------------------\n")

    # Calculate Precision, Recall, F1 for each class
    print("PER-CLASS CLASSIFICATION METRICS:")
    print("--------------------------------------------------------------------------")
    print(f"{'Class':<18} | {'Precision':<12} | {'Recall':<12} | {'F1-Score':<12} | {'Support':<8}")
    print("--------------------------------------------------------------------------")

    precisions = []
    recalls = []
    f1_scores = []

    for c in classes:
        tp = confusion_matrix[c][c]
        fp = sum(confusion_matrix[other][c] for other in classes if other != c)
        fn = sum(confusion_matrix[c][other] for other in classes if other != c)
        support = sum(confusion_matrix[c][other] for other in classes)

        precision = (tp / (tp + fp)) * 100 if (tp + fp) > 0 else 0.0
        recall = (tp / (tp + fn)) * 100 if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        precisions.append(precision)
        recalls.append(recall)
        f1_scores.append(f1)

        print(f"{c:<18} | {precision:>10.2f}% | {recall:>10.2f}% | {f1:>10.2f}% | {support:>8}")

    print("--------------------------------------------------------------------------")
    macro_p = sum(precisions) / len(precisions)
    macro_r = sum(recalls) / len(recalls)
    macro_f1 = sum(f1_scores) / len(f1_scores)
    print(f"{'Macro Average':<18} | {macro_p:>10.2f}% | {macro_r:>10.2f}% | {macro_f1:>10.2f}% | {total_samples:>8}")
    print("==========================================================================\n")

    if mismatches:
        print(f"[!] {len(mismatches)} MISCLASSIFICATIONS DETECTED:")
        for m in mismatches:
            print(f"  - Item #{m['id']} [{m['type']}] '{m['company']} - {m['title']}': Expected '{m['expected']}', got '{m['predicted']}' (Score: {m['score']})")
    else:
        print("All 150 benchmark test cases classified correctly with 100.00% Accuracy!\n")

    return {
        "total_samples": total_samples,
        "correct_predictions": correct_predictions,
        "accuracy": accuracy,
        "macro_precision": macro_p,
        "macro_recall": macro_r,
        "macro_f1": macro_f1
    }


if __name__ == "__main__":
    run_evaluation()
