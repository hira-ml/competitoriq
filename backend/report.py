import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import Flowable


# ── Colours ──────────────────────────────────────────────────────────────
DARK       = colors.HexColor("#0a0a0f")
DARK2      = colors.HexColor("#1e293b")
DARK3      = colors.HexColor("#0f172a")
INDIGO     = colors.HexColor("#6366f1")
INDIGO_L   = colors.HexColor("#818cf8")
RED        = colors.HexColor("#ef4444")
AMBER      = colors.HexColor("#f59e0b")
GREEN      = colors.HexColor("#22c55e")
SLATE      = colors.HexColor("#94a3b8")
SLATE2     = colors.HexColor("#64748b")
WHITE      = colors.white
LIGHT_TEXT = colors.HexColor("#e2e8f0")
MUTED      = colors.HexColor("#475569")


# ── Styles ────────────────────────────────────────────────────────────────
def make_styles():
    return {
        "title": ParagraphStyle("title",
            fontName="Helvetica-Bold", fontSize=28, textColor=WHITE,
            spaceAfter=4, leading=34),
        "tagline": ParagraphStyle("tagline",
            fontName="Helvetica", fontSize=13, textColor=INDIGO_L,
            spaceAfter=12, leading=18),
        "label": ParagraphStyle("label",
            fontName="Helvetica-Bold", fontSize=8, textColor=SLATE2,
            spaceAfter=4, leading=10, spaceBefore=0),
        "body": ParagraphStyle("body",
            fontName="Helvetica", fontSize=10, textColor=LIGHT_TEXT,
            spaceAfter=6, leading=16),
        "bullet": ParagraphStyle("bullet",
            fontName="Helvetica", fontSize=10, textColor=LIGHT_TEXT,
            spaceAfter=4, leading=15, leftIndent=12, firstLineIndent=-12),
        "section_head": ParagraphStyle("section_head",
            fontName="Helvetica-Bold", fontSize=9, textColor=SLATE2,
            spaceAfter=8, leading=12, spaceBefore=4),
        "killer": ParagraphStyle("killer",
            fontName="Helvetica-Bold", fontSize=13, textColor=WHITE,
            spaceAfter=6, leading=20),
        "meta": ParagraphStyle("meta",
            fontName="Helvetica", fontSize=8, textColor=MUTED,
            spaceAfter=2, leading=12),
        "action_label": ParagraphStyle("action_label",
            fontName="Helvetica-Bold", fontSize=8, textColor=AMBER,
            spaceAfter=3, leading=10),
        "action_body": ParagraphStyle("action_body",
            fontName="Helvetica", fontSize=10, textColor=LIGHT_TEXT,
            spaceAfter=4, leading=15),
        "summary": ParagraphStyle("summary",
            fontName="Helvetica", fontSize=11, textColor=LIGHT_TEXT,
            spaceAfter=8, leading=18),
    }


# ── Custom Flowables ──────────────────────────────────────────────────────
class ColorRect(Flowable):
    """A solid filled rectangle — used as card backgrounds."""
    def __init__(self, width, height, fill_color, radius=6):
        super().__init__()
        self.width  = width
        self.height = height
        self.fill   = fill_color
        self.radius = radius

    def draw(self):
        self.canv.setFillColor(self.fill)
        self.canv.roundRect(0, 0, self.width, self.height,
                            self.radius, stroke=0, fill=1)


