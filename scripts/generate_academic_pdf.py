import os
import sys
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable,
)

# ----------------------------------------------------------------------
# 1. Custom Numbered Canvas for Running Headers and "Page X of Y" Footer
# ----------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        
        # Suppress running header and footer on Page 1 (Cover / Title)
        if self._pageNumber > 1:
            # Header
            self.setFont("Helvetica", 8)
            self.setFillColor(HexColor("#64748B"))
            self.drawString(54, letter[1] - 36, "AniResQ: A Community-Driven Animal Rescue & Adoption Network")
            self.drawRightString(letter[0] - 54, letter[1] - 36, "Academic Architecture & Algorithmic Defense")
            
            self.setStrokeColor(HexColor("#CBD5E1"))
            self.setLineWidth(0.6)
            self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)

            # Footer
            self.line(54, 45, letter[0] - 54, 45)
            self.setFont("Helvetica", 8)
            self.setFillColor(HexColor("#64748B"))
            self.drawString(54, 32, "Confidential & Academic Reference | Faculty Evaluation Guide")
            page_text = f"Page {self._pageNumber} of {total_pages}"
            self.drawRightString(letter[0] - 54, 32, page_text)

        self.restoreState()


# ----------------------------------------------------------------------
# 2. Main PDF Generation Logic
# ----------------------------------------------------------------------
def build_pdf(filename="AniResQ_Academic_Comprehensive_Report.pdf"):
    # Page Setup
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )
    
    # Color Palette Definitions
    c_primary = HexColor("#1E3A8A")    # Deep Academic Navy
    c_secondary = HexColor("#0284C7")  # Tech Blue
    c_dark = HexColor("#0F172A")       # Slate 900
    c_body = HexColor("#1E293B")       # Slate 800
    c_muted = HexColor("#64748B")      # Slate 500
    c_bg_light = HexColor("#F8FAFC")   # Light Background
    c_border = HexColor("#E2E8F0")     # Light Border
    c_accent = HexColor("#DC2626")     # Alert Crimson
    c_green = HexColor("#16A34A")      # Success Green

    # Styles Setup
    styles = getSampleStyleSheet()
    
    # Custom Typographical Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        textColor=c_primary,
        spaceAfter=6,
    )
    
    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=13,
        leading=17,
        textColor=c_secondary,
        spaceAfter=12,
    )
    
    h1_style = ParagraphStyle(
        "SectionHeading1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=19,
        textColor=c_primary,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "SectionHeading2",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15.5,
        textColor=c_secondary,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    h3_style = ParagraphStyle(
        "SectionHeading3",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=c_dark,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13.5,
        textColor=c_body,
        spaceAfter=6,
    )

    bullet_style = ParagraphStyle(
        "BulletItem",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=c_body,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=3,
    )

    table_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        textColor=c_body,
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=12,
        textColor=colors.white,
    )

    callout_style = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8.5,
        leading=12.5,
        textColor=HexColor("#1E293B"),
    )

    meta_label_style = ParagraphStyle(
        "MetaLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=c_primary,
    )

    meta_val_style = ParagraphStyle(
        "MetaVal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=c_dark,
    )

    story = []

    # ------------------------------------------------------------------
    # COVER / HEADER BANNER
    # ------------------------------------------------------------------
    story.append(Paragraph("AniResQ — Comprehensive System Architecture & Algorithmic Defense", title_style))
    story.append(Paragraph("A Formal Academic & Engineering Exposition: Models, Algorithms, Telemetry, and Workflows", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=c_primary, spaceBefore=4, spaceAfter=10))

    # Meta Information Box (Team, Guide, Review)
    meta_table_data = [
        [
            Paragraph("<b>Project Title:</b>", meta_label_style),
            Paragraph("AniResQ (Animal Rescue & Adoption Network)", meta_val_style),
            Paragraph("<b>Academic Guide:</b>", meta_label_style),
            Paragraph("Mrs. Sujitha", meta_val_style),
        ],
        [
            Paragraph("<b>Team Members:</b>", meta_label_style),
            Paragraph("Vigneshwar M (99240040338)<br/>Judson Pushparaj C (99240040056)", meta_val_style),
            Paragraph("<b>Co-Authors:</b>", meta_label_style),
            Paragraph("Venu Madhav S (99240041284)<br/>Karthikraja K (99240040071)", meta_val_style),
        ],
        [
            Paragraph("<b>Review Milestone:</b>", meta_label_style),
            Paragraph("Review-II / Production Defense", meta_val_style),
            Paragraph("<b>Authoritative Stack:</b>", meta_label_style),
            Paragraph("FastAPI, PostgreSQL (Supabase), React 18, Redis", meta_val_style),
        ],
    ]
    meta_table = Table(meta_table_data, colWidths=[90, 160, 90, 164])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_bg_light),
        ('BOX', (0, 0), (-1, -1), 0.75, c_border),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, c_border),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # ------------------------------------------------------------------
    # SECTION 1: EXECUTIVE COLLOQUIUM & SYSTEM ABSTRACT
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Executive Colloquium & System Abstract", h1_style))
    story.append(Paragraph(
        "<b>AniResQ</b> (derived from <i>Animal</i> + <i>Rescue</i> + <i>Queue/Network</i>) is an enterprise-grade, "
        "community-driven digital ecosystem engineered to unify animal distress reporting, shelter intake, "
        "volunteer dispatching, veterinary medical documentation, and domestic pet adoption into a single verifiable platform.",
        body_style
    ))
    story.append(Paragraph(
        "<b>The Problem Space:</b> In contemporary municipal environments, stray and injured animal welfare is severely hindered by "
        "extreme <i>information fragmentation</i>. Citizen alerts are broadcast across unmoderated social media (WhatsApp, Facebook groups, "
        "and informal phone calls). Consequently, incidents suffer from:",
        body_style
    ))
    story.append(Paragraph("• <b>Zero Spatial Accountability:</b> Exact geolocation coordinates are rarely recorded, leading to prolonged search delays.", bullet_style))
    story.append(Paragraph("• <b>Bystander Apathy & Duplicate Efforts:</b> Multiple volunteers arrive for the same animal, while critical cases elsewhere remain unattended.", bullet_style))
    story.append(Paragraph("• <b>Broken Lifecycle Continuity:</b> Rescued animals are not programmatically tracked from roadside extraction to medical quarantine, foster care, and ultimate adoption.", bullet_style))
    story.append(Paragraph(
        "<b>The AniResQ Solution:</b> AniResQ replaces informal communication channels with a <b>state-machine-driven, "
        "cryptographically authenticated, and geospatially indexed transactional platform</b> guaranteeing verifiable responder ownership and unbroken continuity of care.",
        body_style
    ))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 2: THEORETICAL MODELS & SYSTEM ARCHITECTURE
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Theoretical Models & Architectural Foundations", h1_style))
    
    story.append(Paragraph("2.1 Monorepo & Tiered Software Architecture", h2_style))
    story.append(Paragraph(
        "AniResQ is architected as an industry-standard <b>Turborepo monorepo</b> managed with <b>pnpm workspaces</b>. "
        "This enforces modular separation between presentation, application logic, and shared domain validation:",
        body_style
    ))
    story.append(Paragraph("• <b>Presentation Layer (apps/web):</b> Single Page Application built on React 18, Vite, Radix UI headless components, Tailwind CSS, TanStack React Query v5 (asynchronous server caching), Zustand (client state), and Leaflet (interactive cartography).", bullet_style))
    story.append(Paragraph("• <b>Application / REST Gateway (apps/api):</b> Asynchronous microservice powered by Python 3.10+, FastAPI, Starlette ASGI, and Pydantic v2 data serialization.", bullet_style))
    story.append(Paragraph("• <b>Domain Contract & Validation (packages/shared-types & packages/validation):</b> Centralized TypeScript interfaces and runtime Zod validation schemas ensuring zero contract drift between frontend forms and backend models.", bullet_style))
    story.append(Paragraph("• <b>Persistence & Identity Layer (Supabase / PostgreSQL 15):</b> Relational database with Row Level Security (RLS), custom PL/pgSQL triggers, cascading foreign keys, and GoTrue cryptographic authentication.", bullet_style))

    story.append(Paragraph("2.2 Role-Based Access Control (RBAC) Lattice", h2_style))
    story.append(Paragraph(
        "User authorization is formalized as a 6-tuple Role Hierarchy: "
        "<b>R = { CITIZEN, VOLUNTEER, NGO, SHELTER, VET, ADMIN }</b>, structured in an asymmetric privilege lattice:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>CITIZEN &sub; { VOLUNTEER, VET } &sub; { NGO, SHELTER } &sub; ADMIN</b>",
        body_style
    ))
    story.append(Paragraph(
        "<b>Dual-Boundary Enforcement Model:</b> Permissions are protected at both the API routing layer and the database kernel:",
        body_style
    ))
    story.append(Paragraph("1. <b>Database Boundary:</b> The trigger <code>handle_new_user()</code> intercepts signup metadata and strictly enforces <code>role = 'CITIZEN'</code>, completely neutralizing client-side privilege escalation. The trigger <code>protect_user_fields_update()</code> prevents modification of roles, user IDs, or emails unless executed by an authenticated administrator or backend <code>service_role</code>.", bullet_style))
    story.append(Paragraph("2. <b>Application Boundary:</b> FastAPI security dependencies (<code>get_current_user</code>, <code>require_roles</code>) enforce declarative route-level authentication barriers.", bullet_style))

    story.append(Paragraph("2.3 Cryptographic Authentication Model (JWT & JWKS)", h2_style))
    story.append(Paragraph(
        "User authentication uses GoTrue Bearer JSON Web Tokens (JWT). Rather than initiating slow external network calls for every request, "
        "AniResQ implements <b>local cryptographic verification</b>:",
        body_style
    ))
    story.append(Paragraph("• <b>HMAC-SHA256 (HS256):</b> Verified against <code>SUPABASE_JWT_SECRET</code> with an enforced 10-second clock-skew allowance.", bullet_style))
    story.append(Paragraph("• <b>Asymmetric RS256/ES256 Verification:</b> Connects to the Supabase JSON Web Key Set (JWKS) endpoint with an in-memory key cache.", bullet_style))
    story.append(Paragraph("• <b>In-Memory Claims Cache:</b> Verified profiles are cached for &tau; = 60s in an LRU dictionary with explicit event-driven invalidation hooks on role mutations.", bullet_style))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 3: MATHEMATICAL FORMULATIONS & ALGORITHMS USED
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Mathematical Formulations & Algorithms Used", h1_style))

    # 3.1 Haversine
    story.append(Paragraph("3.1 Geospatial Dispatch: Spherical Haversine Geodesic Distance Formula", h2_style))
    story.append(Paragraph(
        "When an emergency SOS is reported or an emergency clinic search is initiated at coordinates (&phi;<sub>1</sub>, &lambda;<sub>1</sub>), the system calculates "
        "great-circle geodesic distances across candidate responders or veterinary clinics (&phi;<sub>2</sub>, &lambda;<sub>2</sub>) on the WGS 84 spherical Earth (R = 6371 km). "
        "Planar Euclidean approximations (&radic;(&Delta;x<sup>2</sup> + &Delta;y<sup>2</sup>)) are avoided due to severe high-latitude distortion.",
        body_style
    ))
    
    # Formula Box
    haversine_box = [
        [Paragraph(
            "<b>Haversine / Spherical Law of Cosines Formulation:</b><br/>"
            "&Delta;&sigma; = arccos( min( 1.0, max( -1.0, sin(&phi;<sub>1</sub>)sin(&phi;<sub>2</sub>) + cos(&phi;<sub>1</sub>)cos(&phi;<sub>2</sub>)cos(&lambda;<sub>2</sub> - &lambda;<sub>1</sub>) ) ) )<br/>"
            "<b>d(x<sub>1</sub>, x<sub>2</sub>) = R &middot; &Delta;&sigma; = 6371 &middot; &Delta;&sigma; &nbsp;[kilometers]</b><br/>"
            "<i>Geofence Condition:</i> d(x<sub>1</sub>, x<sub>2</sub>) &le; min( service_radius_km, maxBroadcastCeilingKm )",
            callout_style
        )]
    ]
    t_hav = Table(haversine_box, colWidths=[504])
    t_hav.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), HexColor("#F1F5F9")),
        ('BOX', (0,0), (-1,-1), 1, c_secondary),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_hav)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "<b>Spatial Indexing & Clinic Sorting:</b> Implemented in PostgreSQL via <code>get_nearby_responders</code> for volunteer alerts, and dynamically evaluated in <code>/api/appointments/vets</code> to rank closest clinics for emergency animal transport.",
        body_style
    ))

    # 3.2 Sliding Window Rate Limiting
    story.append(Paragraph("3.2 Traffic Shaping: Distributed Sliding-Window Rate Limiting Algorithm", h2_style))
    story.append(Paragraph(
        "To prevent denial-of-service attacks, brute force, and report flooding, AniResQ implements an "
        "<b>Atomic Sliding Window Rate Limiter</b> using a Redis Sorted Set (ZSET) with Lua scripting.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Algorithm Execution:</b> Let W be the sliding window duration in seconds, L be the limit, and t be current epoch time.<br/>"
        "1. Remove expired timestamps: <code>ZREMRANGEBYSCORE key 0 (t - W)</code><br/>"
        "2. Query active cardinality: <code>C = ZCARD key</code><br/>"
        "3. If C &lt; L: Add request <code>ZADD key t (t:nonce)</code> and set TTL &rarr; <b>ALLOW</b>.<br/>"
        "4. If C &ge; L: Fetch score of oldest active request t<sub>oldest</sub> and compute dynamic retry: "
        "<code>&Delta;t<sub>retry</sub> = max(1, ceil(W - (t - t<sub>oldest</sub>)))</code> &rarr; <b>HTTP 429 REJECT</b>.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Resilience & Failover:</b> Sensitive operations (surrender, intake, deletion) employ a <i>Fail-Closed</i> policy with fallback to a local in-memory sliding window deque. "
        "Read endpoints use a <i>Fail-Open</i> policy with audit warnings to prevent system-wide lockouts during Redis maintenance.",
        body_style
    ))

    # 3.3 Differential Spatial Privacy
    story.append(Paragraph("3.3 Differential Spatial Privacy: Coordinate Truncation & Quantization", h2_style))
    story.append(Paragraph(
        "Publicly broadcasting raw GPS coordinates of distressed animals exposes animals to poaching or harassment, and exposes reporting citizens' exact home addresses. "
        "AniResQ implements <b>Spatial Coordinate Truncation</b> on public emergency feeds:",
        body_style
    ))
    story.append(Paragraph(
        "<b>Quantization Formulation:</b> &phi;<sub>pub</sub> = round(&phi;, 2), &nbsp;&lambda;<sub>pub</sub> = round(&lambda;, 2)<br/>"
        "Because 1&deg; of latitude &approx; 111.32 km, rounding to two decimal places introduces an intentional spatial uncertainty of &approx; 1.11 km. "
        "This delivers sufficient neighborhood situational awareness to the public community map while restricting precise coordinates to accredited rescue workers.",
        body_style
    ))

    # 3.4 Finite State Machines
    story.append(Paragraph("3.4 Finite State Machine (FSM) State Transition Algorithms", h2_style))
    story.append(Paragraph(
        "All workflows in AniResQ follow deterministic, non-reversible state transition models guarded by triggers:",
        body_style
    ))
    
    # State Machine Table
    fsm_table_data = [
        [Paragraph("Workflow", table_header_style), Paragraph("States Recognized", table_header_style), Paragraph("Allowed Transitions", table_header_style), Paragraph("Guards & Side Effects", table_header_style)],
        [
            Paragraph("<b>Rescue Operations</b>", table_cell_style),
            Paragraph("PENDING<br/>DISPATCHED<br/>IN_PROGRESS<br/>RESOLVED<br/>CANCELLED", table_cell_style),
            Paragraph("PENDING &rarr; DISPATCHED<br/>DISPATCHED &rarr; IN_PROGRESS<br/>IN_PROGRESS &rarr; RESOLVED<br/>* &rarr; CANCELLED", table_cell_style),
            Paragraph("Only staff/NGOs can assign volunteers. Citizens can only cancel their own pending reports. Automatically appends an immutable timeline record.", table_cell_style),
        ],
        [
            Paragraph("<b>Veterinary Appointments</b>", table_cell_style),
            Paragraph("REQUESTED<br/>CONFIRMED<br/>COMPLETED<br/>CANCELLED", table_cell_style),
            Paragraph("REQUESTED &rarr; CONFIRMED<br/>CONFIRMED &rarr; COMPLETED<br/>* &rarr; CANCELLED", table_cell_style),
            Paragraph("Guarded by partial unique index (uq_vet_active_slot). Completing consultation records diagnosis, prescriptions, and cascades health recovery to animal profile.", table_cell_style),
        ],
        [
            Paragraph("<b>Animal Lifecycle</b>", table_cell_style),
            Paragraph("NOT_READY<br/>AVAILABLE<br/>PENDING<br/>ADOPTED", table_cell_style),
            Paragraph("NOT_READY &rarr; AVAILABLE<br/>AVAILABLE &rarr; PENDING<br/>PENDING &rarr; ADOPTED<br/>PENDING &rarr; AVAILABLE", table_cell_style),
            Paragraph("Surrendered animals begin as NOT_READY (quarantine). Approval of adoption application atomically triggers adoption_status &rarr; ADOPTED.", table_cell_style),
        ],
        [
            Paragraph("<b>Adoption Review</b>", table_cell_style),
            Paragraph("SUBMITTED<br/>UNDER_REVIEW<br/>APPROVED<br/>REJECTED", table_cell_style),
            Paragraph("SUBMITTED &rarr; UNDER_REVIEW<br/>UNDER_REVIEW &rarr; APPROVED<br/>UNDER_REVIEW &rarr; REJECTED", table_cell_style),
            Paragraph("Optimistic concurrency check prevents race conditions. Dispatches notifications to applicant.", table_cell_style),
        ],
    ]
    t_fsm = Table(fsm_table_data, colWidths=[80, 85, 135, 204])
    t_fsm.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
    ]))
    story.append(t_fsm)
    story.append(Spacer(1, 8))

    # 3.5 ML Models
    story.append(Paragraph("3.5 Machine Learning & Analytical Models (Literature Survey Foundation)", h2_style))
    story.append(Paragraph(
        "As established in the literature survey (Santos, 2023; Bradley & Rajendran, 2021), AniResQ is built to support two core analytical models:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Content-Based Adopter Recommendation via Weighted Cosine Similarity:</b> Evaluates compatibility between applicant profile vector <b>u</b> and animal attribute vector <b>a</b> with non-negative weight vector <b>w</b>:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;<b>Sim(u, a) = (&sum; w<sub>i</sub> u<sub>i</sub> a<sub>i</sub>) / ( &radic;(&sum; w<sub>i</sub> u<sub>i</sub><sup>2</sup>) &middot; &radic;(&sum; w<sub>i</sub> a<sub>i</sub><sup>2</sup>) )</b>",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b>Length of Stay (LoS) Prediction:</b> Tree ensemble models (Random Forest / Gradient Boosting) predict the expected shelter confinement days based on intake health, species, age, and neutered status to optimize shelter bed capacity.",
        bullet_style
    ))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 4: EXHAUSTIVE FUNCTIONAL & MODULE DISSECTION
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Exhaustive Functional & Module Dissection", h1_style))
    story.append(Paragraph(
        "Every functional capability of the AniResQ ecosystem is detailed below across all modules without exception:",
        body_style
    ))

    # 4.1 Rescue
    story.append(Paragraph("4.1 Rescue Operations & Emergency SOS Module", h2_style))
    story.append(Paragraph("• <b>Distress Reporting:</b> Citizens capture live geolocation via HTML5 Geolocation API, classify severity (CRITICAL, HIGH, MEDIUM, LOW), select species, input descriptive narrative, and upload photos.", bullet_style))
    story.append(Paragraph("• <b>Interactive Command Map:</b> Responders view emergency requests on a real-time Leaflet map with color-coded severity markers and cluster visualization.", bullet_style))
    story.append(Paragraph("• <b>Geofenced Responder Alerts:</b> Backend worker executes the Haversine RPC to dispatch targeted alerts to all volunteers and NGOs within radius.", bullet_style))
    story.append(Paragraph("• <b>Volunteer Dispatch & Ownership:</b> Shelter coordinators and NGOs assign specific verified volunteers to incidents, transitioning state to DISPATCHED.", bullet_style))
    story.append(Paragraph("• <b>Immutable Rescue Timeline:</b> Every progress update creates a permanent log entry recording status, timestamp, author ID, and notes.", bullet_style))

    # 4.2 Adoption
    story.append(Paragraph("4.2 Adoption Center & Citizen Surrender Pipeline", h2_style))
    story.append(Paragraph("• <b>Adoption Catalog:</b> Filterable directory of ready animals (DOG, CAT, BIRD, RABBIT, OTHER) displaying age, gender, medical history, vaccination records, neuter status, and behavioral traits.", bullet_style))
    story.append(Paragraph("• <b>Citizen Surrender Workflow:</b> Citizens surrendering pets submit comprehensive histories; records are flagged NOT_READY and kept private until vetted.", bullet_style))
    story.append(Paragraph("• <b>Multi-Step Adoption Questionnaire:</b> Prospective adopters submit living environment details (APARTMENT, HOUSE, FARM), yard access, children, other pets, and work schedules.", bullet_style))
    story.append(Paragraph("• <b>Shelter Screening Portal:</b> Staff review applications, record internal screening notes, and approve or reject submissions with atomic animal status cascading.", bullet_style))

    # 4.3 Lost & Found
    story.append(Paragraph("4.3 Lost & Found Crowdsourcing Network", h2_style))
    story.append(Paragraph("• <b>Community Incident Board:</b> Categorized feed of LOST and FOUND pet alerts with last-seen dates, addresses, and physical descriptions.", bullet_style))
    story.append(Paragraph("• <b>Threaded Sighting Updates:</b> Citizens post sighting updates and replies on active cases to coordinate rapid reunions.", bullet_style))
    story.append(Paragraph("• <b>Anti-Scraping PII Protection:</b> Reporter contact details (phone, email) are redacted for unauthenticated visitors to prevent web harvesting.", bullet_style))

    # 4.4 Veterinary Booking Engine (NEWLY IMPLEMENTED)
    story.append(Paragraph("4.4 Veterinary Booking Engine & Clinical Consultation Center", h2_style))
    story.append(Paragraph("• <b>Accredited Clinic Directory (/vets):</b> Searchable directory of verified veterinarians with automatic spatial Haversine distance ranking based on citizen or rescue GPS coordinates.", bullet_style))
    story.append(Paragraph("• <b>Collision-Guarded Slot Reservation:</b> Database partial unique index (uq_vet_active_slot) prevents double-booking active consultation slots across doctors.", bullet_style))
    story.append(Paragraph("• <b>Multi-Category Clinical Care:</b> Structured appointment categorization covering ROUTINE_CHECKUP, RESCUE_EMERGENCY, VACCINATION, SURGERY, and FOLLOW_UP.", bullet_style))
    story.append(Paragraph("• <b>Clinician Medical Portal (VetDashboard):</b> Accredited vets review appointments, confirm slots, and complete examinations by inputting diagnosis and medication prescriptions.", bullet_style))
    story.append(Paragraph("• <b>Automated Clinical Cascading:</b> Completed consultations atomically update linked animal health statuses to RECOVERING and sync medical observations.", bullet_style))
    story.append(Paragraph("• <b>Citizen Appointment Hub:</b> Citizens and rescuers track real-time booking statuses and review veterinarian instructions in their personal dashboard.", bullet_style))

    # 4.5 Operator Registry
    story.append(Paragraph("4.5 Operator Verification, Registry & Clearance Workflow", h2_style))
    story.append(Paragraph("• <b>Role Elevation Requests (/profile):</b> Citizens apply for elevated credentials (SHELTER, VOLUNTEER, NGO, VET) with document type, minimized last-4 ID characters, and private file upload (id-verification bucket).", bullet_style))
    story.append(Paragraph("• <b>Schema-Resilient ID Minimization:</b> Full government IDs are never returned in API responses (idCardNumber: null); automatic 42703 fallback preserves last-4 verification across legacy and migrated database schemas.", bullet_style))
    story.append(Paragraph("• <b>Admin Alerting & Operator Registry (/dashboard/users):</b> Clearance submissions dispatch ROLE_REQUEST notifications to all administrators. The Operator Registry auto-polls every 15s, highlights pending requests in an alert banner, supports ?pending=true deep-linking, and executes transactional approval/decline RPCs with automatic ID document purge.", bullet_style))
    story.append(Paragraph("• <b>Operational Service Radius:</b> Responders configure their active service radius (service_radius_km) and alert preferences.", bullet_style))

    # 4.6 Governance & Audit
    story.append(Paragraph("4.6 Governance, Auditability & Moderation", h2_style))
    story.append(Paragraph("• <b>Append-Only Audit Engine:</b> System logs every security event, role transition, incident reassignment, and account modification.", bullet_style))
    story.append(Paragraph("• <b>Dynamic System Settings:</b> Hot-reconfigurable platform constants stored in PostgreSQL (e.g. maxBroadcastCeilingKm, rate limits) modifiable without server restarts.", bullet_style))
    story.append(Paragraph("• <b>Content Moderation:</b> Community flagging pipeline allowing users to report false distress calls, spam, or abusive behavior for admin triage.", bullet_style))

    # 4.7 Notifications
    story.append(Paragraph("4.7 Real-Time Notification Engine", h2_style))
    story.append(Paragraph("• <b>Mobile & Desktop Notification Bar:</b> Header NotificationBell renders across both mobile and desktop views, polling every 10s with instant React Query cache invalidation upon read actions.", bullet_style))
    story.append(Paragraph("• <b>Deep-Link Navigation & Bulk Dispatch:</b> Clicking ROLE_REQUEST alerts navigates admins directly to Operator Registry (?pending=true); also routes RESCUE, ROLE_UPDATE, and VET_APPOINTMENT notifications.", bullet_style))
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 5: TECHNOLOGY STACK SPECIFICATION
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Comprehensive Technology Stack Specification", h1_style))
    
    tech_table_data = [
        [Paragraph("Layer", table_header_style), Paragraph("Component", table_header_style), Paragraph("Technology Choice", table_header_style), Paragraph("Key Architectural Justification", table_header_style)],
        [
            Paragraph("Frontend", table_cell_style),
            Paragraph("Framework & Build", table_cell_style),
            Paragraph("React 18, Vite", table_cell_style),
            Paragraph("High-performance virtual DOM reconciliation, sub-second HMR development builds.", table_cell_style),
        ],
        [
            Paragraph("Frontend", table_cell_style),
            Paragraph("State & Data Cache", table_cell_style),
            Paragraph("TanStack Query v5, Zustand", table_cell_style),
            Paragraph("Separates client-side UI state from asynchronous server cache with automatic refetching.", table_cell_style),
        ],
        [
            Paragraph("Frontend", table_cell_style),
            Paragraph("GIS & Mapping", table_cell_style),
            Paragraph("Leaflet, React-Leaflet", table_cell_style),
            Paragraph("Lightweight, dependency-free interactive cartographic visualization.", table_cell_style),
        ],
        [
            Paragraph("Backend", table_cell_style),
            Paragraph("API Server", table_cell_style),
            Paragraph("FastAPI, Uvicorn ASGI", table_cell_style),
            Paragraph("Asynchronous non-blocking concurrency, automatic OpenAPI Swagger schema generation.", table_cell_style),
        ],
        [
            Paragraph("Backend", table_cell_style),
            Paragraph("Data Validation", table_cell_style),
            Paragraph("Pydantic v2 & Zod", table_cell_style),
            Paragraph("Dual-boundary declarative data validation and contract enforcement.", table_cell_style),
        ],
        [
            Paragraph("Database", table_cell_style),
            Paragraph("Relational Storage", table_cell_style),
            Paragraph("PostgreSQL 15 (Supabase)", table_cell_style),
            Paragraph("ACID compliance, Row Level Security, custom PL/pgSQL procedural triggers.", table_cell_style),
        ],
        [
            Paragraph("Security", table_cell_style),
            Paragraph("Authentication", table_cell_style),
            Paragraph("GoTrue JWT + JWKS", table_cell_style),
            Paragraph("Stateless cryptographic signature verification with local key caching.", table_cell_style),
        ],
        [
            Paragraph("Storage", table_cell_style),
            Paragraph("Object Storage", table_cell_style),
            Paragraph("Supabase Storage", table_cell_style),
            Paragraph("S3-compatible bucket with MIME validation, 10MB limits, and user path isolation.", table_cell_style),
        ],
        [
            Paragraph("Caching", table_cell_style),
            Paragraph("Rate Limiting", table_cell_style),
            Paragraph("Redis + Lua Scripts", table_cell_style),
            Paragraph("Sub-millisecond sliding window rate limiting and distributed traffic shaping.", table_cell_style),
        ],
    ]
    t_tech = Table(tech_table_data, colWidths=[65, 95, 115, 229])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
    ]))
    story.append(t_tech)
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 6: COMPARATIVE ANALYSIS
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Comparative Analysis: Existing Systems vs. AniResQ", h1_style))
    
    comp_table_data = [
        [Paragraph("Feature / Dimension", table_header_style), Paragraph("Social Media Groups (WhatsApp/FB)", table_header_style), Paragraph("Siloed Adoption Portals", table_header_style), Paragraph("AniResQ Integrated Platform", table_header_style)],
        [
            Paragraph("<b>Incident Coordination</b>", table_cell_style),
            Paragraph("Unstructured text, posts buried, no case tracking.", table_cell_style),
            Paragraph("None (adoption only).", table_cell_style),
            Paragraph("Centralized dashboard with real-time Leaflet GIS mapping.", table_cell_style),
        ],
        [
            Paragraph("<b>Responder Dispatch</b>", table_cell_style),
            Paragraph("Manual, relies on random chat member availability.", table_cell_style),
            Paragraph("None.", table_cell_style),
            Paragraph("Automated Haversine spatial calculation within service radius.", table_cell_style),
        ],
        [
            Paragraph("<b>Accountability</b>", table_cell_style),
            Paragraph("Zero accountability; bystander apathy.", table_cell_style),
            Paragraph("Basic user login.", table_cell_style),
            Paragraph("Verified roles (VOLUNTEER, NGO, VET) and assigned ownership.", table_cell_style),
        ],
        [
            Paragraph("<b>Veterinary Linkage</b>", table_cell_style),
            Paragraph("Untracked phone calls to clinics.", table_cell_style),
            Paragraph("None.", table_cell_style),
            Paragraph("Direct appointment booking engine with clinical prescription syncing.", table_cell_style),
        ],
        [
            Paragraph("<b>Continuity of Care</b>", table_cell_style),
            Paragraph("Information lost as messages scroll out of view.", table_cell_style),
            Paragraph("Begins only after animal is healthy.", table_cell_style),
            Paragraph("End-to-end: Rescue &rarr; Vet Treatment &rarr; Shelter &rarr; Adoption.", table_cell_style),
        ],
        [
            Paragraph("<b>Data Privacy</b>", table_cell_style),
            Paragraph("Public phone numbers exposed to scrapers.", table_cell_style),
            Paragraph("Standard web form.", table_cell_style),
            Paragraph("Coordinate quantization (~1km) and contact number redaction.", table_cell_style),
        ],
    ]
    t_comp = Table(comp_table_data, colWidths=[90, 130, 110, 174])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('GRID', (0, 0), (-1, -1), 0.5, c_border),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
    ]))
    story.append(t_comp)
    story.append(Spacer(1, 8))

    # ------------------------------------------------------------------
    # SECTION 7: VIVA VOCE & FACULTY DEFENSE GUIDE
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Faculty Review Q&A and Viva Voce Defense Guide", h1_style))
    story.append(Paragraph(
        "Standard high-level academic defense questions and model answers for committee evaluation:",
        body_style
    ))
    
    qa_items = [
        ("Q1: Why choose FastAPI over Django or Flask?",
         "FastAPI delivers asynchronous ASGI concurrency with performance comparable to Go/Node.js. It features native Pydantic v2 data validation, type hints, and automated OpenAPI 3.0 interactive documentation. Flask lacks built-in asynchronous primitives and validation, while Django is an overly monolithic ORM framework unsuitable for microservices decoupled from a managed Supabase database."),
        ("Q2: Why use a Relational Database (PostgreSQL) instead of NoSQL (MongoDB/Firestore)?",
         "Animal rescue operations represent a complex relational domain: an emergency rescue links to citizen reporters, assigned volunteers, medical appointments, medical records, and eventual adoption applications. PostgreSQL guarantees ACID transactional consistency, foreign key referential integrity (ON DELETE SET NULL / CASCADE), and robust database-level Row Level Security (RLS) policies that NoSQL cannot reliably provide."),
        ("Q3: How does the Veterinary Booking Engine prevent double-booking?",
         "The database enforces a partial unique composite index `uq_vet_active_slot` on `(vet_id, appointment_date, appointment_time)` filtered to active statuses (`REQUESTED`, `CONFIRMED`). If another citizen attempts to reserve the same veterinarian at the same time slot, PostgreSQL aborts the transaction with an atomic unique constraint violation, mapped by FastAPI to an HTTP 409 Conflict error."),
        ("Q4: How does the system handle concurrent updates to adoption applications or rescues?",
         "The backend uses optimistic concurrency checks. When modifying application or rescue states, update queries verify that the current database status matches the expected state (e.g. status == 'SUBMITTED'). If another reviewer concurrently modified the record, the row count is zero, triggering an HTTP 409 Conflict with the updated status rather than silently overwriting."),
        ("Q5: How are citizen locations protected from malicious actors?",
         "AniResQ implements a dual-layer privacy strategy: (1) Public map endpoints apply coordinate quantization (rounding coordinates to 2 decimal places), adding ~1.11 km of deliberate spatial uncertainty to prevent stalking or theft. (2) Exact GPS telemetry is strictly restricted to verified staff, NGOs, and assigned responders through PostgreSQL RLS and FastAPI dependency checks."),
        ("Q6: What is the purpose of the sliding-window rate limiter in Lua?",
         "Fixed-window counters permit up to twice the rate limit during window boundary transitions (burst attacks). AniResQ's sliding window tracks individual timestamps in a Redis sorted set (ZSET), calculating dynamic Retry-After headers and maintaining a continuous window. Executing this inside a Redis Lua script guarantees atomicity across distributed API server replicas without database race conditions."),
        ("Q7: How does AniResQ prevent privilege escalation while notifying Admins of Shelter/Staff requests?",
         "All signups are forced to CITIZEN by the PostgreSQL handle_new_user() trigger. To gain SHELTER, VOLUNTEER, NGO, or VET clearance, users submit minimized ID credentials (last 4 characters + private bucket document) via POST /api/users/request-clearance. The backend atomically records requested_role, dispatches ROLE_REQUEST alerts to all ADMIN notification bars, and surfaces the request in the auto-polling Operator Registry where Admins approve or decline via transactional RPCs that purge the temporary ID document."),
    ]

    for q, a in qa_items:
        story.append(Paragraph(f"<b>{q}</b>", h3_style))
        story.append(Paragraph(a, body_style))
        story.append(Spacer(1, 2))

    # ------------------------------------------------------------------
    # CONCLUSION & SIGN-OFF
    # ------------------------------------------------------------------
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=c_primary, spaceBefore=4, spaceAfter=8))
    story.append(Paragraph(
        "<b>Summary Conclusion:</b> AniResQ establishes an end-to-end engineering solution for animal welfare operations. "
        "Through mathematical geospatial routing, atomic rate limiting, deterministic finite state machines, complete veterinary clinical scheduling, and dual-boundary security enforcement, "
        "the platform demonstrates academic rigor, software engineering best practices, and real-world societal impact.",
        callout_style
    ))

    # Build Document using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated academic defense document: {filename}")


if __name__ == "__main__":
    out_pdf = "AniResQ_Academic_Comprehensive_Report.pdf"
    if len(sys.argv) > 1:
        out_pdf = sys.argv[1]
    build_pdf(out_pdf)
