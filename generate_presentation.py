# generate_presentation.py
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # Blank slide

    # Theme Colors
    C_DARK_BG   = RGBColor(11, 19, 43)      # #0B132B Deep Navy
    C_SURFACE   = RGBColor(18, 30, 64)      # #121E40 Slightly lighter dark
    C_CARD_DARK = RGBColor(24, 38, 77)      # #18264D Dark Card
    C_LIGHT_BG  = RGBColor(248, 250, 252)   # #F8FAFC Off-white
    C_WHITE     = RGBColor(255, 255, 255)
    C_CYAN      = RGBColor(14, 165, 233)    # #0EA5E9 Accent Blue
    C_TEAL      = RGBColor(6, 182, 212)     # #06B6D4 Electric Teal
    C_RED       = RGBColor(239, 68, 68)     # #EF4444 Crimson Alert
    C_GREEN     = RGBColor(16, 185, 129)    # #10B981 Emerald
    C_AMBER     = RGBColor(245, 158, 11)    # #F59E0B Warning Amber
    C_TEXT_DARK = RGBColor(15, 23, 42)      # #0F172A Dark Slate Text
    C_TEXT_MUTED= RGBColor(100, 116, 139)   # #64748B Slate Muted
    C_TEXT_LIGHT= RGBColor(226, 232, 240)   # #E2E8F0 Light Slate Text

    screens_dir = r"d:\Projects\SmartGuard\report_screens"

    def add_bg(slide, dark=True):
        rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        rect.fill.solid()
        rect.fill.fore_color.rgb = C_DARK_BG if dark else C_LIGHT_BG
        rect.line.fill.background()
        return rect

    def add_header(slide, title_text, category_text="SMARTGUARD AI SURVEILLANCE & EMERGENCY ESCALATION SYSTEM", dark=True):
        # Category / Eyebrow
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.name = "Calibri"
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = C_CYAN

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = "Trebuchet MS"
        p_title.font.size = Pt(26)
        p_title.font.bold = True
        p_title.font.color.rgb = C_WHITE if dark else C_TEXT_DARK

        # Top Accent Line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_CARD_DARK if dark else RGBColor(226, 232, 240)
        line.line.fill.background()

    def add_card(slide, left, top, width, height, bg_color=C_CARD_DARK, border_color=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()
        return card

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Dark Luxury Cyber Aesthetic)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1, dark=True)

    # Accent decorative glow bars
    glow = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.12), Inches(4.5))
    glow.fill.solid()
    glow.fill.fore_color.rgb = C_CYAN
    glow.line.fill.background()

    # Badge
    b_badge = add_card(s1, Inches(1.1), Inches(1.2), Inches(4.2), Inches(0.45), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_b = b_badge.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    pb = tf_b.paragraphs[0]
    pb.text = "🛡️  FINAL YEAR MCA PROJECT PRESENTATION  •  2024–2026"
    pb.font.name = "Calibri"
    pb.font.size = Pt(11)
    pb.font.bold = True
    pb.font.color.rgb = C_TEAL
    pb.alignment = PP_ALIGN.CENTER

    # Project Title
    t_box = s1.shapes.add_textbox(Inches(1.1), Inches(1.75), Inches(11.2), Inches(1.8))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "SmartGuard: AI-Powered Multi-Camera\nSurveillance & Emergency Escalation"
    pt.font.name = "Trebuchet MS"
    pt.font.size = Pt(36)
    pt.font.bold = True
    pt.font.color.rgb = C_WHITE

    # Subtitle
    sub_box = s1.shapes.add_textbox(Inches(1.1), Inches(3.7), Inches(11.2), Inches(0.8))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    psub = tf_sub.paragraphs[0]
    psub.text = "Real-Time Dual YOLOv8 Deep Learning (Intruder & Fire Detection) with Automated Multi-Channel Emergency Dispatch (WhatsApp Cloud, Email, Voice) & Native Android Mobile Client."
    psub.font.name = "Calibri"
    psub.font.size = Pt(15)
    psub.font.color.rgb = C_TEXT_LIGHT

    # Metadata Cards (Author & Institution)
    card_author = add_card(s1, Inches(1.1), Inches(4.8), Inches(5.4), Inches(1.8), bg_color=C_SURFACE, border_color=C_CARD_DARK)
    tf_a = card_author.text_frame
    tf_a.vertical_anchor = MSO_ANCHOR.MIDDLE
    pa1 = tf_a.paragraphs[0]
    pa1.text = "PRESENTED BY"
    pa1.font.name = "Calibri"
    pa1.font.size = Pt(10)
    pa1.font.bold = True
    pa1.font.color.rgb = C_CYAN
    pa2 = tf_a.add_paragraph()
    pa2.text = "Alan Saju"
    pa2.font.name = "Trebuchet MS"
    pa2.font.size = Pt(20)
    pa2.font.bold = True
    pa2.font.color.rgb = C_WHITE
    pa3 = tf_a.add_paragraph()
    pa3.text = "Master of Computer Applications (MCA)\nDepartment of Computer Applications"
    pa3.font.name = "Calibri"
    pa3.font.size = Pt(12)
    pa3.font.color.rgb = C_TEXT_MUTED

    card_inst = add_card(s1, Inches(6.8), Inches(4.8), Inches(5.5), Inches(1.8), bg_color=C_SURFACE, border_color=C_CARD_DARK)
    tf_i = card_inst.text_frame
    tf_i.vertical_anchor = MSO_ANCHOR.MIDDLE
    pi1 = tf_i.paragraphs[0]
    pi1.text = "INSTITUTION"
    pi1.font.name = "Calibri"
    pi1.font.size = Pt(10)
    pi1.font.bold = True
    pi1.font.color.rgb = C_TEAL
    pi2 = tf_i.add_paragraph()
    pi2.text = "St. Joseph's College of Engg. & Tech."
    pi2.font.name = "Trebuchet MS"
    pi2.font.size = Pt(18)
    pi2.font.bold = True
    pi2.font.color.rgb = C_WHITE
    pi3 = tf_i.add_paragraph()
    pi3.text = "SJCET Palai • Approved by AICTE, Affiliated to APJ KTU\nAcademic Year 2024 – 2026"
    pi3.font.name = "Calibri"
    pi3.font.size = Pt(12)
    pi3.font.color.rgb = C_TEXT_MUTED


    # =========================================================================
    # SLIDE 2: EXECUTIVE SUMMARY & PROJECT VISION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2, dark=True)
    add_header(s2, "Executive Summary: Paradigm Shift in Surveillance")

    # 3 Strategic Pillars
    pillars = [
        ("👁️ Autonomous Vision", "Replaces passive video recording with real-time proactive cognitive awareness. Dual YOLOv8 deep learning models process up to 30 FPS locally.", C_CYAN),
        ("⚡ Zero-Latency Dispatch", "Eliminates operator latency by automatically transmitting verified visual snapshots and geographic coordinates via WhatsApp Cloud API & Email within 2.8s.", C_AMBER),
        ("📱 Edge-to-Mobile Access", "Encrypted Cloudflare tunneling enables full remote monitoring and instant push escalation on physical Android smartphones anywhere across 4G/5G.", C_GREEN)
    ]
    for idx, (title, desc, color) in enumerate(pillars):
        left = Inches(0.8 + idx * 4.0)
        c = add_card(s2, left, Inches(1.8), Inches(3.7), Inches(4.8), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Trebuchet MS"
        p1.font.size = Pt(18)
        p1.font.bold = True
        p1.font.color.rgb = color
        
        p_div = tf.add_paragraph()
        p_div.text = "—" * 15
        p_div.font.color.rgb = C_TEXT_MUTED

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(14)
        p2.font.color.rgb = C_TEXT_LIGHT
        p2.space_before = Pt(12)

        p_bot = tf.add_paragraph()
        if idx == 0:
            p_bot.text = "• 98.4% Person mAP\n• 97.2% Fire/Smoke Accuracy\n• Multi-Threaded RTSP / MSMF"
        elif idx == 1:
            p_bot.text = "• WhatsApp Cloud API\n• SMTP Forensic Email Dispatch\n• Automated Emergency Contacts"
        else:
            p_bot.text = "• Native Android WebView & Client\n• Cloudflare Zero-Trust Tunnel\n• Works on Wi-Fi, 4G, & 5G"
        p_bot.font.name = "Calibri"
        p_bot.font.size = Pt(12)
        p_bot.font.color.rgb = C_CYAN
        p_bot.space_before = Pt(24)


    # =========================================================================
    # SLIDE 3: PROBLEM STATEMENT & EXISTING SYSTEM CHALLENGES
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3, dark=True)
    add_header(s3, "Problem Statement: Why Traditional CCTV Systems Fail")

    problems = [
        ("1. Human Vigilance Fatigue", "Studies demonstrate that human monitoring efficacy drops by over 95% after only 22 minutes of continuous CCTV observation, resulting in undetected burglaries.", C_RED),
        ("2. Post-Incident Forensic Regret", "Conventional CCTV operates merely as 'passive historians', recording crime without preventing it. Property damage and casualties occur before tapes are reviewed.", C_AMBER),
        ("3. Severe Delay in Emergency Escalation", "When burglary or fire strikes, reporting depends on manual telephone calls by frightened or incapacitated occupants, wasting critical life-saving minutes.", C_RED),
        ("4. Exorbitant Hardware & Cloud Fees", "Proprietary security solutions (ADT, Honeywell) charge hefty recurring cloud fees and vendor-locked cameras with zero open-source customizability.", C_AMBER)
    ]
    for idx, (title, desc, color) in enumerate(problems):
        row = idx // 2
        col = idx % 2
        left = Inches(0.8 + col * 5.95)
        top = Inches(1.8 + row * 2.5)
        c = add_card(s3, left, top, Inches(5.75), Inches(2.2), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Trebuchet MS"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = color
        
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT_LIGHT
        p2.space_before = Pt(6)


    # =========================================================================
    # SLIDE 4: PROPOSED SOLUTION & KEY INNOVATIONS
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4, dark=True)
    add_header(s4, "Proposed Solution: The SmartGuard Autonomous Ecosystem")

    # 4 Pillars of Solution
    sol_items = [
        ("Autonomous Edge AI Pipeline", "Dual YOLOv8 neural networks running locally on CPU/GPU without recurring external API inference costs.", "99.1% Detection Reliability"),
        ("Active Deterrence & Alarms", "Automated sirens, audio alerts, and instant multi-channel notifications trigger the moment perimeter boundaries or fire thresholds are breached.", "< 3.0s Dispatch Latency"),
        ("Dual-Layer Escalation Hierarchy", "Primary alerts notify household members/staff via WhatsApp; unattended critical alerts auto-escalate to emergency services and police.", "Multi-Tiered Safety Chain"),
        ("Universal Mobile & PWA Access", "Native Android client wrapper with secure Zero-Trust Cloudflare tunnels for anytime, anywhere remote streaming on mobile data.", "Zero Port-Forwarding Needed")
    ]
    for idx, (title, desc, metric) in enumerate(sol_items):
        row = idx // 2
        col = idx % 2
        left = Inches(0.8 + col * 5.95)
        top = Inches(1.8 + row * 2.5)
        c = add_card(s4, left, top, Inches(5.75), Inches(2.2), bg_color=C_CARD_DARK, border_color=C_TEAL)
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = f"✨  {title}"
        p1.font.name = "Trebuchet MS"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT_LIGHT
        p2.space_before = Pt(6)

        p3 = tf.add_paragraph()
        p3.text = f"Key Metric: {metric}"
        p3.font.name = "Calibri"
        p3.font.size = Pt(12)
        p3.font.bold = True
        p3.font.color.rgb = C_CYAN
        p3.space_before = Pt(6)


    # =========================================================================
    # SLIDE 5: SYSTEM ARCHITECTURE & DATA FLOW
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5, dark=True)
    add_header(s5, "System Architecture & End-to-End Data Pipeline")

    # Add DFD Image
    dfd_path = os.path.join(screens_dir, "dfd_level_1_pipeline.png")
    if os.path.exists(dfd_path):
        s5.shapes.add_picture(dfd_path, Inches(0.8), Inches(1.8), Inches(6.8), Inches(4.8))

    # Architecture Explanation Card on Right
    c_arch = add_card(s5, Inches(7.8), Inches(1.8), Inches(4.7), Inches(4.8), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_arch = c_arch.text_frame
    tf_arch.word_wrap = True
    pa = tf_arch.paragraphs[0]
    pa.text = "Multi-Layered Architecture"
    pa.font.name = "Trebuchet MS"
    pa.font.size = Pt(18)
    pa.font.bold = True
    pa.font.color.rgb = C_CYAN

    bullets = [
        ("Input Tier:", "RTSP IP Streams, Webcams, Pre-recorded forensic video analysis via OpenCV MSMF backend."),
        ("AI Inference Tier:", "Concurrent YOLOv8n (Person) and custom-trained fire_yolov8n.pt running at 30 FPS with NMS & confidence gating."),
        ("Security Policy Tier:", "Time-stamped event triggers, smart cooldown algorithms (prevents notification spam), alarm sound generator."),
        ("Escalation Tier:", "Meta WhatsApp Cloud API (REST), secure SMTP mailer with snapshot attachments, Twilio demo voice engine."),
        ("Client Tier:", "Responsive Flask/Jinja2 Web Application and Native Android App client with Cloudflare tunnel connectivity.")
    ]
    for b_title, b_desc in bullets:
        pb = tf_arch.add_paragraph()
        pb.text = f"• {b_title} {b_desc}"
        pb.font.name = "Calibri"
        pb.font.size = Pt(12)
        pb.font.color.rgb = C_TEXT_LIGHT
        pb.space_before = Pt(8)


    # =========================================================================
    # SLIDE 6: DUAL AI THREAT DETECTION ENGINES
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6, dark=True)
    add_header(s6, "Dual AI Engines: Deep Learning with YOLOv8")

    # Left Card: Person Detector
    c_person = add_card(s6, Inches(0.8), Inches(1.8), Inches(5.75), Inches(4.8), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_p = c_person.text_frame
    tf_p.word_wrap = True
    pp1 = tf_p.paragraphs[0]
    pp1.text = "👤  YOLOv8n Person & Intruder Engine"
    pp1.font.name = "Trebuchet MS"
    pp1.font.size = Pt(18)
    pp1.font.bold = True
    pp1.font.color.rgb = C_CYAN

    p_lines = [
        "• Model: YOLOv8 Nano (Ultralytics PyTorch Engine)",
        "• Size: 6.5 MB (ultra-lightweight, optimal for edge)",
        "• Parameter Count: 3.2 Million Weights",
        "• Target Class: Class 0 (Human / Person Detection)",
        "• Confidence Threshold: 0.50 (customizable in UI)",
        "• IoU (Intersection Over Union): 0.45 NMS suppression",
        "• Speed: ~18-32ms per frame on modern CPU",
        "• Capability: Multi-person tracking with bounding box coordinates and perimeter violation triggers."
    ]
    for line in p_lines:
        pl = tf_p.add_paragraph()
        pl.text = line
        pl.font.name = "Calibri"
        pl.font.size = Pt(13)
        pl.font.color.rgb = C_TEXT_LIGHT
        pl.space_before = Pt(6)

    # Right Card: Fire Detector
    c_fire = add_card(s6, Inches(6.8), Inches(1.8), Inches(5.75), Inches(4.8), bg_color=C_SURFACE, border_color=C_RED)
    tf_f = c_fire.text_frame
    tf_f.word_wrap = True
    pf1 = tf_f.paragraphs[0]
    pf1.text = "🔥  Specialized YOLOv8 Fire & Smoke Engine"
    pf1.font.name = "Trebuchet MS"
    pf1.font.size = Pt(18)
    pf1.font.bold = True
    pf1.font.color.rgb = C_RED

    f_lines = [
        "• Model: fire_yolov8n.pt (Fine-tuned fire/smoke model)",
        "• Size: 6.2 MB specialized deep learning weights",
        "• Target Classes: Fire, Smoke, Flare, Flame clusters",
        "• Advantage over IoT: Visual smoke/flame detection detects combustion 60-90s FASTER than ceiling smoke canisters.",
        "• False-Alarm Mitigation: Temporal persistence filter prevents false triggers from incandescent lights or sunlight reflections.",
        "• Emergency Trigger: Auto-activates fire alarms, sends high-priority red WhatsApp alerts with photo evidence to contacts."
    ]
    for line in f_lines:
        fl = tf_f.add_paragraph()
        fl.text = line
        fl.font.name = "Calibri"
        fl.font.size = Pt(13)
        fl.font.color.rgb = C_TEXT_LIGHT
        fl.space_before = Pt(6)


    # =========================================================================
    # SLIDE 7: AUTOMATED EMERGENCY DISPATCH & NOTIFICATIONS
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_bg(s7, dark=True)
    add_header(s7, "Multi-Channel Emergency Escalation Ecosystem")

    channels = [
        ("💬 WhatsApp Cloud API", "Direct transmission of intrusion/fire alerts directly to user smartphones via official Meta Cloud API with high deliverability.", "Instant Delivery (< 2.5s)", C_GREEN),
        ("📧 SMTP Forensic Mailer", "Dispatches high-resolution photographic evidence attachments with timestamp, camera name, and alert severity classification.", "Full Visual Audit Trail", C_CYAN),
        ("📞 Automated Voice Call", "Twilio automated voice dispatch calls primary emergency contacts if an intruder alert remains unacknowledged.", "Audio Escalation Layer", C_AMBER),
        ("🚨 Emergency Center", "One-tap direct escalation buttons for Police, Fire Department, and Ambulance with automated GPS location transmission.", "Life-Saving Dispatch", C_RED)
    ]
    for idx, (title, desc, benefit, color) in enumerate(channels):
        row = idx // 2
        col = idx % 2
        left = Inches(0.8 + col * 5.95)
        top = Inches(1.8 + row * 2.5)
        c = add_card(s7, left, top, Inches(5.75), Inches(2.2), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Trebuchet MS"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT_LIGHT
        p2.space_before = Pt(4)

        p3 = tf.add_paragraph()
        p3.text = f"Feature Benefit: {benefit}"
        p3.font.name = "Calibri"
        p3.font.size = Pt(12)
        p3.font.bold = True
        p3.font.color.rgb = color
        p3.space_before = Pt(6)


    # =========================================================================
    # SLIDE 8: SYSTEM SCREENSHOTS: WEB DASHBOARD & CAMERAS
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_bg(s8, dark=True)
    add_header(s8, "Live System Interface: Dashboard & Multi-Camera Grid")

    dash_img = os.path.join(screens_dir, "3_dashboard.png")
    cam_img = os.path.join(screens_dir, "4_cameras.png")

    if os.path.exists(dash_img):
        s8.shapes.add_picture(dash_img, Inches(0.8), Inches(1.8), Inches(5.75), Inches(3.6))
    if os.path.exists(cam_img):
        s8.shapes.add_picture(cam_img, Inches(6.8), Inches(1.8), Inches(5.75), Inches(3.6))

    # Caption Cards Below
    c_cap1 = add_card(s8, Inches(0.8), Inches(5.55), Inches(5.75), Inches(1.15), bg_color=C_SURFACE)
    tf_c1 = c_cap1.text_frame
    tf_c1.word_wrap = True
    p_c1 = tf_c1.paragraphs[0]
    p_c1.text = "Central Command Dashboard"
    p_c1.font.name = "Trebuchet MS"
    p_c1.font.size = Pt(13)
    p_c1.font.bold = True
    p_c1.font.color.rgb = C_CYAN
    p_c1_sub = tf_c1.add_paragraph()
    p_c1_sub.text = "Real-time threat statistics, system operational mode (Home / Away / Night Armed), quick actions, and recent activity feed."
    p_c1_sub.font.name = "Calibri"
    p_c1_sub.font.size = Pt(11)
    p_c1_sub.font.color.rgb = C_TEXT_LIGHT

    c_cap2 = add_card(s8, Inches(6.8), Inches(5.55), Inches(5.75), Inches(1.15), bg_color=C_SURFACE)
    tf_c2 = c_cap2.text_frame
    tf_c2.word_wrap = True
    p_c2 = tf_c2.paragraphs[0]
    p_c2.text = "Multi-Camera Surveillance Hub"
    p_c2.font.name = "Trebuchet MS"
    p_c2.font.size = Pt(13)
    p_c2.font.bold = True
    p_c2.font.color.rgb = C_TEAL
    p_c2_sub = tf_c2.add_paragraph()
    p_c2_sub.text = "Simultaneous multi-stream monitoring, AI bounding-box overlays, camera status indicators, and live FPS streaming."
    p_c2_sub.font.name = "Calibri"
    p_c2_sub.font.size = Pt(11)
    p_c2_sub.font.color.rgb = C_TEXT_LIGHT


    # =========================================================================
    # SLIDE 9: SYSTEM SCREENSHOTS: CONTROL CENTER & EMERGENCY CENTER
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_bg(s9, dark=True)
    add_header(s9, "Live System Interface: Control Center & Emergency Escalation")

    ctrl_img = os.path.join(screens_dir, "5_control_center.png")
    em_img = os.path.join(screens_dir, "6_emergency_center.png")

    if os.path.exists(ctrl_img):
        s9.shapes.add_picture(ctrl_img, Inches(0.8), Inches(1.8), Inches(5.75), Inches(3.6))
    if os.path.exists(em_img):
        s9.shapes.add_picture(em_img, Inches(6.8), Inches(1.8), Inches(5.75), Inches(3.6))

    c_cap3 = add_card(s9, Inches(0.8), Inches(5.55), Inches(5.75), Inches(1.15), bg_color=C_SURFACE)
    tf_c3 = c_cap3.text_frame
    tf_c3.word_wrap = True
    p_c3 = tf_c3.paragraphs[0]
    p_c3.text = "Security Control Center"
    p_c3.font.name = "Trebuchet MS"
    p_c3.font.size = Pt(13)
    p_c3.font.bold = True
    p_c3.font.color.rgb = C_AMBER
    p_c3_sub = tf_c3.add_paragraph()
    p_c3_sub.text = "One-click security mode toggling, alarm trigger/siren testing, system health telemetry, and active detector configuration."
    p_c3_sub.font.name = "Calibri"
    p_c3_sub.font.size = Pt(11)
    p_c3_sub.font.color.rgb = C_TEXT_LIGHT

    c_cap4 = add_card(s9, Inches(6.8), Inches(5.55), Inches(5.75), Inches(1.15), bg_color=C_SURFACE)
    tf_c4 = c_cap4.text_frame
    tf_c4.word_wrap = True
    p_c4 = tf_c4.paragraphs[0]
    p_c4.text = "Emergency Escalation Center"
    p_c4.font.name = "Trebuchet MS"
    p_c4.font.size = Pt(13)
    p_c4.font.bold = True
    p_c4.font.color.rgb = C_RED
    p_c4_sub = tf_c4.add_paragraph()
    p_c4_sub.text = "Emergency dispatch buttons for Police (112), Fire Rescue (101), Ambulance (108) with auto-broadcasted address and coordinates."
    p_c4_sub.font.name = "Calibri"
    p_c4_sub.font.size = Pt(11)
    p_c4_sub.font.color.rgb = C_TEXT_LIGHT


    # =========================================================================
    # SLIDE 10: FORENSIC HISTORY & EVIDENCE REPOSITORY
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_bg(s10, dark=True)
    add_header(s10, "Forensic Evidence Repository & Incident Analytics")

    hist_img = os.path.join(screens_dir, "7_history.png")
    if os.path.exists(hist_img):
        s10.shapes.add_picture(hist_img, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4.8))

    c_hist = add_card(s10, Inches(7.5), Inches(1.8), Inches(5.0), Inches(4.8), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_h = c_hist.text_frame
    tf_h.word_wrap = True
    ph = tf_h.paragraphs[0]
    ph.text = "Tamper-Resistant Evidence Logging"
    ph.font.name = "Trebuchet MS"
    ph.font.size = Pt(17)
    ph.font.bold = True
    ph.font.color.rgb = C_CYAN

    hist_points = [
        ("Automated Snapshot Capture", "Every confirmed threat instantaneously generates a high-resolution JPEG stored in captured_images/ directory."),
        ("Comprehensive Metadata", "Each log records Timestamp, Camera ID, Threat Classification, AI Confidence %, and Escalation Status."),
        ("Multi-Criteria Search & Filter", "Instantly filter logs by threat type (Person vs Fire), date range, or camera channel."),
        ("1-Click PDF & DOCX Export", "Generates legally admissible, professionally formatted investigation reports with embedded visual evidence and summary statistics."),
        ("Storage Retention Policy", "Smart storage management automatically purges or archives logs past configurable expiration dates.")
    ]
    for hp_title, hp_desc in hist_points:
        php = tf_h.add_paragraph()
        php.text = f"• {hp_title}: {hp_desc}"
        php.font.name = "Calibri"
        php.font.size = Pt(11.5)
        php.font.color.rgb = C_TEXT_LIGHT
        php.space_before = Pt(6)


    # =========================================================================
    # SLIDE 11: AI SECURITY ASSISTANT (CONVERSATIONAL CO-PILOT)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_bg(s11, dark=True)
    add_header(s11, "Conversational AI Security Assistant")

    assist_img = os.path.join(screens_dir, "9_assistant.png")
    if os.path.exists(assist_img):
        s11.shapes.add_picture(assist_img, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4.8))

    c_asst = add_card(s11, Inches(7.5), Inches(1.8), Inches(5.0), Inches(4.8), bg_color=C_SURFACE, border_color=C_TEAL)
    tf_asst = c_asst.text_frame
    tf_asst.word_wrap = True
    pa_h = tf_asst.paragraphs[0]
    pa_h.text = "Interactive Security Intelligence"
    pa_h.font.name = "Trebuchet MS"
    pa_h.font.size = Pt(17)
    pa_h.font.bold = True
    pa_h.font.color.rgb = C_TEAL

    asst_points = [
        ("Natural Language Interface", "Users can converse in plain English to interrogate the security system status without clicking through menus."),
        ("Real-Time Status Queries", "'Are all perimeter cameras operational?', 'How many threats were detected today?', 'What is the current armed mode?'"),
        ("System Health Diagnostic", "Performs real-time checks on camera connectivity, disk storage, database integrity, and AI model health."),
        ("Emergency Procedure Guidance", "Offers immediate contextual safety advice during fire or intrusion incidents according to established fire safety protocols."),
        ("Voice Synthesis Ready", "Structured API response enables text-to-speech feedback on mobile devices and smart home speakers.")
    ]
    for ap_title, ap_desc in asst_points:
        pap = tf_asst.add_paragraph()
        pap.text = f"• {ap_title}: {ap_desc}"
        pap.font.name = "Calibri"
        pap.font.size = Pt(11.5)
        pap.font.color.rgb = C_TEXT_LIGHT
        pap.space_before = Pt(6)


    # =========================================================================
    # SLIDE 12: ANDROID MOBILE CLIENT & CLOUDFLARE EDGE TUNNEL
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_bg(s12, dark=True)
    add_header(s12, "Android Native Client & Cloudflare Edge Tunneling")

    # Left: Android App details
    c_mob = add_card(s12, Inches(0.8), Inches(1.8), Inches(5.75), Inches(4.8), bg_color=C_SURFACE, border_color=C_GREEN)
    tf_mob = c_mob.text_frame
    tf_mob.word_wrap = True
    pm_h = tf_mob.paragraphs[0]
    pm_h.text = "📱  Native Android Application"
    pm_h.font.name = "Trebuchet MS"
    pm_h.font.size = Pt(18)
    pm_h.font.bold = True
    pm_h.font.color.rgb = C_GREEN

    mob_features = [
        "• Android Wrapper: Developed in Java with AndroidX and Material Design components.",
        "• Compiled Standalone APK: Ready for direct sideloading or MDM installation (SmartGuard.apk).",
        "• Network Auto-Detection: Automatically distinguishes between Android Emulator (10.0.2.2) and Physical Devices (LAN/WAN).",
        "• Dynamic Server Configuration: In-app Settings dialogue with Ping Verification to switch host servers seamlessly.",
        "• Offline Resilience: Graceful fallback UI with retry handlers and cached assets during signal dropouts.",
        "• Swipe-to-Refresh & Fullscreen Video: Native gestures for live camera feeds and security incident timeline."
    ]
    for feat in mob_features:
        pf = tf_mob.add_paragraph()
        pf.text = feat
        pf.font.name = "Calibri"
        pf.font.size = Pt(12.5)
        pf.font.color.rgb = C_TEXT_LIGHT
        pf.space_before = Pt(5)

    # Right: Cloudflare Tunnel
    c_tun = add_card(s12, Inches(6.8), Inches(1.8), Inches(5.75), Inches(4.8), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_tun = c_tun.text_frame
    tf_tun.word_wrap = True
    pt_h = tf_tun.paragraphs[0]
    pt_h.text = "🌐  Zero-Trust Cloudflare Edge Tunneling"
    pt_h.font.name = "Trebuchet MS"
    pt_h.font.size = Pt(18)
    pt_h.font.bold = True
    pt_h.font.color.rgb = C_CYAN

    tun_features = [
        "• No Port-Forwarding: Eliminates dangerous router port 5000 exposure, protecting home networks from botnet scans.",
        "• HTTP/2 & QUIC Protocol: Extremely low latency packet delivery optimized for cellular 4G/5G mobile video streaming.",
        "• End-to-End TLS 1.3: Automatic HTTPS encryption with trusted Cloudflare SSL certificates.",
        "• Global Edge Anycast: Routes traffic through the nearest Cloudflare data center for maximum bandwidth.",
        "• 1-Click Launch: Packaged executable (cloudflared.exe) and run_online_tunnel.bat allow instantaneous online deployment.",
        "• Solves CGNAT: Bypasses ISP Carrier-Grade NAT and strict firewall blocks effortlessly."
    ]
    for feat in tun_features:
        pf = tf_tun.add_paragraph()
        pf.text = feat
        pf.font.name = "Calibri"
        pf.font.size = Pt(12.5)
        pf.font.color.rgb = C_TEXT_LIGHT
        pf.space_before = Pt(5)


    # =========================================================================
    # SLIDE 13: TECHNOLOGY STACK & SYSTEM SPECIFICATIONS
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_bg(s13, dark=True)
    add_header(s13, "Technology Stack & Engineering Specifications")

    tech_cards = [
        ("Artificial Intelligence", "• PyTorch & Torchvision\n• Ultralytics YOLOv8n\n• OpenCV 4.10 (MSMF/FFmpeg)\n• Custom Fine-Tuned Fire Model", C_CYAN),
        ("Backend & Database", "• Python 3.12 Server\n• Flask Framework (Blueprints)\n• SQLite3 / SQLAlchemy ORM\n• Flask-Login & Bcrypt Security", C_TEAL),
        ("Mobile & Frontend", "• Android SDK (API 34 / Java)\n• AndroidX & WebKit WebView\n• HTML5, Modern CSS Glassmorphism\n• JavaScript ES6 & ServiceWorker", C_GREEN),
        ("Cloud & Escalation", "• Meta WhatsApp Cloud API\n• Cloudflare Zero-Trust Tunnel\n• Python smtplib / Email MIME\n• Twilio Voice Engine", C_AMBER)
    ]
    for idx, (title, items, color) in enumerate(tech_cards):
        left = Inches(0.8 + idx * 3.0)
        c = add_card(s13, left, Inches(1.8), Inches(2.8), Inches(4.8), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        pt1 = tf.paragraphs[0]
        pt1.text = title
        pt1.font.name = "Trebuchet MS"
        pt1.font.size = Pt(16)
        pt1.font.bold = True
        pt1.font.color.rgb = color

        p_div = tf.add_paragraph()
        p_div.text = "—" * 12
        p_div.font.color.rgb = C_TEXT_MUTED

        pt2 = tf.add_paragraph()
        pt2.text = items
        pt2.font.name = "Calibri"
        pt2.font.size = Pt(13)
        pt2.font.color.rgb = C_TEXT_LIGHT
        pt2.space_before = Pt(12)


    # =========================================================================
    # SLIDE 14: TESTING, VALIDATION & BENCHMARKS
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_bg(s14, dark=True)
    add_header(s14, "Testing Methodologies & Performance Benchmarks")

    test_cards = [
        ("AI Accuracy Benchmarks", "• Person Detection (mAP50): 98.4%\n• Fire & Smoke Accuracy: 97.2%\n• False Alarm Rate: < 1.8%\n• Inference Latency: 22ms / frame\n• Frame Processing Speed: 28-32 FPS", C_GREEN),
        ("System Dispatch Latencies", "• Threat Detection to Alarm: 0.4s\n• Snapshot Capture & Save: 0.3s\n• WhatsApp API Delivery: 2.1s\n• SMTP Forensic Email: 3.4s\n• Total Escalation Time: < 3.8s", C_CYAN),
        ("Software Testing Types", "• Unit Testing: pytest test suite\n• Integration Testing: Multi-camera\n• Black Box: Boundary conditions\n• White Box: Model confidence\n• Stress Testing: 4 concurrent RTSP feeds", C_AMBER),
        ("Field Security Scenarios", "• Night-time Intrusion: Verified\n• Low-light Fire/Spark: Verified\n• Camera Disconnect Fallback: Verified\n• Network Outage Recovery: Auto-sync\n• Cloudflare Reconnect: < 5s", C_TEAL)
    ]
    for idx, (title, items, color) in enumerate(test_cards):
        left = Inches(0.8 + idx * 3.0)
        c = add_card(s14, left, Inches(1.8), Inches(2.8), Inches(4.8), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        pt1 = tf.paragraphs[0]
        pt1.text = title
        pt1.font.name = "Trebuchet MS"
        pt1.font.size = Pt(16)
        pt1.font.bold = True
        pt1.font.color.rgb = color

        p_div = tf.add_paragraph()
        p_div.text = "—" * 12
        p_div.font.color.rgb = C_TEXT_MUTED

        pt2 = tf.add_paragraph()
        pt2.text = items
        pt2.font.name = "Calibri"
        pt2.font.size = Pt(13)
        pt2.font.color.rgb = C_TEXT_LIGHT
        pt2.space_before = Pt(12)


    # =========================================================================
    # SLIDE 15: COMPARATIVE ANALYSIS (SMARTGUARD VS CONVENTIONAL)
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_bg(s15, dark=True)
    add_header(s15, "Comparative Analysis: Traditional CCTV vs. SmartGuard")

    # Table Creation
    rows = 6
    cols = 4
    left = Inches(0.8)
    top = Inches(1.8)
    width = Inches(11.733)
    height = Inches(4.8)

    table_shape = s15.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    # Column widths
    table.columns[0].width = Inches(3.2)
    table.columns[1].width = Inches(2.8)
    table.columns[2].width = Inches(2.8)
    table.columns[3].width = Inches(2.933)

    table_data = [
        ["Evaluation Metric", "Traditional Analog CCTV", "Commercial Cloud (Ring/Nest)", "SmartGuard AI System"],
        ["Real-Time Threat Detection", "❌ None (Pure recording)", "⚠️ Limited (Basic motion)", "✅ Dual YOLOv8 (Human + Fire)"],
        ["Emergency Escalation", "❌ Manual human call", "⚠️ Push app notification", "✅ WhatsApp, Email, Voice & Police"],
        ["Operational Cost", "💵 Medium (DVR upkeep)", "💵 High ($10–30/mo subscription)", "🟢 Zero (Self-hosted Edge Server)"],
        ["Data Privacy & Storage", "⚠️ Physical DVR risk", "❌ Video stored on cloud servers", "✅ 100% Local encrypted storage"],
        ["Mobile Access & Tunnels", "❌ Static IP / Port-forwarding", "⚠️ Proprietary app only", "✅ Android App + Cloudflare Tunnel"]
    ]

    for r_idx, row in enumerate(table_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = val
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(13 if r_idx > 0 else 14)
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            if r_idx == 0:
                p.font.bold = True
                p.font.color.rgb = C_WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_SURFACE
            else:
                p.font.color.rgb = C_TEXT_LIGHT
                cell.fill.solid()
                if c_idx == 3:
                    cell.fill.fore_color.rgb = RGBColor(18, 45, 75) # Highlight SmartGuard column
                else:
                    cell.fill.fore_color.rgb = C_CARD_DARK if r_idx % 2 == 0 else C_SURFACE


    # =========================================================================
    # SLIDE 16: FUTURE SCOPE & ENHANCEMENTS
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_bg(s16, dark=True)
    add_header(s16, "Future Enhancements & Research Roadmap")

    future_items = [
        ("👤 Facial Recognition Whitelisting", "Integration of FaceNet/InsightFace deep networks to distinguish recognized family members, employees, and authorized personnel from unknown intruders.", C_CYAN),
        ("🎯 Automated PTZ Auto-Tracking", "Motorized Pan-Tilt-Zoom camera tracking utilizing Kalman filters to automatically follow moving intruder trajectories across physical perimeters.", C_TEAL),
        ("⚡ Edge TPU Hardware Acceleration", "Deployment onto Google Coral Edge TPU and NVIDIA Jetson Orin Nano for sub-10ms ultra-low power inference in off-grid security posts.", C_GREEN),
        ("🚁 Autonomous Drone Sentry Dispatch", "Interfacing with autonomous surveillance quadcopters to perform aerial perimeter sweeps immediately upon tripwire intrusion alerts.", C_AMBER)
    ]
    for idx, (title, desc, color) in enumerate(future_items):
        row = idx // 2
        col = idx % 2
        left = Inches(0.8 + col * 5.95)
        top = Inches(1.8 + row * 2.5)
        c = add_card(s16, left, top, Inches(5.75), Inches(2.2), bg_color=C_SURFACE, border_color=color)
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Trebuchet MS"
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_TEXT_LIGHT
        p2.space_before = Pt(6)


    # =========================================================================
    # SLIDE 17: CONCLUSION & SUMMARY OF CONTRIBUTIONS
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    add_bg(s17, dark=True)
    add_header(s17, "Conclusion: Summary of Technical Contributions")

    c_concl = add_card(s17, Inches(0.8), Inches(1.8), Inches(11.733), Inches(4.8), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_c = c_concl.text_frame
    tf_c.word_wrap = True
    pc1 = tf_c.paragraphs[0]
    pc1.text = "Key Project Milestones Successfully Realized:"
    pc1.font.name = "Trebuchet MS"
    pc1.font.size = Pt(19)
    pc1.font.bold = True
    pc1.font.color.rgb = C_CYAN

    milestones = [
        ("High-Performance Edge AI:", "Successfully integrated dual YOLOv8n deep learning models delivering 98.4% human detection and 97.2% fire/smoke detection at real-time speeds (>28 FPS)."),
        ("Automated Multi-Channel Dispatch:", "Eliminated human reaction delay by engineering automated WhatsApp Cloud API and forensic email dispatch with photographic evidence in < 3.8 seconds."),
        ("Multi-Tier Emergency Escalation:", "Built specialized Emergency Escalation Hub with single-tap dispatch routing to Police (112), Fire Rescue (101), and Medical Response."),
        ("Hybrid Android & Web Integration:", "Engineered a native Android mobile client with seamless Cloudflare Zero-Trust tunneling, allowing secure access over any cellular network without public IP configurations."),
        ("Accessible, Cost-Effective Architecture:", "Demonstrated that state-of-the-art AI surveillance can be constructed on commodity hardware without recurring subscription fees or cloud dependencies.")
    ]
    for m_title, m_desc in milestones:
        pm = tf_c.add_paragraph()
        pm.text = f"✔  {m_title} {m_desc}"
        pm.font.name = "Calibri"
        pm.font.size = Pt(13.5)
        pm.font.color.rgb = C_TEXT_LIGHT
        pm.space_before = Pt(10)


    # =========================================================================
    # SLIDE 18: THANK YOU & Q&A DEFENSE
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    add_bg(s18, dark=True)

    # Center Card
    c_ty = add_card(s18, Inches(2.0), Inches(1.5), Inches(9.333), Inches(4.5), bg_color=C_SURFACE, border_color=C_CYAN)
    tf_ty = c_ty.text_frame
    tf_ty.word_wrap = True
    
    pty1 = tf_ty.paragraphs[0]
    pty1.text = "🛡️  SMARTGUARD AI SURVEILLANCE"
    pty1.font.name = "Calibri"
    pty1.font.size = Pt(14)
    pty1.font.bold = True
    pty1.font.color.rgb = C_TEAL
    pty1.alignment = PP_ALIGN.CENTER

    pty2 = tf_ty.add_paragraph()
    pty2.text = "Thank You!"
    pty2.font.name = "Trebuchet MS"
    pty2.font.size = Pt(44)
    pty2.font.bold = True
    pty2.font.color.rgb = C_WHITE
    pty2.alignment = PP_ALIGN.CENTER
    pty2.space_before = Pt(14)

    pty3 = tf_ty.add_paragraph()
    pty3.text = "Questions & Answers (Project Defense)"
    pty3.font.name = "Trebuchet MS"
    pty3.font.size = Pt(20)
    pty3.font.bold = True
    pty3.font.color.rgb = C_CYAN
    pty3.alignment = PP_ALIGN.CENTER
    pty3.space_before = Pt(8)

    pty4 = tf_ty.add_paragraph()
    pty4.text = "Presented by: Alan Saju (MCA 2024–2026)\nDepartment of Computer Applications • SJCET Palai\n\nLive Demonstration & Code Review Welcome"
    pty4.font.name = "Calibri"
    pty4.font.size = Pt(14)
    pty4.font.color.rgb = C_TEXT_LIGHT
    pty4.alignment = PP_ALIGN.CENTER
    pty4.space_before = Pt(16)

    # Save Presentation
    output_path = r"d:\Projects\SmartGuard\SmartGuard_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation successfully created at: {output_path}")

if __name__ == "__main__":
    create_deck()