class ThreatGauge(Flowable):
    """Circular threat score gauge drawn directly on canvas."""
    def __init__(self, score, level, size=90):
        super().__init__()
        self.score = score
        self.level = level
        self.size  = size
        self.width  = size
        self.height = size

    def _score_color(self):
        if self.score >= 80: return RED
        if self.score >= 60: return AMBER
        if self.score >= 40: return colors.HexColor("#eab308")
        return GREEN

    def draw(self):
        c = self.canv
        cx, cy = self.size / 2, self.size / 2
        r = self.size / 2 - 6
        col = self._score_color()

        # Background ring
        c.setStrokeColor(DARK3)
        c.setLineWidth(8)
        c.circle(cx, cy, r, stroke=1, fill=0)

        # Score arc (approximate with many small segments)
        import math
        frac = self.score / 100.0
        start_angle = 90
        sweep = -frac * 360
        end_angle = start_angle + sweep
        steps = max(int(abs(sweep)), 1)
        c.setStrokeColor(col)
        c.setLineWidth(8)
        prev_x = cx + r * math.cos(math.radians(start_angle))
        prev_y = cy + r * math.sin(math.radians(start_angle))
        for i in range(1, steps + 1):
            angle = start_angle + sweep * i / steps
            nx = cx + r * math.cos(math.radians(angle))
            ny = cy + r * math.sin(math.radians(angle))
            c.line(prev_x, prev_y, nx, ny)
            prev_x, prev_y = nx, ny

        # Score text
        c.setFillColor(col)
        c.setFont("Helvetica-Bold", 20)
        score_w = c.stringWidth(str(self.score), "Helvetica-Bold", 20)
        c.drawString(cx - score_w / 2, cy + 4, str(self.score))

        c.setFillColor(SLATE)
        c.setFont("Helvetica", 7)
        label_w = c.stringWidth("/100", "Helvetica", 7)
        c.drawString(cx - label_w / 2, cy - 8, "/100")

        # Level badge below
        badge_w, badge_h = 70, 16
        bx = cx - badge_w / 2
        c.setFillColor(col)
        c.roundRect(bx, cy - 40, badge_w, badge_h, 4, stroke=0, fill=1)
        c.setFillColor(DARK)
        c.setFont("Helvetica-Bold", 8)
        txt = f"{self.level} Threat"
        tw = c.stringWidth(txt, "Helvetica-Bold", 8)
        c.drawString(cx - tw / 2, cy - 35, txt)


class HBar(Flowable):
    """Horizontal progress bar."""
    def __init__(self, value, max_val=100, width=200, height=6,
                 bar_color=None, bg_color=None):
        super().__init__()
        self.value     = value
        self.max_val   = max_val
        self.width     = width
        self.height    = height
        self.bar_color = bar_color or INDIGO
        self.bg_color  = bg_color  or DARK3

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg_color)
        c.roundRect(0, 0, self.width, self.height, 3, stroke=0, fill=1)
        fill_w = (self.value / self.max_val) * self.width
        c.setFillColor(self.bar_color)
        c.roundRect(0, 0, fill_w, self.height, 3, stroke=0, fill=1)


# ── Helper builders ───────────────────────────────────────────────────────
def divider(W):
    return HRFlowable(width=W, thickness=0.5,
                      color=DARK2, spaceAfter=10, spaceBefore=6)


def section_title(text, styles):
    return Paragraph(text.upper(), styles["section_head"])


def bullet_item(text, styles, accent="•"):
    return Paragraph(f"{accent}  {text}", styles["bullet"])


def pill_table(items, pill_color, text_color, W):
    """Render a row of coloured pill badges."""
    if not items:
        return Spacer(1, 4)
    cols = min(len(items), 3)
    data  = [items[i:i+cols] for i in range(0, len(items), cols)]
    col_w = W / cols
    tbl   = Table([[Paragraph(cell, ParagraphStyle("pill",
                        fontName="Helvetica", fontSize=9,
                        textColor=text_color, leading=12))
                    for cell in row] for row in data],
                  colWidths=[col_w]*cols)
    tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), pill_color),
        ("ROUNDEDCORNERS", [6]),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING",(0,0), (-1,-1), 8),
        ("ROWBACKGROUNDS",(0,0),(-1,-1),[pill_color]),
    ]))
    return tbl


def two_col_table(left_items, right_items, left_accent,
                  right_accent, styles, W):
    """Two-column list layout for features vs weaknesses etc."""
    max_rows = max(len(left_items), len(right_items))
    data = []
    for i in range(max_rows):
        l = bullet_item(left_items[i],  styles, "▸") if i < len(left_items)  else Spacer(1,1)
        r = bullet_item(right_items[i], styles, "▸") if i < len(right_items) else Spacer(1,1)
        data.append([l, r])

    half = W / 2 - 6
    tbl  = Table(data, colWidths=[half, half], hAlign="LEFT")
    tbl.setStyle(TableStyle([
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 12),
        ("TOPPADDING",   (0,0), (-1,-1), 0),
        ("BOTTOMPADDING",(0,0), (-1,-1), 2),
    ]))
    return tbl


