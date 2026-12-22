"""Generate publication-quality architecture diagram for LocalResearcher (JOSS paper)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Canvas dimensions (high-DPI landscape for crisp PDF embedding)
W, H = 3000, 1980
SCALE = 1  # Already drawn at high resolution

OUT_DIR = Path(__file__).resolve().parents[1] / "figures"
OUT_PATH = OUT_DIR / "architecture.png"

# Academic color palette (print-friendly light background)
BG = "#FFFFFF"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
TEXT_LIGHT = "#64748B"

# Zone fills & borders
ZONE_ONDEV_BG = "#F8FAFC"
ZONE_ONDEV_BORDER = "#334155"
ZONE_OPT_BG = "#FFFBEB"
ZONE_OPT_BORDER = "#B45309"

# Lane header accents
LANE1_ACCENT = "#0369A1"   # Ingestion (Deep Sky)
LANE1_BG = "#F0F9FF"
LANE1_BORDER = "#7DD3FC"

LANE2_ACCENT = "#0F766E"   # Retrieval (Teal)
LANE2_BG = "#F0FDFA"
LANE2_BORDER = "#5EEAD4"

LANE3_ACCENT = "#4338CA"   # Synthesis (Indigo)
LANE3_BG = "#EEF2FF"
LANE3_BORDER = "#A5B4FC"

OPT_ACCENT = "#B45309"     # Optional network (Amber)
OPT_CARD_BG = "#FFFFFF"
OPT_CARD_BORDER = "#FCD34D"

STORE_BG = "#EFF6FF"
STORE_BORDER = "#2563EB"

OCR_BG = "#FFF7ED"
OCR_BORDER = "#EA580C"

ARROW_DARK = "#334155"
ARROW_BLUE = "#0369A1"
ARROW_TEAL = "#0F766E"
ARROW_INDIGO = "#4338CA"
ARROW_ORANGE = "#EA580C"
ARROW_AMBER = "#B45309"

FONT_DIR = Path(r"C:\Windows\Fonts")

def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)

F_TITLE = load_font("segoeuib.ttf", 52)
F_SUBTITLE = load_font("segoeui.ttf", 27)
F_ZONE = load_font("segoeuib.ttf", 24)
F_ZONE_SUB = load_font("segoeui.ttf", 21)
F_LANE = load_font("segoeuib.ttf", 23)
F_CARD_TITLE = load_font("segoeuib.ttf", 25)
F_CARD_FILE = load_font("consola.ttf", 19)
F_CARD_BODY = load_font("segoeui.ttf", 20)
F_CARD_BOLD = load_font("segoeuib.ttf", 20)
F_SMALL = load_font("segoeui.ttf", 18)
F_SMALL_BOLD = load_font("segoeuib.ttf", 18)
F_BADGE = load_font("segoeuib.ttf", 17)
F_LEGEND = load_font("segoeui.ttf", 19)

def draw_rounded_rect(draw, box, radius=16, fill=None, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_dashed_rounded_rect(draw, box, radius=20, fill=None, outline="#334155", width=3, dash=18, gap=12):
    x1, y1, x2, y2 = box
    if fill:
        draw.rounded_rectangle(box, radius=radius, fill=fill, outline=None)

    def draw_dashed_line(p1, p2):
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        dist = (dx * dx + dy * dy) ** 0.5
        if dist == 0:
            return
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        while pos < dist:
            end = min(pos + dash, dist)
            sx, sy = p1[0] + ux * pos, p1[1] + uy * pos
            ex, ey = p1[0] + ux * end, p1[1] + uy * end
            draw.line([(sx, sy), (ex, ey)], fill=outline, width=width)
            pos += dash + gap

    # Straight segments inset by radius
    draw_dashed_line((x1 + radius, y1), (x2 - radius, y1))
    draw_dashed_line((x1 + radius, y2), (x2 - radius, y2))
    draw_dashed_line((x1, y1 + radius), (x1, y2 - radius))
    draw_dashed_line((x2, y1 + radius), (x2, y2 - radius))
    # Corner arcs
    draw.arc([x1, y1, x1 + 2 * radius, y1 + 2 * radius], 180, 270, fill=outline, width=width)
    draw.arc([x2 - 2 * radius, y1, x2, y1 + 2 * radius], 270, 360, fill=outline, width=width)
    draw.arc([x1, y2 - 2 * radius, x1 + 2 * radius, y2], 90, 180, fill=outline, width=width)
    draw.arc([x2 - 2 * radius, y2 - 2 * radius, x2, y2], 0, 90, fill=outline, width=width)

def draw_arrow(draw, points, color=ARROW_DARK, width=4, head_len=16, head_w=10, dashed=False):
    if dashed:
        for i in range(len(points) - 1):
            p1, p2 = points[i], points[i + 1]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            dist = (dx * dx + dy * dy) ** 0.5
            if dist == 0:
                continue
            ux, uy = dx / dist, dy / dist
            pos = 0.0
            while pos < dist - head_len * (1 if i == len(points) - 2 else 0):
                end = min(pos + 12, dist - (head_len * 0.6 if i == len(points) - 2 else 0))
                if end > pos:
                    draw.line(
                        [(p1[0] + ux * pos, p1[1] + uy * pos), (p1[0] + ux * end, p1[1] + uy * end)],
                        fill=color, width=width,
                    )
                pos += 20
    else:
        draw.line(points, fill=color, width=width, joint="curve")

    # Arrowhead on last segment
    p1, p2 = points[-2], points[-1]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    dist = (dx * dx + dy * dy) ** 0.5
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    tip = p2
    left = (p2[0] - ux * head_len + px * head_w, p2[1] - uy * head_len + py * head_w)
    right = (p2[0] - ux * head_len - px * head_w, p2[1] - uy * head_len - py * head_w)
    draw.polygon([tip, left, right], fill=color)

def draw_label_pill(draw, cx, cy, text, font=F_BADGE, fill="#FFFFFF", outline="#CBD5E1", text_color=TEXT_MUTED, pad_x=12, pad_y=5):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    box = (cx - tw // 2 - pad_x, cy - th // 2 - pad_y, cx + tw // 2 + pad_x, cy + th // 2 + pad_y)
    draw_rounded_rect(draw, box, radius=10, fill=fill, outline=outline, width=2)
    draw.text((cx, cy), text, font=font, fill=text_color, anchor="mm")

def draw_section_pill(draw, x, cy, text, font, fill, text_color="#FFFFFF", height=38, pad_x=20, radius=9):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    box = (x, cy - height // 2, x + tw + 2 * pad_x, cy + height // 2)
    draw_rounded_rect(draw, box, radius=radius, fill=fill, outline=None)
    draw.text((x + pad_x, cy), text, font=font, fill=text_color, anchor="lm")

def draw_card(draw, box, title, file_label, bullets, accent, fill="#FFFFFF", border=None, header_h=52, badge=None):
    x1, y1, x2, y2 = box
    border = border or accent
    # Subtle drop shadow
    draw_rounded_rect(draw, (x1 + 3, y1 + 4, x2 + 3, y2 + 4), radius=14, fill="#E2E8F0", outline=None)
    # Main card
    draw_rounded_rect(draw, box, radius=14, fill=fill, outline=border, width=3)
    # Top accent bar
    draw.rounded_rectangle((x1, y1, x2, y1 + header_h), radius=14, fill=accent)
    draw.rectangle((x1, y1 + header_h - 14, x2, y1 + header_h), fill=accent)
    # Title in header
    draw.text((x1 + 18, y1 + header_h // 2), title, font=F_CARD_TITLE, fill="#FFFFFF", anchor="lm")
    if badge:
        bbox = draw.textbbox((0, 0), badge, font=F_BADGE)
        bw = bbox[2] - bbox[0]
        bx1 = x2 - bw - 30
        draw_rounded_rect(draw, (bx1, y1 + 11, x2 - 12, y1 + header_h - 11), radius=8, fill="#FFFFFF", outline=None)
        draw.text(((bx1 + x2 - 12) // 2, y1 + header_h // 2), badge, font=F_BADGE, fill=accent, anchor="mm")

    cur_y = y1 + header_h + 16
    if file_label:
        draw.text((x1 + 18, cur_y), file_label, font=F_CARD_FILE, fill=accent, anchor="lt")
        cur_y += 30

    for item in bullets:
        if isinstance(item, tuple):
            lead, rest = item
            draw.text((x1 + 18, cur_y), "• " + lead, font=F_CARD_BOLD, fill=TEXT_DARK, anchor="lt")
            lw = draw.textbbox((0, 0), "• " + lead, font=F_CARD_BOLD)[2]
            draw.text((x1 + 18 + lw + 6, cur_y), rest, font=F_CARD_BODY, fill=TEXT_MUTED, anchor="lt")
        else:
            draw.text((x1 + 18, cur_y), item, font=F_CARD_BODY, fill=TEXT_MUTED, anchor="lt")
        cur_y += 28

def draw_db_card(draw, box, title, file_label, bullets):
    x1, y1, x2, y2 = box
    draw_rounded_rect(draw, (x1 + 3, y1 + 4, x2 + 3, y2 + 4), radius=16, fill="#DBEAFE", outline=None)
    # Main body
    draw_rounded_rect(draw, box, radius=16, fill=STORE_BG, outline=STORE_BORDER, width=3)
    # Cylinder top
    eh = 34
    draw.ellipse((x1 + 2, y1 - 2, x2 - 2, y1 + eh + 2), fill="#2563EB", outline="#1D4ED8", width=2)
    draw.text(((x1 + x2) // 2, y1 + eh // 2), title, font=F_CARD_TITLE, fill="#FFFFFF", anchor="mm")
    cur_y = y1 + eh + 18
    draw.text((x1 + 18, cur_y), file_label, font=F_CARD_FILE, fill="#1D4ED8", anchor="lt")
    cur_y += 32
    for b in bullets:
        draw.text((x1 + 18, cur_y), b, font=F_CARD_BODY, fill=TEXT_DARK if b.startswith("•") else TEXT_MUTED, anchor="lt")
        cur_y += 28

def build_diagram():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # ── Header ────────────────────────────────────────────────────────────────
    draw.text((70, 42), "LocalResearcher System Architecture", font=F_TITLE, fill=TEXT_DARK, anchor="lt")
    draw.text(
        (70, 108),
        "Client-side scientific PDF pipeline  ·  Browser WebAssembly / ONNX & Node.js ESM SDK  ·  Zero document, query, or embedding egress by default",
        font=F_SUBTITLE, fill=TEXT_MUTED, anchor="lt",
    )
    draw.line([(70, 152), (W - 70, 152)], fill="#CBD5E1", width=3)

    # ── On-Device Execution Boundary ──────────────────────────────────────────
    zone_box = (58, 174, W - 58, 1546)
    draw_dashed_rounded_rect(draw, zone_box, radius=22, fill=ZONE_ONDEV_BG, outline=ZONE_ONDEV_BORDER, width=3)
    draw_section_pill(
        draw, 86, 176,
        "ON-DEVICE EXECUTION ZONE  ·  NO SERVER / NO API KEY / ZERO DOCUMENT EGRESS",
        font=F_ZONE, fill="#0F172A", height=42, pad_x=22, radius=10,
    )

    # ── LANE 1: Document Ingestion & Indexing ─────────────────────────────────
    lane1_box = (86, 218, W - 86, 656)
    draw_rounded_rect(draw, lane1_box, radius=16, fill=LANE1_BG, outline=LANE1_BORDER, width=2)
    draw_section_pill(
        draw, 104, 251,
        "1. DOCUMENT INGESTION & INDEXING PIPELINE",
        font=F_LANE, fill=LANE1_ACCENT, height=38, pad_x=18, radius=8,
    )

    # Lane 1 cards
    c_pdf   = (110, 294, 410, 502)
    c_parse = (470, 294, 965, 502)
    c_ocr   = (470, 538, 1020, 640)
    c_chunk = (1025, 294, 1480, 502)
    c_emb   = (1540, 294, 2070, 502)
    c_db    = (2130, 286, 2886, 520)

    draw_card(draw, c_pdf, "Scientific PDF Input", "Browser / SDK", [
        "• Drop up to 5 PDFs (UI)",
        "• File / Buffer / Blob (SDK)",
        "• Local ArrayBuffer read",
        "• Concurrent page queue",
    ], accent="#0284C7")

    draw_card(draw, c_parse, "Layout & Font AST Parser", "lib/pdf-handler.js", [
        ("PDF.js:", "text & font transforms"),
        ("Title/Author:", "top 55%, max pt"),
        ("Bands:", "1 / 2 / 3-col & mixed"),
        ("Cleanup:", "de-hyphen & page nums"),
    ], accent=LANE1_ACCENT, badge="WASM")

    # OCR fallback mini-card
    draw_rounded_rect(draw, c_ocr, radius=12, fill=OCR_BG, outline=OCR_BORDER, width=3)
    draw.text((490, 560), "Local Tesseract.js OCR Fallback", font=F_CARD_BOLD, fill=OCR_BORDER, anchor="lt")
    draw.text((490, 594), "If < 40 chars extracted  ·  2.0× canvas  ·  ocr-scanned", font=F_SMALL, fill=TEXT_DARK, anchor="lt")

    draw_card(draw, c_chunk, "Chunking & Section Tagger", "lib/rag-engine.js", [
        ("Window:", "800 chars, 150 overlap"),
        ("Snap:", "word boundary (>70%)"),
        ("Tags:", "abstract, method, results…"),
        ("Cache:", "WeakMap TF & bigrams"),
    ], accent=LANE1_ACCENT)

    draw_card(draw, c_emb, "Dense Embedding Engine", "lib/embedding-service.js", [
        ("Model:", "all-MiniLM-L6-v2 (INT8)"),
        ("Output:", "384-d L2 unit vectors"),
        ("Cache:", "600-entry LRU map"),
        ("Init:", "promise-locked singleton"),
    ], accent=LANE1_ACCENT, badge="ONNX")

    draw_db_card(draw, c_db, "Local Persistence  (LocalResearcherDB)", "lib/db.js  ·  IndexedDB + localStorage fallback", [
        "• Object store `papers`: metadata, pages, chunks, 384-d embeddings",
        "• Object store `chats`: scoped multi-turn conversation histories",
        "• Avoids re-embedding on reload  ·  Fallback strips vectors > 4 MB",
    ])

    # Lane 1 arrows
    draw_arrow(draw, [(410, 398), (470, 398)], color=ARROW_BLUE)
    draw_arrow(draw, [(965, 398), (1025, 398)], color=ARROW_BLUE)
    draw_arrow(draw, [(1480, 398), (1540, 398)], color=ARROW_BLUE)
    draw_arrow(draw, [(2070, 398), (2130, 398)], color=ARROW_BLUE)
    # OCR branch
    draw_arrow(draw, [(680, 502), (680, 538)], color=ARROW_ORANGE, dashed=True)
    draw_label_pill(draw, 588, 520, "< 40 chars", font=F_SMALL_BOLD, fill="#FFF7ED", outline=OCR_BORDER, text_color=OCR_BORDER, pad_x=10, pad_y=3)
    draw_arrow(draw, [(1020, 589), (1252, 589), (1252, 502)], color=ARROW_ORANGE, dashed=True)
    draw_label_pill(draw, 1136, 589, "OCR text", font=F_SMALL_BOLD, fill="#FFF7ED", outline=OCR_BORDER, text_color=OCR_BORDER, pad_x=12, pad_y=3)

    # ── LANE 2: Hybrid Retrieval Pipeline ─────────────────────────────────────
    lane2_box = (86, 688, W - 86, 1072)
    draw_rounded_rect(draw, lane2_box, radius=16, fill=LANE2_BG, outline=LANE2_BORDER, width=2)
    draw_section_pill(
        draw, 104, 721,
        "2. HYBRID SPARSE / DENSE RETRIEVAL",
        font=F_LANE, fill=LANE2_ACCENT, height=38, pad_x=18, radius=8,
    )

    c_query  = (110, 764, 480, 1022)
    c_prep   = (535, 764, 1000, 1022)
    c_bm25   = (1065, 760, 1665, 886)
    c_dense  = (1065, 906, 1665, 1032)
    c_fusion = (1735, 764, 2345, 1022)
    c_topk   = (2415, 764, 2886, 1022)

    draw_card(draw, c_query, "User Query & Scope", "app/dashboard/page.js", [
        ("Scope:", "@all / @selected / @paper"),
        ("Context:", "prior-turn enrichment"),
        ("SDK:", "engine.query(q, chunks)"),
        ("Privacy:", "never leaves device"),
    ], accent="#0D9488")

    draw_card(draw, c_prep, "Query Preprocessing", "lib/rag-engine.js", [
        ("Tokenize:", "stop-words + stemmer"),
        ("Typo fix:", "bounded Levenshtein ≤ 2"),
        ("Bigrams:", "adjacent phrase tokens"),
        ("Intent:", "method / results / limits"),
    ], accent=LANE2_ACCENT)

    # Stacked Sparse & Dense cards
    draw_card(draw, c_bm25, "Sparse: Okapi BM25 + Bigrams", None, [
        "k₁ = 1.5, b = 0.75  ·  raw / (raw + 2.0)  ·  +0.12 bigram",
    ], accent="#0F766E", header_h=44, badge="32%")

    draw_card(draw, c_dense, "Dense: Cosine Similarity", None, [
        "all-MiniLM-L6-v2 query vec  ·  unit-vector fast path [0, 1]",
    ], accent="#0E7490", header_h=44, badge="68%")

    draw_card(draw, c_fusion, "Hybrid Score Fusion & Rerank", "lib/rag-engine.js  ·  retrieveChunks()", [
        "S = α · s_dense + (1 − α) · s_bm25",
        "    + bigram_boost + intent_boost",
        ("Default:", "α = 0.68  (eval harness: 0.70)"),
        ("Intent:", "+0.15 if section matches"),
    ], accent=LANE2_ACCENT)

    draw_card(draw, c_topk, "Top-K Evidence Chunks", "Provenance Preserved", [
        "• Default K = 4–5 chunks",
        "• Retains paperTitle & page #",
        "• Retains detected section tag",
        "• Feeds QA & synthesis layer",
    ], accent="#0D9488")

    # Lane 2 arrows
    draw_arrow(draw, [(480, 893), (535, 893)], color=ARROW_TEAL)
    # Split to BM25 & Dense
    draw_arrow(draw, [(1000, 893), (1032, 893), (1032, 823), (1065, 823)], color=ARROW_TEAL)
    draw_arrow(draw, [(1000, 893), (1032, 893), (1032, 969), (1065, 969)], color=ARROW_TEAL)
    # Merge to Fusion
    draw_arrow(draw, [(1665, 823), (1700, 823), (1700, 869), (1735, 869)], color=ARROW_TEAL)
    draw_arrow(draw, [(1665, 969), (1700, 969), (1700, 917), (1735, 917)], color=ARROW_TEAL)
    # Fusion -> Top-K
    draw_arrow(draw, [(2345, 893), (2415, 893)], color=ARROW_TEAL)

    # DB -> Retrieval connector (vectors & chunks)
    draw_arrow(draw, [(2508, 520), (2508, 672), (1365, 672), (1365, 760)], color=STORE_BORDER, width=3, dashed=True)
    draw_label_pill(draw, 1930, 672, "Indexed chunks & 384-d vectors", font=F_SMALL_BOLD, fill="#EFF6FF", outline=STORE_BORDER, text_color=STORE_BORDER, pad_x=14, pad_y=4)

    # ── LANE 3: Summarization, QA & Grounded Synthesis ────────────────────────
    lane3_box = (86, 1106, W - 86, 1518)
    draw_rounded_rect(draw, lane3_box, radius=16, fill=LANE3_BG, outline=LANE3_BORDER, width=2)
    draw_section_pill(
        draw, 104, 1139,
        "3. QUESTION ANSWERING, SUMMARIZATION & CITED OUTPUT",
        font=F_LANE, fill=LANE3_ACCENT, height=38, pad_x=18, radius=8,
    )

    c_sum   = (110, 1184, 740, 1472)
    c_qa    = (805, 1184, 1345, 1472)
    c_synth = (1410, 1184, 2110, 1472)
    c_out   = (2175, 1184, 2886, 1472)

    draw_card(draw, c_sum, "Extractive Summarizer & Ledger", "lib/local-summarizer.js", [
        ("TextRank + MMR:", "λ = 0.72, ≤45 sents"),
        ("Salience:", "+0.14 metrics, +0.14 verbs"),
        ("Infilling:", "RAG fallback if header absent"),
        ("Extraction:", "datasets, keywords, metrics"),
        ("Abbrev-safe:", "et al., Fig., Eq., Tab."),
    ], accent="#4F46E5")

    draw_card(draw, c_qa, "Extractive QA Reader", "lib/embedding-service.js", [
        ("Model:", "DistilBERT-SQuAD (INT8)"),
        ("Mode:", "single-paper scope"),
        ("Scan:", "top-3 retrieved chunks"),
        ("Early exit:", "score > 0.65"),
        ("Lead-in gate:", "score > 0.25"),
    ], accent=LANE3_ACCENT, badge="ONNX")

    draw_card(draw, c_synth, "Sentence Composer & Local GenAI", "lib/local-summarizer.js  ·  synthesizeAnswer()", [
        ("Rerank:", "0.65 sem + 0.35 lex + rank boost"),
        ("Dedup:", "overlap > 0.65  ·  low-conf < 0.22"),
        ("GenAI:", "LaMini-Flan-T5-77M (INT8, greedy)"),
        ("Guard:", "≤1100 chars ctx · 140 tok · 8 s timeout"),
        ("Fallback:", "extractive output on timeout / fail"),
    ], accent=LANE3_ACCENT, badge="ONNX")

    draw_card(draw, c_out, "Cited Workspace & Exports", "Web Studio & npm SDK", [
        ("Citations:", "clickable [Page X] badges"),
        ("Evidence:", "verbatim quote blockquotes"),
        ("Multi-paper:", "compare matrix & batch"),
        ("Exports:", "BibTeX, CSV, Markdown, JSON"),
        ("Sanitized:", "DOMPurify-rendered output"),
    ], accent="#3730A3")

    # Top-K -> QA & Synthesis connectors
    draw_arrow(draw, [(2650, 1022), (2650, 1089), (1075, 1089), (1075, 1184)], color=ARROW_INDIGO, width=4)
    draw_label_pill(draw, 1980, 1089, "Top-K chunks (single-paper -> QA)", font=F_SMALL_BOLD, fill="#EEF2FF", outline=LANE3_ACCENT, text_color=LANE3_ACCENT, pad_x=12, pad_y=4)
    draw_arrow(draw, [(1760, 1089), (1760, 1184)], color=ARROW_INDIGO, width=4)
    # Direct path QA -> Synthesis
    draw_arrow(draw, [(1345, 1328), (1410, 1328)], color=ARROW_INDIGO)
    # Synthesis -> Output
    draw_arrow(draw, [(2110, 1328), (2175, 1328)], color=ARROW_INDIGO)
    # Summarizer -> Output (arc along bottom inside Lane 3)
    draw_arrow(draw, [(425, 1472), (425, 1498), (2530, 1498), (2530, 1472)], color="#4F46E5", width=3, dashed=True)
    draw_label_pill(draw, 1478, 1498, "Structured summary, datasets & empirical metrics ledger", font=F_SMALL_BOLD, fill="#EEF2FF", outline="#4F46E5", text_color="#4F46E5", pad_x=14, pad_y=3)

    # ── Optional External / Network Boundary ──────────────────────────────────
    opt_box = (58, 1590, W - 58, 1872)
    draw_dashed_rounded_rect(draw, opt_box, radius=20, fill=ZONE_OPT_BG, outline=ZONE_OPT_BORDER, width=3)
    draw_section_pill(
        draw, 86, 1592,
        "OPTIONAL NETWORK BOUNDARY  ·  SEPARATE FROM USER PDFs & QUERIES",
        font=F_ZONE, fill=OPT_ACCENT, height=40, pad_x=22, radius=10,
    )

    o1 = (94, 1638, 1004, 1840)
    o2 = (1046, 1638, 1956, 1840)
    o3 = (1998, 1638, 2908, 1840)

    draw_card(draw, o1, "Asset & Model Bootstrap", "First Load Only  (or Offline)", [
        "• Hugging Face CDN -> cached in IndexedDB",
        "• Bypass via `npm run download-models`",
        "• PDF.js 3.11.174 loaded from CDN (browser)",
    ], accent=OPT_ACCENT, fill=OPT_CARD_BG, border=OPT_CARD_BORDER, header_h=48)

    draw_card(draw, o2, "Literature Search Stream", "app/api/search/stream  ·  lib/scraper.js", [
        "• SSE endpoint (separate discovery tool)",
        "• 7 sources: arXiv, PubMed, Semantic Scholar,",
        "  CrossRef, MDPI, Springer, IEEE",
    ], accent=OPT_ACCENT, fill=OPT_CARD_BG, border=OPT_CARD_BORDER, header_h=48)

    draw_card(draw, o3, "Optional Cloud LLM Adapter", "lib/ai-service.js  ·  OFF BY DEFAULT", [
        "• LangChain adapters (Gemini, OpenAI, Anthropic)",
        "• Activates only with user-supplied API key",
        "• Falls back cleanly to local pipeline on error",
    ], accent=OPT_ACCENT, fill=OPT_CARD_BG, border=OPT_CARD_BORDER, header_h=48)

    # ── Footer Legend ─────────────────────────────────────────────────────────
    leg_y = 1924
    items = [
        ("solid", ARROW_BLUE, "Data / processing flow"),
        ("dashed", ARROW_ORANGE, "OCR fallback (<40 chars)"),
        ("dashed", STORE_BORDER, "IndexedDB vector lookup"),
        ("dashed", "#4F46E5", "Structured summary path"),
    ]
    lx = 90
    for kind, col, label in items:
        if kind == "solid":
            draw.line([(lx, leg_y), (lx + 54, leg_y)], fill=col, width=4)
        else:
            for s in range(0, 50, 16):
                draw.line([(lx + s, leg_y), (lx + min(s + 10, 54), leg_y)], fill=col, width=4)
        draw.text((lx + 66, leg_y), label, font=F_LEGEND, fill=TEXT_DARK, anchor="lm")
        lw = draw.textbbox((0, 0), label, font=F_LEGEND)[2]
        lx += lw + 125

    draw.text(
        (W - 90, leg_y),
        "LocalResearcher v1.5.0  ·  MIT License",
        font=F_LEGEND, fill=TEXT_LIGHT, anchor="rm",
    )

    img.save(OUT_PATH, format="PNG", dpi=(300, 300))
    print(f"Saved {OUT_PATH} ({W}x{H} px, {OUT_PATH.stat().st_size:,} bytes)")

if __name__ == "__main__":
    build_diagram()
