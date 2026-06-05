import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Colors
    BG_DARK = RGBColor(10, 10, 15)       # #0a0a0f
    CARD_BG = RGBColor(22, 22, 33)       # #161621
    VIOLET = RGBColor(124, 92, 252)      # #7c5cfc
    CYAN = RGBColor(0, 212, 255)        # #00d4ff
    WHITE = RGBColor(255, 255, 255)      # #ffffff
    GRAY_TEXT = RGBColor(139, 139, 163)  # #8b8ba3
    LIGHT_TEXT = RGBColor(234, 234, 240) # #eaeaf0
    EMERALD = RGBColor(16, 185, 129)     # #10b981

    # Helpers
    def apply_background(slide):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = BG_DARK

    def add_card(slide, left, top, width, height, border_color=VIOLET):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD_BG
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.5)
        return shape

    def add_header(slide, title, category="EDUSCRIBE AI DEVELOPMENTS"):
        # Category tag
        tx_cat = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf_cat = tx_cat.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = CYAN
        p_cat.font.name = "Arial"

        # Slide Title
        tx_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
        tf_title = tx_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = WHITE
        p_title.font.name = "Arial"

    # ==========================================
    # SLIDE 1: Title Slide
    # ==========================================
    slide_1 = prs.slides.add_slide(blank_layout)
    apply_background(slide_1)

    # Large Card for Title
    add_card(slide_1, Inches(1.5), Inches(1.5), Inches(10.33), Inches(4.5), border_color=VIOLET)

    # Title Text
    tx_t1 = slide_1.shapes.add_textbox(Inches(2.0), Inches(2.2), Inches(9.33), Inches(1.5))
    tf_t1 = tx_t1.text_frame
    tf_t1.word_wrap = True
    p_t1 = tf_t1.paragraphs[0]
    p_t1.text = "EduScribe AI Platform"
    p_t1.font.size = Pt(46)
    p_t1.font.bold = True
    p_t1.font.color.rgb = WHITE
    p_t1.font.name = "Arial"

    p_sub = tf_t1.add_paragraph()
    p_sub.text = "Technical Accomplishments & Development Milestones"
    p_sub.font.size = Pt(22)
    p_sub.font.color.rgb = CYAN
    p_sub.font.name = "Arial"
    p_sub.space_before = Pt(10)

    # Subtext / Metadata
    tx_meta = slide_1.shapes.add_textbox(Inches(2.0), Inches(4.2), Inches(9.33), Inches(1.2))
    tf_meta = tx_meta.text_frame
    tf_meta.word_wrap = True
    p_meta = tf_meta.paragraphs[0]
    p_meta.text = "• Summary of platform optimization, chatbot integration, and self-healing session architecture"
    p_meta.font.size = Pt(14)
    p_meta.font.color.rgb = LIGHT_TEXT
    p_meta.font.name = "Arial"
    p_meta.space_after = Pt(6)

    p_meta2 = tf_meta.add_paragraph()
    p_meta2.text = "• Prepared for presentation of core system enhancements"
    p_meta2.font.size = Pt(14)
    p_meta2.font.color.rgb = LIGHT_TEXT
    p_meta2.font.name = "Arial"

    # ==========================================
    # SLIDE 2: Project Milestones Overview
    # ==========================================
    slide_2 = prs.slides.add_slide(blank_layout)
    apply_background(slide_2)
    add_header(slide_2, "Development Roadmap Accomplishments", category="Executive Overview")

    # Three Grid Cards
    cards_data = [
        {"title": "1. Layout & Usability", "desc": "Bespoke three-column workspace layout widening the interface to 1600px grid width. Created space for chat, transcript, and summaries to prevent visual congestion on large viewports."},
        {"title": "2. Academic Assistant", "desc": "Integrated Q&A 'Ask Doubts' chatbot on the sidebar. Configured conversational context memory and LLM fallback routing (Gemini -> Groq Cloud -> Local Ollama)."},
        {"title": "3. Engine Reliability", "desc": "Fixed summary truncation bug in segment parsing. Implemented dual-storage cookie synchronization to resolve automatic redirects and logout bugs upon page reload."}
    ]

    for idx, card in enumerate(cards_data):
        left = Inches(0.8 + idx * 4.0)
        top = Inches(2.0)
        width = Inches(3.7)
        height = Inches(4.5)
        add_card(slide_2, left, top, width, height, border_color=CYAN if idx == 1 else VIOLET)

        # Title of Card
        tx = slide_2.shapes.add_textbox(left + Inches(0.2), top + Inches(0.2), width - Inches(0.4), Inches(0.8))
        tf = tx.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = card["title"]
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE if idx != 1 else CYAN
        p.font.name = "Arial"

        # Desc of Card
        tx_desc = slide_2.shapes.add_textbox(left + Inches(0.2), top + Inches(1.0), width - Inches(0.4), Inches(3.2))
        tf_desc = tx_desc.text_frame
        tf_desc.word_wrap = True
        p_desc = tf_desc.paragraphs[0]
        p_desc.text = card["desc"]
        p_desc.font.size = Pt(13)
        p_desc.font.color.rgb = LIGHT_TEXT
        p_desc.font.name = "Arial"
        p_desc.line_spacing = 1.25

    # ==========================================
    # SLIDE 3: Interactive Academic Chatbot
    # ==========================================
    slide_3 = prs.slides.add_slide(blank_layout)
    apply_background(slide_3)
    add_header(slide_3, "Real-Time Q&A: 'Ask Doubts' Chatbot")

    # Left Card: Description & Capabilities
    add_card(slide_3, Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_l = slide_3.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_l = tx_l.text_frame
    tf_l.word_wrap = True
    p_l = tf_l.paragraphs[0]
    p_l.text = "Features & Interface Highlights"
    p_l.font.size = Pt(20)
    p_l.font.bold = True
    p_l.font.color.rgb = CYAN
    p_l.font.name = "Arial"

    bullets_l = [
        "Interactive Sidebar: Embedded 'Ask Doubts' vertical tab.",
        "Quick suggestions chips: 'Summarize main idea', 'Explain core concepts', and 'What are key takeaways?'.",
        "Conversation memory: Context history tracks past 6 exchanges.",
        "Typing Indicator: Visual progress indicator added to chat flows."
    ]
    for pt in bullets_l:
        p_pt = tf_l.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    # Right Card: Backend & LLM Routing API
    add_card(slide_3, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_r = slide_3.shapes.add_textbox(Inches(7.1), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_r = tx_r.text_frame
    tf_r.word_wrap = True
    p_r = tf_r.paragraphs[0]
    p_r.text = "Backend & Fallback Architecture"
    p_r.font.size = Pt(20)
    p_r.font.bold = True
    p_r.font.color.rgb = WHITE
    p_r.font.name = "Arial"

    bullets_r = [
        "API Endpoint: Created /ask-doubt endpoint processing client requests.",
        "Routing Priority: Gemini API (Cloud) -> Fallback Groq Cloud API -> Offline local Ollama.",
        "Direct answering: Instructs model to answer question specifically based on the reference lecture transcript, avoiding generic summaries."
    ]
    for pt in bullets_r:
        p_pt = tf_r.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    # ==========================================
    # SLIDE 4: Spatial Design & Layout Optimization
    # ==========================================
    slide_4 = prs.slides.add_slide(blank_layout)
    apply_background(slide_4)
    add_header(slide_4, "Optimizing Layout & Spacing Congestion", category="UI / UX Enhancements")

    # Left Layout Card
    add_card(slide_4, Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5), border_color=CYAN)
    tx_layout_l = slide_4.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_layout_l = tx_layout_l.text_frame
    tf_layout_l.word_wrap = True
    p_ll = tf_layout_l.paragraphs[0]
    p_ll.text = "Spatial Changes & Width Expansion"
    p_ll.font.size = Pt(20)
    p_ll.font.bold = True
    p_ll.font.color.rgb = CYAN
    p_ll.font.name = "Arial"

    bullets_ll = [
        "Grid Expansion: Increased max-width of navbar and main dashboard wrapper from 1280px to 1600px.",
        "Bespoke Ratios: Configured 3-column grid structure:\n  - 240px: Tab Sidebar Menu\n  - 1fr (Wide): Summary, Notes, and Chatboard Workspace\n  - 400px: Sticky YouTube Player Widget",
        "Padding Tweaks: Shrunk padding of workspace panels to 24px to claim maximum horizontal text area."
    ]
    for pt in bullets_ll:
        p_pt = tf_layout_l.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    # Right Layout Card
    add_card(slide_4, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_layout_r = slide_4.shapes.add_textbox(Inches(7.1), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_layout_r = tx_layout_r.text_frame
    tf_layout_r.word_wrap = True
    p_lr = tf_layout_r.paragraphs[0]
    p_lr.text = "Chat & Visual Spacing Details"
    p_lr.font.size = Pt(20)
    p_lr.font.bold = True
    p_lr.font.color.rgb = WHITE
    p_lr.font.name = "Arial"

    bullets_lr = [
        "Chat Height: Extended Chat Container to 580px to show longer conversation log streams.",
        "Message Bubble Widths: Widened messages layout to 88% width for natural reading flow.",
        "Analytics Removal: Stripped non-functional Analytics elements and cleanly hidden them in the DOM to avoid JS runtime layout crashes."
    ]
    for pt in bullets_lr:
        p_pt = tf_layout_r.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    # ==========================================
    # SLIDE 5: Robust AI Summary Slicing & Parsing
    # ==========================================
    slide_5 = prs.slides.add_slide(blank_layout)
    apply_background(slide_5)
    add_header(slide_5, "Resolving Summary Truncation Bugs", category="Engine Debugging")

    # Left Summary Card
    add_card(slide_5, Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_sum_l = slide_5.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_sum_l = tx_sum_l.text_frame
    tf_sum_l.word_wrap = True
    p_sl = tf_sum_l.paragraphs[0]
    p_sl.text = "Root Cause Analysis"
    p_sl.font.size = Pt(20)
    p_sl.font.bold = True
    p_sl.font.color.rgb = WHITE
    p_sl.font.name = "Arial"

    bullets_sl = [
        "LLM Output Variations: Under fallback parsing, the manual parser searched for static terms like 'key concepts' or 'definitions' using standard substring find.",
        "Premature Truncation: If the AI output contained the word 'concepts' in the middle of a sentence, the parser split the string there, truncating the entire summary to a single line."
    ]
    for pt in bullets_sl:
        p_pt = tf_sum_l.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(10)

    # Right Summary Card
    add_card(slide_5, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_sum_r = slide_5.shapes.add_textbox(Inches(7.1), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_sum_r = tx_sum_r.text_frame
    tf_sum_r.word_wrap = True
    p_sr = tf_sum_r.paragraphs[0]
    p_sr.text = "Technical Solution"
    p_sr.font.size = Pt(20)
    p_sr.font.bold = True
    p_sr.font.color.rgb = CYAN
    p_sr.font.name = "Arial"

    bullets_sr = [
        "Flexible Regex splits: Splitting sections case-insensitively using regex matching optional markdown hashes around dividers.",
        "Intro Filter: Auto-discards introductory sentences generated by models rather than misaligning them as the summary.",
        "Heading-Anchored Fallback: Modified manual keyword parser to only search for keywords at the start of a line using multiline anchors (^). Bypasses paragraph text keywords successfully."
    ]
    for pt in bullets_sr:
        p_pt = tf_sum_r.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    # ==========================================
    # SLIDE 6: Double-Storage Session Persistence
    # ==========================================
    slide_6 = prs.slides.add_slide(blank_layout)
    apply_background(slide_6)
    add_header(slide_6, "Resilient Session Auth Guard on Reload", category="Security & Persistence")

    # Left Auth Card
    add_card(slide_6, Inches(0.8), Inches(2.0), Inches(5.6), Inches(4.5), border_color=VIOLET)
    tx_auth_l = slide_6.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_auth_l = tx_auth_l.text_frame
    tf_auth_l.word_wrap = True
    p_al = tf_auth_l.paragraphs[0]
    p_al.text = "Reload Logout Problem"
    p_al.font.size = Pt(20)
    p_al.font.bold = True
    p_al.font.color.rgb = WHITE
    p_al.font.name = "Arial"

    bullets_al = [
        "Volatile LocalStorage: In sandboxed web previews or iframe environments (like the IDE workspace), reloading index.html would clear or partition localStorage.",
        "Automatic Redirect: The client-side Auth Guard evaluated the empty value and instantly redirected users back to the login screen (/)."
    ]
    for pt in bullets_al:
        p_pt = tf_auth_l.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(10)

    # Right Auth Card
    add_card(slide_6, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.5), border_color=CYAN)
    tx_auth_r = slide_6.shapes.add_textbox(Inches(7.1), Inches(2.2), Inches(5.2), Inches(4.1))
    tf_auth_r = tx_auth_r.text_frame
    tf_auth_r.word_wrap = True
    p_ar = tf_auth_r.paragraphs[0]
    p_ar.text = "Double-Storage Backup System"
    p_ar.font.size = Pt(20)
    p_ar.font.bold = True
    p_ar.font.color.rgb = CYAN
    p_ar.font.name = "Arial"

    bullets_ar = [
        "Lax Cookie Backup: Integrated cookie storage for auth state (eduscribe_logged_in) and user profile information.",
        "Auto-Healing sync: If localStorage is lost on refresh, it automatically restores keys using cookies. If cookies are cleared, it re-syncs from localStorage.",
        "Clean Sign-out: Ensures logoutUser() purges both storage mechanisms (localStorage keys + cookies) completely."
    ]
    for pt in bullets_ar:
        p_pt = tf_auth_r.add_paragraph()
        p_pt.text = "• " + pt
        p_pt.font.size = Pt(13)
        p_pt.font.color.rgb = LIGHT_TEXT
        p_pt.font.name = "Arial"
        p_pt.space_before = Pt(8)

    prs.save("EduScribe_Project_Summary.pptx")
    print("Presentation saved successfully as EduScribe_Project_Summary.pptx!")

if __name__ == "__main__":
    create_presentation()