# ── Page template ─────────────────────────────────────────────────────────
def make_page_template(canvas, doc):
    """Dark background + footer on every page."""
    canvas.saveState()
    W, H = A4
    # Dark background
    canvas.setFillColor(DARK)
    canvas.rect(0, 0, W, H, stroke=0, fill=1)
    # Left accent bar
    canvas.setFillColor(INDIGO)
    canvas.rect(0, 0, 3, H, stroke=0, fill=1)
    # Footer
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    footer = f"Competitor Intelligence Report  ·  Page {doc.page}  ·  Confidential"
    canvas.drawCentredString(W / 2, 14, footer)
    canvas.restoreState()


# ── Main generator ────────────────────────────────────────────────────────
def generate_pdf(report_data: dict) -> bytes:
    """
    Generate a beautiful PDF report and return as bytes.
    Call this from FastAPI and stream it to the client.
    """
    buf = io.BytesIO()
    W, H = A4
    margin = 18 * mm
    usable_W = W - 2 * margin

    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=margin, rightMargin=margin,
        topMargin=16 * mm, bottomMargin=16 * mm,
    )

    styles = make_styles()
    a = report_data.get("analysis", {})
    conf = report_data.get("confidence", {})
    changes = report_data.get("changes") or {}
    meta = report_data.get("scraped_meta", {})
    story = []

    # ── COVER SECTION ─────────────────────────────────────────────────────
    # Generated date badge
    date_str = datetime.now().strftime("%B %d, %Y")
    story.append(Paragraph(
        f"INTELLIGENCE REPORT  ·  {date_str}",
        styles["label"]
    ))
    story.append(Spacer(1, 6))

    # Competitor name + gauge side by side
    gauge = ThreatGauge(
        score=a.get("threat_score", 0),
        level=a.get("overall_threat_level", ""),
        size=100
    )

    header_data = [[
        [
            Paragraph(a.get("competitor_name", "Unknown"), styles["title"]),
            Paragraph(a.get("tagline", ""), styles["tagline"]),
            Spacer(1, 6),
            Paragraph(a.get("one_liner", ""), styles["body"]),
        ],
        gauge
    ]]
    header_tbl = Table(
        header_data,
        colWidths=[usable_W - 110, 110],
        hAlign="LEFT"
    )
    header_tbl.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",   (0,0), (-1,-1), 0),
        ("RIGHTPADDING",  (0,0), (-1,-1), 0),
        ("TOPPADDING",    (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    story.append(header_tbl)
    story.append(Spacer(1, 10))
    story.append(divider(usable_W))

    # ── EXECUTIVE SUMMARY ─────────────────────────────────────────────────
    story.append(section_title("Executive Summary", styles))
    story.append(Paragraph(a.get("executive_summary", ""), styles["summary"]))
    story.append(Spacer(1, 4))

    # Pills row — tone, pricing, size
    pill_data = [
        a.get("messaging_tone", ""),
        a.get("pricing_model", ""),
        a.get("company_size_guess", ""),
        "Free tier" if a.get("free_tier") else "Paid only",
    ]
    pill_data = [p for p in pill_data if p]
    pill_tbl = Table(
        [[Paragraph(p, ParagraphStyle("p", fontName="Helvetica",
                    fontSize=9, textColor=INDIGO_L, leading=12))
          for p in pill_data]],
        colWidths=[usable_W / len(pill_data)] * len(pill_data)
    )
    pill_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), colors.HexColor("#1e1b4b")),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("ROUNDEDCORNERS",[6]),
    ]))
    story.append(pill_tbl)
    story.append(Spacer(1, 10))

    # ── THREAT + CONFIDENCE ───────────────────────────────────────────────
    story.append(divider(usable_W))
    story.append(section_title("Threat Assessment", styles))

    score = a.get("threat_score", 0)
    conf_score = conf.get("confidence_score", 0)
    score_color = RED if score >= 80 else (AMBER if score >= 60 else GREEN)

    metrics_data = [[
        [
            Paragraph("THREAT SCORE", styles["label"]),
            Spacer(1, 3),
            HBar(score, bar_color=score_color, width=usable_W/2 - 20),
            Paragraph(f"{score}/100  —  {a.get('overall_threat_level','')}",
                      ParagraphStyle("sc", fontName="Helvetica-Bold",
                                     fontSize=11, textColor=score_color, leading=16)),
        ],
        [
            Paragraph("ANALYSIS CONFIDENCE", styles["label"]),
            Spacer(1, 3),
            HBar(conf_score, bar_color=INDIGO, width=usable_W/2 - 20),
            Paragraph(f"{conf_score}/100  —  {conf.get('confidence_level','')}",
                      ParagraphStyle("cs", fontName="Helvetica-Bold",
                                     fontSize=11, textColor=INDIGO_L, leading=16)),
        ],
    ]]
    metrics_tbl = Table(
        metrics_data,
        colWidths=[usable_W / 2, usable_W / 2],
        hAlign="LEFT"
    )
    metrics_tbl.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",   (0,0), (-1,-1), 0),
        ("RIGHTPADDING",  (0,0), (-1,-1), 16),
        ("TOPPADDING",    (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    story.append(metrics_tbl)
    story.append(Spacer(1, 10))

    # ── CHANGE DETECTION ──────────────────────────────────────────────────
    if changes.get("has_changes") and changes.get("changes_found"):
        story.append(divider(usable_W))
        story.append(section_title("Changes Detected Since Last Scan", styles))
        for c_item in changes["changes_found"]:
            story.append(bullet_item(c_item, styles, "!"))
        story.append(Spacer(1, 6))

    # ── FEATURES vs WEAKNESSES ────────────────────────────────────────────
    story.append(divider(usable_W))

    feat_head = Table(
        [[
            Paragraph("CORE FEATURES", styles["section_head"]),
            Paragraph("WEAKNESSES TO EXPLOIT", styles["section_head"]),
        ]],
        colWidths=[usable_W / 2, usable_W / 2]
    )
    feat_head.setStyle(TableStyle([
        ("LEFTPADDING",  (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
    ]))
    story.append(feat_head)
    story.append(two_col_table(
        a.get("core_features", []),
        a.get("critical_weaknesses", []),
        INDIGO_L, RED, styles, usable_W
    ))
    story.append(Spacer(1, 10))

    # ── YOUR OPPORTUNITIES ────────────────────────────────────────────────
    story.append(divider(usable_W))
    story.append(section_title("Your Opportunities", styles))
    for opp in a.get("opportunities_for_you", []):
        story.append(bullet_item(opp, styles, "▸"))
    story.append(Spacer(1, 6))

    # ── SEO KEYWORDS ──────────────────────────────────────────────────────
    story.append(divider(usable_W))
    story.append(section_title("Top SEO Keywords", styles))
    kw_items = a.get("top_seo_keywords", [])
    if kw_items:
        kw_row_data = [[
            Paragraph(kw, ParagraphStyle("kw", fontName="Helvetica",
                          fontSize=9, textColor=INDIGO_L, leading=12))
            for kw in kw_items
        ]]
        kw_tbl = Table(
            kw_row_data,
            colWidths=[usable_W / len(kw_items)] * len(kw_items)
        )
        kw_tbl.setStyle(TableStyle([
            ("BACKGROUND",   (0,0), (-1,-1), colors.HexColor("#0c1a3d")),
            ("TOPPADDING",   (0,0), (-1,-1), 5),
            ("BOTTOMPADDING",(0,0), (-1,-1), 5),
            ("LEFTPADDING",  (0,0), (-1,-1), 6),
            ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ]))
        story.append(kw_tbl)
    story.append(Spacer(1, 10))

    # ── BATTLE CARD ───────────────────────────────────────────────────────
    story.append(divider(usable_W))
    story.append(section_title("Battle Card", styles))

    bc = a.get("battle_card", {})
    killer = bc.get("your_killer_argument", "")

    # Killer argument box
    killer_data = [[
        Paragraph("KILLER ARGUMENT", ParagraphStyle("kl",
            fontName="Helvetica-Bold", fontSize=8,
            textColor=INDIGO_L, leading=10, spaceAfter=4)),
    ], [
        Paragraph(f'"{killer}"', styles["killer"]),
    ]]
    killer_tbl = Table(killer_data, colWidths=[usable_W])
    killer_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), colors.HexColor("#1e1b4b")),
        ("TOPPADDING",   (0,0), (-1,-1), 10),
        ("BOTTOMPADDING",(0,0), (-1,-1), 10),
        ("LEFTPADDING",  (0,0), (-1,-1), 14),
        ("RIGHTPADDING", (0,0), (-1,-1), 14),
        ("ROUNDEDCORNERS",[8]),
    ]))
    story.append(killer_tbl)
    story.append(Spacer(1, 8))

    # Use us / They win two columns
    bc_data = [[
        [
            Paragraph("USE US WHEN", styles["label"]),
            Spacer(1, 3),
            Paragraph(bc.get("use_us_when", ""), styles["body"]),
        ],
        [
            Paragraph("THEY WIN WHEN", styles["label"]),
            Spacer(1, 3),
            Paragraph(bc.get("they_win_when", ""), styles["body"]),
        ],
    ]]
    bc_tbl = Table(bc_data, colWidths=[usable_W/2 - 6, usable_W/2 - 6])
    bc_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (0,0), colors.HexColor("#0c1a3d")),
        ("BACKGROUND",   (1,0), (1,0), colors.HexColor("#1a0a0a")),
        ("TOPPADDING",   (0,0), (-1,-1), 10),
        ("BOTTOMPADDING",(0,0), (-1,-1), 10),
        ("LEFTPADDING",  (0,0), (-1,-1), 10),
        ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("ROUNDEDCORNERS",[6]),
    ]))
    story.append(bc_tbl)
    story.append(Spacer(1, 6))

    if bc.get("avoid_comparing"):
        story.append(Paragraph(
            f"Do NOT compare on: {bc['avoid_comparing']}",
            ParagraphStyle("warn", fontName="Helvetica", fontSize=9,
                           textColor=AMBER, leading=14)
        ))
    story.append(Spacer(1, 10))

    # ── THREATS TO WATCH ─────────────────────────────────────────────────
    if a.get("threats_to_watch"):
        story.append(divider(usable_W))
        story.append(section_title("Threats to Watch", styles))
        for t in a["threats_to_watch"]:
            story.append(bullet_item(t, styles, "⚠"))
        story.append(Spacer(1, 10))

    # ── RECOMMENDED ACTIONS ───────────────────────────────────────────────
    story.append(divider(usable_W))
    story.append(section_title("Recommended Actions", styles))
    action_labels = ["THIS WEEK", "THIS MONTH", "NEXT QUARTER"]
    action_colors = [RED, AMBER, GREEN]
    for i, action in enumerate(a.get("recommended_actions", [])):
        label = action_labels[i] if i < len(action_labels) else f"ACTION {i+1}"
        col   = action_colors[i] if i < len(action_colors) else INDIGO
        story.append(Paragraph(label, ParagraphStyle("al",
            fontName="Helvetica-Bold", fontSize=8,
            textColor=col, leading=10, spaceBefore=6)))
        story.append(Paragraph(action, styles["action_body"]))
    story.append(Spacer(1, 10))

    # ── METADATA FOOTER ───────────────────────────────────────────────────
    story.append(divider(usable_W))
    pages_list = report_data.get("pages_list", [])
    emails     = meta.get("emails_found", [])
    socials    = meta.get("social_links", {})

    meta_lines = [
        f"URL: {report_data.get('competitor_url', '')}",
        f"Pages analyzed: {', '.join(pages_list)}",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    ]
    if emails:
        meta_lines.append(f"Emails found: {', '.join(emails)}")
    if socials:
        meta_lines.append(f"Social: {', '.join(socials.keys())}")

    for line in meta_lines:
        story.append(Paragraph(line, styles["meta"]))

    # ── BUILD ─────────────────────────────────────────────────────────────
    doc.build(story, onFirstPage=make_page_template,
              onLaterPages=make_page_template)

    buf.seek(0)
    return buf.read()