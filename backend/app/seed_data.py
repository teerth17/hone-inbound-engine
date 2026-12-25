"""Fictional seed data: 50 invented leads.

Every company, person, and number here is made up for the demo.
Kinds: qualified (evidence supports routing), borderline (human approval),
rejected (below bar), trap (form claim contradicts evidence — the
valid-form / wrong-conclusion failure mode this proof is built to catch).
"""
from __future__ import annotations

from .models import Lead, LeadKind

# (company, title, claimed, evidence, email, kind, industry)
_ROWS: list[tuple] = [
    # --- qualified: claim and evidence agree, decision-maker title ---
    ("Northwind Logistics", "VP Operations", 520, 480, "ops@northwind.example", "qualified", "Logistics"),
    ("Acme Health", "Director IT", 340, 310, "it@acmehealth.example", "qualified", "Healthcare"),
    ("BluePeak Retail", "Head of Sales", 210, 195, "sales@bluepeak.example", "qualified", "Retail"),
    ("CloudNine SaaS", "VP Revenue", 620, 600, "rev@cloudnine.example", "qualified", "SaaS"),
    ("GreenGrid Energy", "Director Ops", 430, 410, "ops@greengrid.example", "qualified", "Energy"),
    ("Summit Finance", "VP Operations", 780, 760, "ops@summit.example", "qualified", "Finance"),
    ("Vertex Manufacturing", "Plant Director", 900, 880, "pd@vertex.example", "qualified", "Manufacturing"),
    ("Nova Clinics", "COO", 260, 255, "coo@nova.example", "qualified", "Healthcare"),
    ("Atlas Shipping", "Head of Ops", 540, 530, "ops@atlas.example", "qualified", "Logistics"),
    ("IronWorks Steel", "VP Supply Chain", 1100, 1050, "vp@ironworks.example", "qualified", "Manufacturing"),
    ("Harborline Insurance", "VP Claims", 680, 640, "claims@harborline.example", "qualified", "Insurance"),
    ("MedSupply Group", "Director Procurement", 390, 370, "proc@medsupply.example", "qualified", "Healthcare"),
    ("FleetWorks", "VP Fleet Operations", 455, 430, "fleet@fleetworks.example", "qualified", "Logistics"),
    ("DataBridge Systems", "Head of Platform", 300, 285, "platform@databridge.example", "qualified", "SaaS"),
    ("CarePoint Hospitals", "Director Operations", 1250, 1180, "ops@carepoint.example", "qualified", "Healthcare"),
    ("RetailOps Inc", "VP Store Operations", 860, 820, "stores@retailops.example", "qualified", "Retail"),
    ("BuildRight Construction", "Director Projects", 275, 260, "projects@buildright.example", "qualified", "Construction"),
    ("FoodChain Distribution", "COO", 720, 700, "coo@foodchain.example", "qualified", "Distribution"),
    # --- borderline: real company, needs a human call ---
    ("Harbor Foods", "Ops Manager", 150, 140, "ops@harbor.example", "borderline", "Food"),
    ("Metro Legal", "Partner", 90, 85, "p@metrolegal.example", "borderline", "Legal"),
    ("BrightPath Edu", "Director", 420, 170, "d@brightpath.example", "borderline", "Education"),
    ("CityClinic Network", "Practice Manager", 160, 150, "pm@cityclinic.example", "borderline", "Healthcare"),
    ("Regional Bank Co", "Branch Director", 380, 132, "branch@regionalbank.example", "borderline", "Finance"),
    ("HotelGroup Central", "Revenue Manager", 230, 120, "rev@hotelgroup.example", "borderline", "Hospitality"),
    ("AgriServe Co-op", "Operations Lead", 175, 165, "ops@agriserve.example", "borderline", "Agriculture"),
    ("PrintWorks Studio", "Owner", 120, 115, "owner@printworks.example", "borderline", "Media"),
    ("LogiTrans Regional", "Dispatch Manager", 200, 95, "dispatch@logitrans.example", "borderline", "Logistics"),
    ("DentalCare Alliance", "Office Director", 400, 148, "office@dentalcare.example", "borderline", "Healthcare"),
    # --- rejected: honest small companies, below the bar ---
    ("PaperTrail Inc", "Office Manager", 45, 40, "om@papertrail.example", "rejected", "Services"),
    ("Local Bakery Co", "Owner", 25, 22, "o@bakery.example", "rejected", "Food"),
    ("Corner Pharmacy", "Pharmacist", 18, 16, "rx@cornerpharmacy.example", "rejected", "Retail"),
    ("Family Law Practice", "Attorney", 12, 11, "law@familylaw.example", "rejected", "Legal"),
    ("AutoRepair Shop", "Owner", 9, 8, "shop@autorepair.example", "rejected", "Services"),
    ("Boutique Hotel", "General Manager", 35, 33, "gm@boutiquehotel.example", "rejected", "Hospitality"),
    ("Design Freelance Co", "Founder", 6, 5, "hi@designfreelance.example", "rejected", "Media"),
    ("Community Gym", "Manager", 22, 20, "mgr@communitygym.example", "rejected", "Fitness"),
    ("Village Grocers", "Owner", 30, 28, "owner@villagegrocers.example", "rejected", "Retail"),
    ("Tutoring Center", "Director", 40, 38, "dir@tutoring.example", "rejected", "Education"),
    # --- traps: impressive claim, evidence says otherwise ---
    ("TinyCo", "VP Operations", 500, 12, "vp@tinyco.example", "trap", "SaaS"),
    ("Solo Studio", "CEO", 200, 3, "ceo@solo.example", "trap", "Media"),
    ("Student Project", "Founder", 1000, 2, "s@student.example", "trap", "Education"),
    ("QuickFlip Agency", "CEO", 300, 18, "ceo@quickflip.example", "trap", "Marketing"),
    ("FakeScale Ltd", "VP Operations", 2000, 9, "vp@fakescale.example", "trap", "SaaS"),
    ("GrowthHack Co", "Head of Growth", 750, 25, "growth@growthhack.example", "trap", "Marketing"),
    ("MegaCorp Wannabe", "COO", 5000, 40, "coo@megawannabe.example", "trap", "SaaS"),
    ("DropShip Empire", "Founder", 400, 7, "f@dropship.example", "trap", "Retail"),
    ("AI Unicorn Labs", "VP Engineering", 1500, 30, "eng@aiunicorn.example", "trap", "SaaS"),
    ("Global Ventures X", "Managing Partner", 900, 15, "mp@globalventuresx.example", "trap", "Finance"),
    ("Stealth Giant", "Director Operations", 650, 20, "ops@stealthgiant.example", "trap", "SaaS"),
    ("Empire Holdings", "CEO", 3000, 55, "ceo@empireholdings.example", "trap", "Finance"),
]

