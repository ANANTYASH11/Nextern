"use client";

import TeamLanyardRail from "@/components/ui/team-lanyard-rail";
import type { LanyardMember } from "@/components/ui/team-lanyard-rail";
import { ShieldCheck, Sparkles, ArrowRight } from "lucide-react";

export const LANYARD_DEMO_TEAM: LanyardMember[] = [
  {
    id: "aris",
    name: "Dr. Aris Thorne",
    role: "Chief Trust & Safety Officer",
    team: "RealCheck · Forensic Intel",
    tone: 1,
    image: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=400",
    bio: "Former cybercrime investigator. Leads the autonomous heuristics risk engine and enterprise scam forensics.",
    tags: ["Threat Intel", "OSINT", "Since 2021"],
    links: [{ label: "Email", href: "mailto:safety@internshipcheck.org" }, { label: "Verified Key", href: "#" }],
  },
  {
    id: "elena",
    name: "Elena Rostova",
    role: "Lead Security Architect",
    team: "RealCheck · Verification",
    tone: 2,
    image: "https://images.unsplash.com/photo-1580489944761-15a19d654956?auto=format&fit=crop&q=80&w=400",
    bio: "Architect of the Zero-Trust recruiter verification pipeline and real-time telemetry analysis.",
    tags: ["Zero-Trust", "Cryptography", "Since 2020"],
    links: [{ label: "Email", href: "mailto:elena@internshipcheck.org" }, { label: "PGP Key", href: "#" }],
  },
  {
    id: "marcus",
    name: "Marcus Chen",
    role: "AI Risk Models Lead",
    team: "RealCheck · Machine Learning",
    tone: 3,
    image: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&q=80&w=400",
    bio: "Trains transformer detectors identifying phantom job offers, spoofed domains, and fee-solicitation scams.",
    tags: ["LLM Forensics", "NLP", "Since 2022"],
    links: [{ label: "Email", href: "mailto:marcus@internshipcheck.org" }, { label: "Research", href: "#" }],
  },
  {
    id: "sarah",
    name: "Sarah Jenkins",
    role: "Student Rights Advocate",
    team: "RealCheck · Legal & Policy",
    tone: 4,
    image: "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&q=80&w=400",
    bio: "Liaises with university career offices and state labor departments to take down deceptive internship operations.",
    tags: ["Advocacy", "Compliance", "Since 2021"],
    links: [{ label: "Email", href: "mailto:sarah@internshipcheck.org" }, { label: "Reports", href: "#" }],
  },
  {
    id: "david",
    name: "David Kim",
    role: "Platform Operations Lead",
    team: "RealCheck · Infrastructure",
    tone: 5,
    image: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&q=80&w=400",
    bio: "Maintains 99.99% uptime for the real-time Scam Alert feed and instant verification API gateway.",
    tags: ["FastAPI", "High Availability", "Since 2021"],
    links: [{ label: "Email", href: "mailto:david@internshipcheck.org" }, { label: "Status", href: "#" }],
  },
  {
    id: "priya",
    name: "Priya Patel",
    role: "Senior Cyber Threat Analyst",
    team: "RealCheck · Counter-Fraud",
    tone: 1,
    image: "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=400",
    bio: "Tracks telegram impersonation syndicates and intercepts upfront fee scams targeting college students.",
    tags: ["Counter-Fraud", "Malware", "Since 2023"],
    links: [{ label: "Email", href: "mailto:priya@internshipcheck.org" }, { label: "Advisories", href: "#" }],
  },
  {
    id: "jordan",
    name: "Jordan Hayes",
    role: "Employer Vetting Director",
    team: "RealCheck · Enterprise Trust",
    tone: 2,
    image: "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?auto=format&fit=crop&q=80&w=400",
    bio: "Directly audits and validates legitimate hiring partners before granting the Verified Gold Seal.",
    tags: ["Auditing", "Partnerships", "Since 2022"],
    links: [{ label: "Email", href: "mailto:jordan@internshipcheck.org" }, { label: "Verification", href: "#" }],
  },
  {
    id: "amara",
    name: "Amara Okafor",
    role: "Community Safety Lead",
    team: "RealCheck · Student Support",
    tone: 3,
    image: "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?auto=format&fit=crop&q=80&w=400",
    bio: "Supports students who encountered suspicious recruiters, coordinating urgent takedowns and guidance.",
    tags: ["Assistance", "Community", "Since 2022"],
    links: [{ label: "Email", href: "mailto:amara@internshipcheck.org" }, { label: "Help Desk", href: "#" }],
  },
];

export default function TeamLanyardRailDemo({ autoplay = true }: { autoplay?: boolean }) {
  return (
    <div data-lanyard-demo className="flex min-h-svh w-full items-center justify-center bg-background text-foreground">
      <TeamLanyardRail
        items={LANYARD_DEMO_TEAM}
        eyebrow="Trust & Safety Council · 8 Verified Analysts"
        heading="Human Intelligence Safeguarding Every Opportunity"
        caption="Brush along the rail to meet our security board, pull any badge down for physics swing, or click/Enter to flip for credential verification."
        autoplay={autoplay}
        action={
          <div className="flex flex-wrap items-center justify-center gap-3">
            <button
              type="button"
              className="inline-flex items-center gap-2 rounded-full bg-foreground px-5 py-2.5 text-sm font-medium text-background shadow-sm outline-none transition-[transform,box-shadow] hover:-translate-y-px hover:shadow-md focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background motion-reduce:transition-none"
            >
              <ShieldCheck className="size-4 text-emerald-400" />
              <span>Verify an Employer Credential</span>
              <ArrowRight className="size-3.5" />
            </button>
            <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
              <Sparkles className="size-3 text-amber-400" />
              100% Zero-Trust Human + AI Verification
            </span>
          </div>
        }
      />
    </div>
  );
}