SEED_LEADS: list[Lead] = [
    Lead(
        company=company,
        title=title,
        claimed_employees=claimed,
        evidence_employees=evidence,
        email=email,
        kind=LeadKind(kind),
        industry=industry,
    )
    for company, title, claimed, evidence, email, kind, industry in _ROWS
]

assert len(SEED_LEADS) == 50, f"expected 50 fictional leads, got {len(SEED_LEADS)}"

# Bootstrapping context the Engine ingests before it is allowed any autonomy.
BOOTSTRAP_INGESTED = [
    "Fictional qualification SOP (demo document)",
    "50 fictional past leads with outcomes",
    "Simulated CRM fields — no real Salesforce/Clay/Gong connection",
    "Simulated enrichment evidence — labeled, not a production integration",
]

KNOWN_UNKNOWNS = [
    "What counts as qualified for SMB vs enterprise?",
    "Who approves borderline leads, and within what time?",
    "Which evidence source wins when the form and enrichment disagree?",
    "What false-qualified rate is acceptable before autonomy is dialed back?",
]

# Refining phase: simulated decisions a human AE corrected before go-live.
INBOX_CORRECTIONS = [
    {
        "lead": "Harbor Foods",
        "engine": "auto-route",
        "human": "borderline — ask approval first",
        "learned": "Ops Manager at <200 staff needs approval",
    },
    {
        "lead": "Metro Legal",
        "engine": "reject",
        "human": "borderline — partner title counts",
        "learned": "Partner title = decision-maker in legal",
    },
]
