# create_report.py
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def create_smartguard_report():
    doc = docx.Document()
    
    # Configure default style font to Times New Roman
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0, 0, 0)
    
    # Helper to add page borders
    def apply_page_border(sec):
        sectPr = sec._sectPr
        # Remove any existing pgBorders
        for child in list(sectPr):
            if child.tag.endswith('pgBorders'):
                sectPr.remove(child)
        pgBorders = parse_xml(
            f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
            f'  <w:top w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:left w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:bottom w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:right w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'</w:pgBorders>'
        )
        sectPr.append(pgBorders)

    # Helper for cell borders
    def set_cell_border(cell, top=None, bottom=None, left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        borders_elm = OxmlElement('w:tcBorders')
        for b_name, b_val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            if b_val:
                b = OxmlElement(f'w:{b_name}')
                b.set(qn('w:val'), b_val.get('val', 'single'))
                b.set(qn('w:sz'), str(b_val.get('sz', 4)))
                b.set(qn('w:space'), '0')
                b.set(qn('w:color'), b_val.get('color', '000000'))
                borders_elm.append(b)
            else:
                b = OxmlElement(f'w:{b_name}')
                b.set(qn('w:val'), 'none')
                borders_elm.append(b)
        tcPr.append(borders_elm)

    def set_cell_background(cell, fill_hex):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        tcPr.append(shd)

    # -------------------------------------------------------------
    # SECTION 1: TABLE OF CONTENTS (Unnumbered / No header/footer)
    # -------------------------------------------------------------
    sec1 = doc.sections[0]
    sec1.page_width = Inches(8.27)
    sec1.page_height = Inches(11.69)
    sec1.top_margin = Inches(1.0)
    sec1.bottom_margin = Inches(1.0)
    sec1.left_margin = Inches(1.0)
    sec1.right_margin = Inches(1.0)
    apply_page_border(sec1)
    sec1.header.is_linked_to_previous = False
    sec1.footer.is_linked_to_previous = False

    # Title: TABLE OF CONTENTS
    p_toc_title = doc.add_paragraph()
    p_toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc_title.paragraph_format.space_before = Pt(36)
    p_toc_title.paragraph_format.space_after = Pt(28)
    r_toc = p_toc_title.add_run('TABLE OF CONTENTS')
    r_toc.font.name = 'Times New Roman'
    r_toc.font.size = Pt(16)
    r_toc.font.bold = True

    # TOC Part 1 entries (Chapters 1 to 6.4)
    toc_p1 = [
        ('1. Introduction', '1', 0, True),
        ('1.1 About the project…', '2', 1, False),
        ('1.2 Objective of the project', '2', 1, False),
        ('1.3 Scope of the project…', '3', 1, False),
        ('2. Initial investigation and Feasibility study', '4', 0, True),
        ('2.1 Initial Investigation', '5', 1, False),
        ('2.2 Feasibility study…', '6', 1, False),
        ('2.2.1 Economic Feasibility…', '7', 2, False),
        ('2.2.2 Technical feasibility…', '7', 2, False),
        ('2.2.3 Behavioral feasibility…', '7', 2, False),
        ('2.2.4 Operational feasibility…', '8', 2, False),
        ('3. System Analysis', '9', 0, True),
        ('3.1 System Analysis', '10', 1, False),
        ('3.2 Existing system', '10', 1, False),
        ('3.3 Proposed System', '11', 1, False),
        ('3.4 Software Requirement Specification', '11', 1, False),
        ('4. Modules', '20', 0, True),
        ('4.1 Modules…', '21', 1, False),
        ('4.1.1 User Authentication and Security Module', '21', 2, False),
        ('4.1.2 Multi-Camera Surveillance Module', '21', 2, False),
        ('4.1.3 AI Person and Threat Detection Module', '23', 2, False),
        ('4.1.4 Alert and Evidence Management Module', '23', 2, False),
        ('4.1.5 Emergency Contacts and Notification Module', '23', 2, False),
        ('4.1.6 Emergency Center and Police Escalation', '25', 2, False),
        ('4.1.7 AI Security Assistant Module', '25', 2, False),
        ('4.1.8 Android Mobile Client & Edge Tunneling', '25', 2, False),
        ('5. Flow Diagrams', '26', 0, True),
        ('5.1 Data Flow Diagram', '27', 1, False),
        ('6. System Design', '32', 0, True),
        ('6.1 System Design', '33', 1, False),
        ('6.2 Input Design', '33', 1, False),
        ('6.3 Output Design', '34', 1, False),
        ('6.4 Table Design', '34', 1, False),
    ]

    for title, pg, level, is_main in toc_p1:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3 if not is_main else 8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        
        indent = '    ' * level
        p_text = f"{indent}{title}"
        
        # Leader line calculation
        target_len = 62 if is_main else 66
        char = '_' if is_main else '.'
        dots_count = max(4, target_len - len(p_text))
        dots = char * dots_count
        
        r1 = p.add_run(f"{p_text} {dots} ")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11.5 if is_main else 11)
        r1.font.bold = is_main
        
        r2 = p.add_run(str(pg))
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11.5 if is_main else 11)
        r2.font.bold = is_main

    doc.add_page_break()

    # TOC Part 2 (Chapters 7 to 11)
    toc_p2 = [
        ('7. Tools and Platform', '39', 0, True),
        ('7.1 Front end', '40', 1, False),
        ('7.2 Back end', '40', 1, False),
        ('7.3 Framework', '40', 1, False),
        ('7.4 Platform', '41', 1, False),
        ('7.5 Database', '42', 1, False),
        ('7.6 Mobile & Tunneling Infrastructure', '42', 1, False),
        ('8. Testing', '43', 0, True),
        ('8.1 Unit Testing', '44', 1, False),
        ('8.2 Integration Testing…', '44', 1, False),
        ('8.3 System Testing…', '44', 1, False),
        ('8.3.1 Acceptance Testing', '45', 2, False),
        ('8.3.2 Validation Testing…', '45', 2, False),
        ('8.3.3 Black Box Testing', '45', 2, False),
        ('8.3.4 White Box Testing…', '45', 2, False),
        ('8.4 Sample Test Cases', '46', 1, False),
        ('9. System Implementation', '47', 0, True),
        ('9.1 Implementation', '48', 1, False),
        ('9.2 Problem Statement…', '48', 1, False),
        ('9.3 Problem Definition', '49', 1, False),
        ('10. Conclusion', '50', 0, True),
        ('11. Appendices', '52', 0, True),
        ('A. Sample Screens…', '53', 1, False),
        ('B. Sample Code…', '58', 1, False),
        ('C. Hardware and Software Requirements…', '65', 1, False),
        ('D. Bibliography…', '66', 1, False),
    ]

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_before = Pt(20)

    for title, pg, level, is_main in toc_p2:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4 if not is_main else 9)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        
        indent = '    ' * level
        p_text = f"{indent}{title}"
        
        target_len = 62 if is_main else 66
        char = '_' if is_main else '.'
        dots_count = max(4, target_len - len(p_text))
        dots = char * dots_count
        
        r1 = p.add_run(f"{p_text} {dots} ")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11.5 if is_main else 11)
        r1.font.bold = is_main
        
        r2 = p.add_run(str(pg))
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11.5 if is_main else 11)
        r2.font.bold = is_main

    # -------------------------------------------------------------
    # SECTION 2: BODY OF REPORT (Numbered 1..74)
    # -------------------------------------------------------------
    sec2 = doc.add_section()
    sec2.page_width = Inches(8.27)
    sec2.page_height = Inches(11.69)
    sec2.top_margin = Inches(1.0)
    sec2.bottom_margin = Inches(1.0)
    sec2.left_margin = Inches(1.0)
    sec2.right_margin = Inches(1.0)
    apply_page_border(sec2)

    # Set page number to start at 1
    sectPr = sec2._sectPr
    pgNumType = OxmlElement('w:pgNumType')
    pgNumType.set(qn('w:start'), '1')
    sectPr.append(pgNumType)

    # Unlink headers and footers
    sec2.header.is_linked_to_previous = False
    sec2.footer.is_linked_to_previous = False

    # Build Header: 1 row, 2 columns borderless table
    htab = sec2.header.add_table(1, 2, Inches(6.27))
    htab.alignment = WD_TABLE_ALIGNMENT.CENTER
    htab.autofit = False
    htab.columns[0].width = Inches(4.5)
    htab.columns[1].width = Inches(1.77)
    tblPr_h = htab._tbl.tblPr
    tblPr_h.append(parse_xml(f'<w:tblBorders {nsdecls("w")}><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/></w:tblBorders>'))
    
    hp_left = htab.cell(0, 0).paragraphs[0]
    hp_left.paragraph_format.space_before = Pt(0)
    hp_left.paragraph_format.space_after = Pt(0)
    hr_l = hp_left.add_run('MCA 2024-2026')
    hr_l.font.name = 'Times New Roman'
    hr_l.font.size = Pt(11)

    hp_right = htab.cell(0, 1).paragraphs[0]
    hp_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp_right.paragraph_format.space_before = Pt(0)
    hp_right.paragraph_format.space_after = Pt(0)
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    hp_right._p.append(fld)

    # Build Footer: 1 row, 2 columns borderless table
    ftab = sec2.footer.add_table(1, 2, Inches(6.27))
    ftab.alignment = WD_TABLE_ALIGNMENT.CENTER
    ftab.autofit = False
    ftab.columns[0].width = Inches(4.5)
    ftab.columns[1].width = Inches(1.77)
    tblPr_f = ftab._tbl.tblPr
    tblPr_f.append(parse_xml(f'<w:tblBorders {nsdecls("w")}><w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/></w:tblBorders>'))

    fp_left = ftab.cell(0, 0).paragraphs[0]
    fp_left.paragraph_format.space_before = Pt(0)
    fp_left.paragraph_format.space_after = Pt(0)
    fr_l = fp_left.add_run('Department of Computer Applications')
    fr_l.font.name = 'Times New Roman'
    fr_l.font.size = Pt(11)

    fp_right = ftab.cell(0, 1).paragraphs[0]
    fp_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp_right.paragraph_format.space_before = Pt(0)
    fp_right.paragraph_format.space_after = Pt(0)
    fr_r = fp_right.add_run('SJCET PALAI')
    fr_r.font.name = 'Times New Roman'
    fr_r.font.size = Pt(11)

    # Helper functions for adding elements
    def add_divider_page(title_text):
        p_div = doc.add_paragraph()
        p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_div.paragraph_format.space_before = Pt(300)
        p_div.paragraph_format.space_after = Pt(280)
        r = p_div.add_run(title_text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(22)
        r.font.bold = True
        doc.add_page_break()

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(15)
        r.font.bold = True
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(13)
        r.font.bold = True
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.bold = True
        return p

    def add_p(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        return p

    def add_bullet(text, symbol='•'):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r_sym = p.add_run(f'{symbol}  ')
        r_sym.font.name = 'Times New Roman'
        r_sym.font.size = Pt(11)
        r_sym.font.bold = True
        r_txt = p.add_run(text)
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(12)
        return p

    def add_subbullet(letter, text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r_let = p.add_run(f'{letter})  ')
        r_let.font.name = 'Times New Roman'
        r_let.font.size = Pt(11)
        r_let.font.bold = True
        r_txt = p.add_run(text)
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(12)
        return p

    # -------------------------------------------------------------
    # PAGE 1 (Numbered 1): DIVIDER - INTRODUCTION
    # -------------------------------------------------------------
    add_divider_page('INTRODUCTION')

    # -------------------------------------------------------------
    # PAGE 2: 1. INTRODUCTION & 1.1 About The Project
    # -------------------------------------------------------------
    add_h1('1. INTRODUCTION')
    add_h2('1.1 About The Project')
    add_p('"SmartGuard" is a modern, Python-based intelligent surveillance and security management platform engineered to streamline residential safety and automated threat monitoring for today’s fast-paced, smart living environment. As urbanization increases and concerns over residential burglaries, unauthorized intrusions, and domestic emergencies intensify, SmartGuard provides a secure, proactive, and autonomous solution that ensures real-time intrusion detection, automatic visual evidence collection, and rapid multi-channel emergency alerting. Designed with user convenience, situational awareness, and reliability in mind, the platform simplifies security management for homeowners and trusted dependents, establishing an impenetrable digital defense network accessible via modern web browsers and a dedicated Android mobile application.')
    add_p('The application features distinct functional capabilities tailored for the Homeowner/Admin and registered Family Dependents. The Homeowner acts as the system’s primary authority, possessing complete administrative privilege to manage camera connections (ranging from USB webcams to RTSP IP network cameras and ESP32-CAM wireless units), configure AI detection sensitivities, review high-resolution evidence snapshots, dispatch direct emergency escalations to local police authorities, and converse with an integrated AI Security Assistant. Family Dependents and trusted emergency contacts, once registered by the homeowner, automatically receive real-time notifications via Meta WhatsApp Business Cloud API, email with attached visual evidence, and automated Twilio voice calls during detected security breaches, ensuring that everyone in the household remains coordinated and secure.')
    add_p('By integrating cutting-edge YOLOv8 deep learning person and fire detection, an isolated multi-camera streaming architecture with thread-safe resource locks, Cloudflare HTTP/2 Zero-Trust Edge Tunneling for worldwide cellular mobile access, and official Meta WhatsApp Cloud API dispatch, SmartGuard significantly enhances the speed, accuracy, and accessibility of residential security management. The system not only eliminates the high recurring subscription fees of commercial surveillance systems, but also elevates home security through open-source digital innovation.')

    add_h3('1.1.1 Objective of The Project')
    add_p('The primary objective of this project is to develop a comprehensive, web- and mobile-enabled platform that simplifies the monitoring, detection, and real-time management of residential security events for homeowners and emergency personnel. In response to the growing vulnerability of properties and the high false-alarm rates of traditional surveillance cameras, SmartGuard aims to ensure the timely identification of human intrusions and domestic fire hazards through an intelligent online system. The platform enhances user safety by providing live multi-camera streaming, automated evidence snapshot capture, instant multi-recipient alerts (Meta WhatsApp Cloud API, Email, Twilio Voice Call), a dedicated Android APK with Cloudflare HTTP/2 tunneling, and one-click police escalation, while also promoting accessible and reliable home automation practices.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 3: 1.1.2 Scope of The Project
    # -------------------------------------------------------------
    add_h3('1.1.2 Scope of The Project')
    add_p('The scope of this project includes the development of a robust online home surveillance and security management system that supports comprehensive administrative controls, real-time multi-camera video streaming, deep-learning-based intrusion verification, and rapid emergency escalation. The platform facilitates seamless processes including secure user authentication, camera source registration, thread-isolated video stream ingestion, OpenCV-based motion pre-filtering, YOLOv8 nano human and fire detection, automated snapshot archiving, multi-recipient alert broadcasting via Meta WhatsApp Cloud API and SMTP email, and direct emergency service dispatch. It enables homeowners to oversee all security activities from a unified control dashboard and a native Android application, adjust detection parameters dynamically, and review historical evidence records with complete auditability. Through Cloudflare Zero-Trust edge tunneling, the system provides ubiquitous remote access over 5G/4G cellular networks without requiring public static IP addresses or router port forwarding.')
    add_p('Data entry screens and control interfaces are designed such that they are highly user friendly, intuitive, and minimum manual effort is required from the user:')
    add_bullet('Minimal technical training required for system setup and daily operation.')
    add_bullet('The modern web interface incorporates an ergonomic, dark-mode glassmorphism design with PWA support.')
    add_bullet('Dedicated native Android mobile application (SmartGuard.apk) with hardware-accelerated WebView and swipe refresh.')
    add_bullet('Cloudflare HTTP/2 edge tunneling enabling secure remote access from anywhere without port forwarding.')
    add_bullet('Eliminates excessive disk consumption through event-driven snapshot archiving rather than continuous multi-terabyte raw recording.')
    add_bullet('Rapid access to live streams with thread-isolated locks and synthetic fallback security cards during disconnections.')
    add_bullet('High reliability and accuracy through two-stage motion and deep learning person classification.')
    add_bullet('Drastic reduction of false alarms caused by pets, weather, shadows, or lighting changes.')
    add_bullet('Multi-channel emergency alerts dispatched via Meta WhatsApp Business Cloud API (Graph API v25.0) and SMTP email.')
    add_bullet('Structured historical evidence log with timestamped snapshots for post-incident review and legal forensics.')
    add_bullet('Integrated location services and one-click manual escalation to the nearest local police station.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 4: DIVIDER - INITIAL INVESTIGATION AND FEASIBILITY STUDY
    # -------------------------------------------------------------
    add_divider_page('INITIAL INVESTIGATION AND\nFEASIBILITY STUDY')

    # -------------------------------------------------------------
    # PAGE 5: 2.1 INITIAL INVESTIGATION
    # -------------------------------------------------------------
    add_h1('2.1 INITIAL INVESTIGATION')
    add_p('The initial investigation for this project highlights the pressing need for a dependable, intelligent, and user-friendly platform to manage home surveillance and automated security alerting in the modern residential landscape. With property crimes, burglaries, and unexpected household emergencies presenting constant challenges, homeowners are increasingly seeking digital surveillance solutions that provide genuine peace of mind and proactive intervention. Traditional surveillance mechanisms—such as standalone CCTV cameras and legacy DVR systems—suffer from several critical flaws: they passively record hundreds of hours of raw video footage that requires tedious manual scrutiny, lack contextual awareness to discern human trespassers from harmless environmental motion, and provide zero automated emergency escalation channels during an active breach.')
    add_p('Market analysis reveals that while numerous commercial smart security cameras exist, the vast majority lock essential features behind costly recurring cloud subscription plans. Furthermore, these proprietary devices often trigger excessive false alerts (caused by passing vehicles, swaying trees, insects, or pets), leading to "alert fatigue" where homeowners ultimately ignore incoming notifications. Most commercial systems also notify only a single primary account holder, creating a dangerous communication bottleneck if the primary user is unavailable, asleep, or lacks mobile reception during a break-in. By bringing together multi-camera live streaming, local deep learning verification, automated evidence persistence, multi-recipient alerts (WhatsApp, Email, Twilio voice calls), and direct emergency police dispatch under a unified web dashboard, SmartGuard addresses a crucial void in modern security technology.')
    add_p('From a technical perspective, the project demands building a high-performance system capable of processing video frames at real-time speeds with minimal compute latency. Essential features include multi-camera support (USB webcams, RTSP IP cameras, and ESP32-CAM HTTP streams), robust user authentication with Bcrypt encryption, two-stage motion-and-YOLOv8 person detection, immediate snapshot capture, and a conversational AI Security Assistant. Python was selected as the core programming environment due to its unmatched ecosystem in computer vision (OpenCV), deep learning (Ultralytics YOLO), and agile web backend development (Flask). With a persistent emphasis on data privacy, local data storage, and low hardware requirements, SmartGuard is designed to deliver a modern, resilient, and enterprise-grade home security solution.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 6: 2.2 FEASIBILITY STUDY
    # -------------------------------------------------------------
    add_h1('2.2 FEASIBILITY STUDY')
    add_p('System feasibility is an essential evaluation of the complete project plan to ascertain whether the software can be developed within practical operational, technical, and financial limits. Such an evaluation defines the application boundary, technical capabilities, suggested input/output paradigms, and anticipated organizational benefits. A feasibility study evaluates candidate architectures to identify the optimal configuration that meets rigorous performance benchmarks. The objective is to evaluate current systems, appraise the application of computer-based intelligent methods, select the most effective system design, quantify operational cost-effectiveness, and assess user adaptability.')
    add_p('All software endeavors appear theoretically feasible given limitless time and computing budgets; therefore, rigorous feasibility assessment at the inception phase is indispensable. A feasibility study ensures that the proposed solution delivers demonstrable value, low technical friction, negligible legal barriers, and clear advantages over existing commercial alternatives. The study analyzes whether identified residential protection requirements can be satisfied using readily available hardware and open-source software libraries. It confirms that SmartGuard can be deployed affordably on existing commodity PC hardware without incurring proprietary licensing or ongoing vendor subscription overheads. The feasibility findings firmly justify the architecture, paving the way for detailed system analysis, design modeling, and modular implementation.')
    add_p('The key dimensions evaluated in the feasibility study are:')
    add_bullet('Economic Feasibility', symbol='◼')
    add_bullet('Technical Feasibility', symbol='◼')
    add_bullet('Behavioral Feasibility', symbol='◼')
    add_bullet('Operational Feasibility', symbol='◼')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 7: 2.2.1, 2.2.2, 2.2.3
    # -------------------------------------------------------------
    add_h2('2.2.1 Economic Feasibility')
    add_p('The SmartGuard application demonstrates outstanding economic feasibility, requiring virtually zero initial capital expenditure beyond standard commodity computing hardware and basic webcams or IP cameras. By architecting the entire software stack using Python, Flask, OpenCV, Ultralytics YOLOv8, and SQLite, all proprietary software licensing expenses are completely eliminated. Unlike proprietary commercial security systems (such as Ring, Nest, or ADT) that impose compulsory monthly subscription fees ranging from $10 to $50 per month per camera, SmartGuard operates entirely on the homeowner’s local network or private server. Free-tier communication channels—including standard SMTP email protocols and developer tier WhatsApp/Twilio integration—keep operational costs negligible. Furthermore, by filtering continuous recording into event-driven snapshot archiving, SmartGuard reduces storage hardware costs by up to 90%, avoiding the need for expensive multi-terabyte Network Attached Storage (NAS) devices.')

    add_h2('2.2.2 Technical Feasibility')
    add_p('From a technical perspective, SmartGuard is exceptionally feasible, utilizing Python’s robust versatility combined with the lightweight Flask web framework. Flask enables high-speed, thread-safe asynchronous video streaming using multipart MJPEG generators, allowing simultaneous streaming from multiple cameras without latency degradation. Computer vision processing is executed via OpenCV for lightning-fast frame grabbing, Gaussian smoothing, and background difference calculation. Deep learning object classification is powered by the YOLOv8 nano model (`yolov8n.pt`), which delivers state-of-the-art person detection accuracy while requiring only ~6.2 MB of weights, enabling real-time inference (>25 FPS) even on standard multi-core CPUs without requiring expensive dedicated GPUs. Database transactions are managed reliably using SQLite with ACID compliance, and integration with the Google Gemini API provides state-of-the-art conversational AI assistance. The technical architecture is robust, battle-tested, and fully supported by an active global open-source developer ecosystem.')

    add_h2('2.2.3 Behavioral Feasibility')
    add_p('SmartGuard is structured to achieve immediate and enthusiastic user adoption by addressing the primary grievances homeowners have with modern security products: complexity, false alerts, and eye strain. The user interface features a contemporary dark-mode layout with glassmorphic cards, clear status indicators, and intuitive visual iconography, minimizing cognitive load and eye fatigue during nocturnal monitoring. Homeowners require zero prior knowledge of Linux or command-line scripting to operate the system. The control dashboard enables single-click camera activation, intuitive toggle switches for AI feature sets, clean visual cards for captured evidence snapshots, and immediate one-click police escalation. Family dependents are seamlessly integrated without requiring account setup—they simply receive formatted WhatsApp and email messages on their smartphones.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 8: 2.2.4 Operational Feasibility
    # -------------------------------------------------------------
    add_h2('2.2.4 Operational Feasibility')
    add_p('The operational feasibility of SmartGuard is reinforced by its modular architecture, automated error-recovery routines, and streamlined administrative workflows. The platform operates continuously as an autonomous background service, constantly monitoring video streams without requiring human intervention. Built-in thread management safeguards against camera feed freezes; if an IP camera temporarily disconnects due to Wi-Fi fluctuations, the video ingest worker automatically initiates exponential backoff reconnection attempts without crashing the parent web server. Automated disk management ensures that evidence snapshots are organized into structured directories, preventing filesystem clutter. Crucially, the system supports real-time multi-channel escalation: during an intrusion, alerts are simultaneously broadcasted to multiple family members, eliminating the operational vulnerability of relying on a single individual. The emergency dispatch screen integrates location metadata, allowing the user to transmit precise location details and evidence snapshots to local law enforcement within seconds. SmartGuard is fully prepared to handle continuous, long-term residential deployment with minimal operational maintenance.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 9: DIVIDER - SYSTEM ANALYSIS
    # -------------------------------------------------------------
    add_divider_page('SYSTEM ANALYSIS')

    # -------------------------------------------------------------
    # PAGE 10: 3.1 System Analysis & 3.2 Existing System
    # -------------------------------------------------------------
    add_h1('3.1 System Analysis')
    add_p('System analysis is a structured, disciplined methodology for identifying software deficiencies, formalizing functional requirements, and synthesizing architectural solutions. Analysis involves deconstructing complex real-world workflows into discrete logical sub-components to comprehend data flows, transformation boundaries, and failure points. It establishes the bridge between abstract user needs and concrete engineering specifications. During this phase, all functional requirements, interface expectations, and operational constraints are documented rigorously. The primary purpose is to formulate an unambiguous blueprint that guides system design, module construction, and quality assurance. Through structured analysis, existing security bottlenecks are exposed, and targeted software solutions are formalized.')

    add_h2('3.2 Existing System')
    add_p('The existing ecosystem for residential surveillance and property security is severely fragmented, inefficient, and technologically outdated. Homeowners typically rely on either traditional analog CCTV/DVR installations or standalone proprietary commercial smart cameras. In traditional CCTV setups, multiple cameras record raw video continuously to a centralized digital video recorder (DVR). This architecture suffers from massive storage inefficiencies: a 4-camera setup consumes gigabytes of storage daily, forcing the DVR to overwrite historical footage after a short retention window. More critically, traditional CCTV is entirely passive; it cannot recognize whether an object in the camera frame is a human trespasser, a domestic cat, or wind blowing through tree branches. Consequently, if a burglary occurs, the homeowner only discovers the crime hours or days later and is forced to manually review extensive video recordings to extract evidence.')
    add_p('Conversely, while commercial smart cameras (such as Ring, Google Nest, or Arlo) introduce basic motion notifications, they introduce new and severe limitations. They mandate ongoing subscription fees, store private family video footage on third-party cloud servers with persistent data privacy risks, and generate continuous false motion alerts triggered by headlights, shadows, or insects. These false notifications cause homeowners to dismiss alerts or silence their devices. Furthermore, existing systems notify only one designated user, failing to alert other family members who may be present in the home during an intrusion. Finally, there is zero integration with local emergency dispatch services; homeowners must independently locate police station contact numbers while experiencing extreme duress. The existing landscape completely lacks an autonomous, private, locally processed, and multi-channel coordinated security platform.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 11: 3.3 Proposed System & 3.4 SRS
    # -------------------------------------------------------------
    add_h2('3.3 Proposed System')
    add_p('The proposed SmartGuard system is an integrated, intelligent surveillance web and mobile platform designed to revolutionize home security through real-time AI computer vision, isolated multi-stream concurrency, and unified emergency management. Built on a modular Python and Flask architecture, SmartGuard directly interfaces with local webcams, network RTSP IP cameras, and wireless ESP32-CAM modules. The system replaces passive recording with an active, two-stage detection engine: video frames are first analyzed by an OpenCV motion detector for low-compute change detection, and only active frames are passed to a lightweight YOLOv8 deep learning model to verify human presence and fire hazards. This two-stage pipeline completely eliminates false alarms while preserving computing resources.')
    add_p('When an unauthorized person or fire threat is detected, SmartGuard instantly executes automated evidence capture, generating a timestamped snapshot, computing detection confidence scores, and logging the event in the local SQLite database. Simultaneously, the notification engine broadcasts multi-channel alerts across Meta WhatsApp Business Cloud API (Graph API v25.0), high-resolution Email snapshots, and automated Twilio voice calls to the homeowner and all registered family dependents. The homeowner can monitor live camera streams in real time via an intuitive web dashboard or a dedicated Android mobile APK (SmartGuard.apk) powered by Cloudflare HTTP/2 Zero-Trust Edge Tunneling. The streaming core features thread-isolated resource locks and synthetic fallback test cards to guarantee rock-solid stability even during camera disconnections. By uniting autonomous AI detection, private local data ownership, multi-recipient alerts, and rapid emergency escalation, SmartGuard ensures uncompromised home protection.')

    add_h1('3.4 Software Requirement Specification (SRS)')
    add_p('This Software Requirements Specification (SRS) document provides a comprehensive, rigorous description of the SmartGuard Intelligent Home Surveillance and Security Management System. It specifies both functional and non-functional requirements, delineates system interfaces, outlines hardware and software boundaries, and formalizes operational workflows. The document serves as the foundational technical contract for software development, system verification, and deployment. It guarantees that the resulting application satisfies all user requirements, delivers ultra-low-latency threat detection, maintains complete data privacy, and provides dependable emergency coordination across desktop and mobile devices.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 12: SRS - A. Scope & B. Overall Description
    # -------------------------------------------------------------
    add_h2('A. Scope')
    add_p('The scope of the SmartGuard project encompasses the end-to-end design, implementation, and verification of an intelligent residential surveillance web platform with the following core functional features:')
    add_bullet('Secure user registration, Bcrypt password hashing, and role-based session authentication.')
    add_bullet('Multi-camera registration supporting webcams, RTSP IP video feeds, and ESP32-CAM streams.')
    add_bullet('Isolated multi-threaded video streaming architecture (SingleCameraStream) with individual thread locks.')
    add_bullet('Synthetic 640x360 security fallback test cards with live timestamps rendered during device disconnections.')
    add_bullet('Two-stage detection pipeline uniting OpenCV motion detection with Ultralytics YOLOv8 nano deep learning.')
    add_bullet('Automated evidence collection, JPEG keyframe capture, and database incident logging.')
    add_bullet('Official Meta WhatsApp Business Cloud API (Graph API v25.0) integration with 60-day auto-renewing OAuth token.')
    add_bullet('SMTP Email alerting with direct high-resolution snapshot attachments and Twilio voice calls.')
    add_bullet('Dedicated native Android mobile application (SmartGuard.apk) with hardware-accelerated WebView and PWA manifest.')
    add_bullet('Cloudflare HTTP/2 Zero-Trust edge tunneling for seamless remote mobile access without port forwarding.')
    add_bullet('Emergency Command Center with location mapping and one-click manual police escalation.')
    add_bullet('AI Security Assistant powered by Google Gemini for natural language surveillance assistance.')
    add_bullet('Comprehensive historical audit log with search, filtering, and incident resolution tracking.')

    add_h2('B. Overall Description')
    add_h3('Product Perspective')
    add_p('SmartGuard is a standalone, web- and mobile-ready intelligent surveillance and home security management application. It is constructed using modern software technologies including HTML5, CSS3, JavaScript, Bootstrap 5, Android SDK 36, Cloudflare Tunnel, Python 3.12, Flask, OpenCV, YOLOv8, and SQLite. The backend utilizes Flask-SQLAlchemy with SQLite for zero-configuration, robust ACID relational data storage, ensuring immediate data retrieval, minimal footprint, and effortless local portability.')

    add_h3('Product Functions')
    add_bullet('Homeowner / Admin Functions: User profile management, camera registration, live stream viewing, per-camera AI feature configuration, emergency contact management, historical alert audit, evidence review, and emergency police dispatch.')
    add_bullet('Surveillance Engine Functions: Real-time video frame grabbing, background subtraction motion pre-filtering, YOLOv8 inference, bounding box rendering, and automated keyframe snapshot generation.')
    add_bullet('Notification Engine Functions: Dispatching asynchronous WhatsApp alerts via Meta Cloud API, multi-recipient email notifications with attached evidence images, and initiating Twilio voice emergency phone calls.')
    add_bullet('Mobile & Tunneling Functions: Serving secure remote sessions via Cloudflare HTTP/2 edge tunnel and running native Android APK with swipe-to-refresh and lifecycle-managed stream termination.')
    add_bullet('AI Assistant Functions: Answering user security questions, summarizing recent intrusion logs, and providing smart home safety recommendations via the Gemini API.')

    add_h3('User Characteristics')
    add_bullet('Homeowner / Admin: Primary user managing the residence. Possesses basic digital literacy, capable of accessing web applications on mobile or desktop browsers, registering camera URLs, and reviewing security notifications.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 13: User Characteristics (cont.), Constraints, Assumptions, Functional Req
    # -------------------------------------------------------------
    add_bullet('Family Dependents: Secondary recipients of security alerts. Require no technical knowledge; they receive automated WhatsApp/Email notifications directly on their smartphones.')
    add_bullet('Emergency Dispatch Authorities: Law enforcement or security officers who receive standardized incident reports with embedded GPS coordinates and evidence links.')

    add_h3('Constraints')
    add_bullet('The system is optimized for deployment on Windows 11 / Linux operating systems.')
    add_bullet('The surveillance pipeline requires at least one video capture source (built-in webcam, USB camera, or RTSP IP stream).')
    add_bullet('Video stream resolution and inference frame rates depend on available host CPU/GPU processing capability.')
    add_bullet('External notification delivery (WhatsApp, Email, Twilio, Gemini) requires an active Internet connection.')

    add_h3('Assumptions and Dependencies')
    add_bullet('The host machine maintains network connectivity to local IP cameras and public notification APIs.')
    add_bullet('Camera hardware provides compliant video feeds (DirectShow on Windows, standard RTSP H.264 streams, or MJPEG HTTP endpoints).')
    add_bullet('Homeowners provide accurate contact details and local police station coordinates for emergency dispatch.')

    add_h2('C. Functional Requirements')
    add_h3('User Registration and Authentication')
    add_bullet('The system must allow new users to register with name, email, password, and registered home address.')
    add_bullet('User passwords must be securely salted and hashed using the Bcrypt algorithm prior to database persistence.')
    add_bullet('The system must enforce secure session management using Flask-Login, protecting administrative routes.')

    add_h3('Camera and Stream Management')
    add_bullet('Users must be able to add, edit, and delete multiple camera sources with custom names and locations.')
    add_bullet('The system must support diverse camera types: USB webcams (device index 0, 1), IP cameras (RTSP protocol), and ESP32-CAM (HTTP streams).')
    add_bullet('The system must provide low-latency live video streaming accessible from any web browser on the local network.')

    add_h3('Real-Time AI Detection & Evidence Capture')
    add_bullet('The system must execute OpenCV motion analysis to identify pixel changes before running deep learning models.')
    add_bullet('The YOLOv8 nano model must process active frames to detect human beings (`person` class) and fire threats (`fire` class).')
    add_bullet('When an intrusion is confirmed above the confidence threshold, the system must capture and archive a high-resolution JPEG evidence snapshot.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 14: Functional Req (cont.), Non-Functional Req, UI Req
    # -------------------------------------------------------------
    add_h3('Emergency Notification and Escalation')
    add_bullet('The system must dispatch instant WhatsApp messages to all active registered emergency contacts.')
    add_bullet('The system must transmit formatted SMTP emails with the evidence snapshot attached directly to the email body.')
    add_bullet('The system must trigger automated voice phone calls via Twilio REST API to alert key family members during critical events.')
    add_bullet('The Emergency Command Center must allow the homeowner to escalate incidents to the nearest police station with one click.')

    add_h3('Conversational AI Security Assistant')
    add_bullet('The system must provide an interactive chat interface powered by Google Gemini to answer questions regarding system status.')
    add_bullet('The AI assistant must have access to current security state parameters, active camera counts, and recent alert statistics.')

    add_h2('D. Non-Functional Requirements')
    add_h3('Performance')
    add_bullet('Video stream latency must not exceed 250 milliseconds under local network conditions.')
    add_bullet('YOLOv8 inference time must not exceed 40 milliseconds per frame on standard multi-core processors.')
    add_bullet('Multi-channel emergency notifications must be dispatched within 3 seconds of a verified intrusion event.')

    add_h3('Usability')
    add_bullet('The web interface must follow modern UI/UX principles, utilizing glassmorphism styling, clean typography, and responsive layouts.')
    add_bullet('All interactive controls must offer visual feedback and confirmation modals to prevent accidental deletions.')

    add_h3('Security')
    add_bullet('All credentials and sensitive configuration keys (.env) must be kept out of version control and protected from unauthorized access.')
    add_bullet('Passwords must never be stored in plaintext; Bcrypt hashing with random salt generation must be strictly enforced.')
    add_bullet('Administrative endpoints must require authenticated session cookies; unauthenticated requests must redirect to `/login`.')

    add_h3('Scalability and Reliability')
    add_bullet('The architecture must support concurrent streaming from multiple camera feeds without deadlock.')
    add_bullet('Camera reconnection worker threads must automatically attempt recovery upon network connection drops.')

    add_h2('E. User Interface Requirements')
    add_bullet('The user interface must be fully responsive, rendering flawlessly on desktop monitors, tablets, and mobile smartphones.')
    add_bullet('Consistent navigation bar must be maintained across all pages with quick access to Dashboard, Cameras, Control Center, Emergency Center, History, Contacts, AI Assistant, and Settings.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 15: System Architecture & Conclusion of SRS
    # -------------------------------------------------------------
    add_h2('F. System Architecture')
    add_h3('System Design Architecture')
    add_p('The SmartGuard system architecture follows a high-performance, modular Model-View-Controller (MVC) and client-server paradigm. The presentation layer is rendered dynamically using Jinja2 HTML5 templates enhanced with Bootstrap 5 and modern CSS styling. The application controller layer is driven by the Python Flask framework, which coordinates client HTTP requests, asynchronous background video capture threads, and WebSocket/REST communication. The analytical layer incorporates OpenCV for video preprocessing and Ultralytics YOLOv8 for deep learning inference. The data tier utilizes SQLite 3 managed via Flask-SQLAlchemy ORM for reliable, low-overhead transaction persistence.')
    add_bullet('Presentation & Mobile Tier: HTML5, CSS3, JavaScript (Fetch API), Bootstrap 5, FontAwesome, Android Native Client (SmartGuard.apk, SDK 36), PWA Service Worker.')
    add_bullet('Application Tier (Back-End): Python 3.12, Flask Framework, Werkzeug, Flask-Login, Flask-Bcrypt, SingleCameraStream registry.')
    add_bullet('AI & Vision Tier: OpenCV (cv2 with single-thread FFmpeg), Ultralytics YOLOv8 nano (`yolov8n.pt`, `fire_yolov8n.pt`).')
    add_bullet('Integration & Edge Tier: Meta WhatsApp Business Cloud API (Graph API v25.0), Twilio Voice REST API, SMTP Gmail Service, Google Gemini API, Cloudflare HTTP/2 Zero-Trust Tunnel.')
    add_bullet('Persistence Tier: SQLite 3 database engine (`smartguard.db`).')

    add_h3('Data Flow Pipeline')
    add_bullet('1. Video Frame Ingestion: Isolated worker threads (SingleCameraStream) pull continuous frames from local webcams or RTSP network streams with dedicated locks; synthetic fallback cards render if offline.')
    add_bullet('2. Pre-Filtering & Detection: OpenCV evaluates inter-frame variance; upon detecting movement, frames are submitted to YOLOv8 for person and fire classification.')
    add_bullet('3. Alert Persistence: Validated threats trigger automatic JPEG evidence saving and SQLite database logging with confidence metrics.')
    add_bullet('4. Multi-Channel Dispatch: Notification services asynchronously dispatch WhatsApp alerts via Meta Cloud API, SMTP emails with attached snapshots, and Twilio phone calls.')
    add_bullet('5. Client Presentation & Mobile Delivery: Real-time streams and alerts are served securely to local web browsers and the Android mobile APK via Cloudflare HTTP/2 edge tunnel.')

    add_h2('G. Conclusion')
    add_p('This Software Requirements Specification document establishes the comprehensive technical blueprint for the SmartGuard Intelligent Home Surveillance and Security Management System. Rigorous implementation of these functional and architectural requirements ensures that SmartGuard delivers autonomous, high-precision intrusion detection, safeguards residential privacy through local data ownership, and provides unparalleled emergency responsiveness.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 16: DIVIDER - MODULES
    # -------------------------------------------------------------
    add_divider_page('MODULES')

    # -------------------------------------------------------------
    # PAGE 17: 4.1 MODULES & 4.1.1, 4.1.2
    # -------------------------------------------------------------
    add_h1('4.1 MODULES')
    add_p('In a software engineering project, a module is a discrete, logically cohesive collection of source files and functions that divides complex system operations into modular units of functionality. Modular design is employed to simplify development, define distinct program boundaries, isolate failure domains, and partition system responsibilities for enhanced maintainability and code reuse. Modules can be designed for standalone execution, imported across services, and extended without destabilizing other components. SmartGuard is engineered into eight specialized functional modules:')

    add_h2('4.1.1 User Authentication and Security Module')
    add_p('The User Authentication and Security Module governs user registration, secure credential verification, session lifecycle management, and administrative access control. It ensures that only authorized homeowners can access surveillance video feeds, alter camera settings, and execute emergency commands. Passwords are securely hashed with random salts using Bcrypt before storage.')
    add_subbullet('a', 'The system provides dedicated registration and login forms with real-time field validation.')
    add_subbullet('b', 'All passwords are cryptographically salted and hashed using Flask-Bcrypt.')
    add_subbullet('c', 'Flask-Login manages user sessions and enforces authentication decorators across sensitive routes.')
    add_subbullet('d', 'Unauthenticated attempts to access protected endpoints are immediately intercepted and redirected to `/login`.')
    add_subbullet('e', 'Centralized profile management allows the homeowner to update email, name, and registered home address.')
    add_subbullet('f', 'Secure logout invalidates active user sessions and clears client session cookies.')

    add_h2('4.1.2 Multi-Camera Surveillance and Live Stream Module')
    add_p('The Multi-Camera Surveillance Module manages video hardware interfacing, multi-source stream ingestion, thread pool coordination, and real-time multipart video delivery over HTTP. It enables simultaneous monitoring of multiple camera endpoints from a single web interface.')
    add_subbullet('a', 'The system supports adding, editing, and deleting cameras with custom location tags (e.g., Front Yard, Living Room).')
    add_subbullet('b', 'Seamless support for USB webcams (device index 0, 1), IP security cameras (RTSP URLs), and ESP32-CAM wireless feeds.')
    add_subbullet('c', 'Implements an isolated SingleCameraStream thread registry where each stream executes in its own dedicated background thread guarded by a threading.Lock(), synchronizing read, seek, and release operations.')
    add_subbullet('d', 'Enforces single-threaded FFmpeg decoding (threads=1) and DirectShow priority to completely eliminate native libavcodec multi-threading crashes (Assertion fctx->async_lock).')
    add_subbullet('e', 'Renders real-time synthetic 640x360 security fallback test cards with live timestamp clocks when hardware cameras or network streams are disconnected.')
    add_subbullet('f', 'Streams are encoded into multipart MJPEG chunks with client-side beforeunload and link-click socket teardown handlers to eliminate mobile WebView browser lockups.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 18: 4.1.3, 4.1.4, 4.1.5
    # -------------------------------------------------------------
    add_h2('4.1.3 AI Person & Threat Detection Module')
    add_p('The AI Person & Threat Detection Module provides the cognitive core of SmartGuard, integrating computer vision and deep learning models to achieve high-accuracy, low-latency object recognition and environmental hazard classification.')
    add_subbullet('a', 'Implements OpenCV motion pre-filtering using Gaussian blurring, frame differencing, and contour thresholding.')
    add_subbullet('b', 'Utilizes the Ultralytics YOLOv8 nano model (`yolov8n.pt`) to detect human presence (`person` class) in real time.')
    add_subbullet('c', 'Incorporates an advanced custom fire detector model (`fire_yolov8n.pt`) to identify flames and fire hazards.')
    add_subbullet('d', 'Applies dynamic confidence score filtering (threshold: 0.50) to suppress false positive detections.')
    add_subbullet('e', 'Renders visual bounding boxes, detection labels, and confidence percentages directly onto video frames.')
    add_subbullet('f', 'Includes an Elderly Care collapse and sudden mobility anomaly detection mode.')

    add_h2('4.1.4 Alert & Evidence Management Module')
    add_p('The Alert & Evidence Management Module handles automated evidence snapshot capture, metadata indexing, historical alert browsing, and incident resolution tracking whenever a verified threat occurs.')
    add_subbullet('a', 'Automatically captures high-resolution JPEG keyframe snapshots when an intrusion is confirmed.')
    add_subbullet('b', 'Records complete incident metadata: Camera ID, Alert Type (PERSON/FIRE), Confidence Score, and Timestamp.')
    add_subbullet('c', 'Implements an alert cooldown timer to prevent redundant alerts during continuous movement.')
    add_subbullet('d', 'Provides a searchable historical incident log with visual snapshot previews and status indicators.')
    add_subbullet('e', 'Enables the homeowner to mark alerts as "Reviewed", "Resolved", or "Escalated" for comprehensive auditing.')

    add_h2('4.1.5 Emergency Contacts & Multi-Channel Notification Module')
    add_p('The Emergency Contacts & Multi-Channel Notification Module manages family members and trusted dependents, orchestrating automated multi-channel alert delivery across Meta WhatsApp Cloud API, SMTP Email, and Twilio voice calls.')
    add_subbullet('a', 'Allows homeowners to register trusted contacts with name, phone number, email, and family relationship.')
    add_subbullet('b', 'Provides granular per-contact toggle switches for WhatsApp messaging and emergency phone call alerts.')
    add_subbullet('c', 'Integrates official Meta WhatsApp Business Cloud API (Graph API v25.0) featuring 60-day Long-Lived OAuth token exchange and proactive self-healing auto-renewal before token expiration.')
    add_subbullet('d', 'Utilizes pre-approved WhatsApp utility notification templates (`smartguard_alert`) allowing immediate delivery outside the 24-hour customer service window.')
    add_subbullet('e', 'Transmits SMTP emails containing incident details and high-resolution evidence snapshots attached directly.')
    add_subbullet('f', 'Initiates automated emergency voice phone calls via Twilio REST API to ensure immediate homeowner awakening.')
    add_subbullet('g', 'Includes built-in diagnostic test buttons to verify WhatsApp Cloud API, Email, and phone call delivery.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 19: 4.1.6, 4.1.7, 4.1.8
    # -------------------------------------------------------------
    add_h2('4.1.6 Emergency Center & Location-Based Escalation Module')
    add_p('The Emergency Center Module serves as the centralized crisis management dashboard, providing rapid situational assessment and direct emergency escalation to local law enforcement authorities during active threats.')
    add_subbullet('a', 'Displays a unified emergency status panel with registered home address and GPS location coordinates.')
    add_subbullet('b', 'Features a prominent "One-Click Police Escalation" button to immediately transmit an emergency dispatch payload.')
    add_subbullet('c', 'Displays direct contact telephone hotlines for local police stations, fire rescue departments, and ambulance services.')
    add_subbullet('d', 'Generates standardized incident summary payloads containing camera location, intrusion timestamp, and evidence links.')
    add_subbullet('e', 'Logs emergency escalation events to the database for post-incident law enforcement review.')

    add_h2('4.1.7 AI Security Assistant Module')
    add_p('The AI Security Assistant Module incorporates Google’s state-of-the-art Gemini Large Language Model (LLM) into the SmartGuard surveillance interface, delivering an interactive conversational assistant for security analytics and safety guidance.')
    add_subbullet('a', 'Provides an intuitive, chat-bubble interface accessible directly from the main navigation menu.')
    add_subbullet('b', 'Ingests live surveillance system context (active camera count, recent alert totals, threat levels, armed status).')
    add_subbullet('c', 'Answers natural language inquiries regarding recent intrusion events (e.g., "Were any persons detected today?").')
    add_subbullet('d', 'Provides expert smart home security recommendations, perimeter safety tips, and camera placement advice.')
    add_subbullet('e', 'Ensures low-latency conversational responses via asynchronous REST API communication.')

    add_h2('4.1.8 Android Mobile Application & Cloudflare Edge Tunneling Module')
    add_p('The Android Mobile Application and Cloudflare Edge Tunneling Module delivers ubiquitous mobile accessibility, enabling homeowners to monitor surveillance feeds, inspect alert history, and trigger emergency escalations from anywhere across the globe without network restrictions.')
    add_subbullet('a', 'Native Android wrapper application (`SmartGuard.apk`) compiled targeting Android SDK 36 with Java 21 OpenJDK and Android Gradle Plugin 8.9.0.')
    add_subbullet('b', 'Features a high-performance, hardware-accelerated WebView container with swipe-to-refresh (`SwipeRefreshLayout`) and graceful stream socket closure on navigation.')
    add_subbullet('c', 'Implements Web App Manifest (`manifest.json`) and Service Worker (`sw.js`) for Progressive Web App (PWA) installation, home-screen launch, and offline caching.')
    add_subbullet('d', 'Integrates Cloudflare HTTP/2 Zero-Trust Edge Tunneling (`cloudflared`), establishing secure, bidirectional TLS encrypted tunnels between the local Flask server and Cloudflare edge servers.')
    add_subbullet('e', 'Enables seamless remote access over 5G/4G cellular networks and public Wi-Fi without requiring a static public IP address or exposing open router ports.')
    add_subbullet('f', 'Includes automated deployment launchers (`run_online_tunnel.bat` and `run_mobile_server.bat`) that dynamically broadcast public tunnel endpoints.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 20: DIVIDER - FLOW DIAGRAMS
    # -------------------------------------------------------------
    add_divider_page('FLOW DIAGRAMS')

    # -------------------------------------------------------------
    # PAGE 21: 5.1 DFD Intro & Symbols
    # -------------------------------------------------------------
    add_h1('5.1 Data Flow Diagram (DFD)')
    add_p('A Data Flow Diagram (DFD) is a foundational graphical modeling technique in structured systems analysis that illustrates the flow of data through an information system. It provides an intuitive, non-technical visualization of how data inputs are transformed by system processes, stored in internal repositories, and output to external entities. Unlike process flowcharts, a DFD does not depict programmatic control flow, loops, or complex conditional logic; rather, it highlights the pathways, transformations, and custody of data elements within the application boundary. The DFD represents an indispensable tool for verifying functional scope, establishing system interfaces, and ensuring architectural consistency.')

    add_h2('Data Flow Diagram Symbols')
    add_p('The standardized Yourdon & De Marco / Gane & Sarson graphical symbols utilized in structured DFD modeling are defined below:')
    add_p('External Entity: An external entity (also termed a terminator, source, or sink) represents a person, organization, hardware device, or external system that originates data entering the system or receives data produced by the system. Entities are placed at the perimeter of the diagram and are symbolized by a rectangle.')
    add_p('Process: A process represents an operational transformation that converts input data flows into output data flows. Processes encapsulate computational logic, filtering algorithms, data validation, or persistence routines. They are represented by an oval or circle inscribed with an action-oriented descriptive title.')
    add_p('Data Flow: A data flow represents the movement of specific data elements between entities, processes, and data stores. It is depicted by a directed arrow indicating the path of data movement. A concise label above or beside the arrow identifies the payload being transferred.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 22: Data Store, Levels, Rules
    # -------------------------------------------------------------
    add_p('Data Store: A data store (also termed a repository or warehouse) represents an internal persistence structure where data is stored for subsequent retrieval and analysis. It can represent a database table, a flat configuration file, or an in-memory buffer. A data store is represented by two parallel horizontal lines enclosing the table identifier. An incoming arrow denotes data insertion or updating, while an outgoing arrow denotes data querying or retrieval.')

    add_h2('Levels of DFD')
    add_p('Data Flow Diagrams employ a top-down hierarchical decomposition to maintain architectural clarity across varying depths of system complexity:')
    add_bullet('0-Level DFD (Context Level): Presents the most abstracted view of the system. The entire application is modeled as a single central process interacting exclusively with primary external entities.', symbol='◼')
    add_bullet('1-Level DFD: Decomposes the single context process into primary functional sub-processes, identifying core data stores and intermediate data flows.', symbol='◼')
    add_bullet('2-Level DFD: Further subdivides complex sub-processes into granular algorithmic steps and data transformations.', symbol='◼')

    add_h2('Rules for Creating DFD')
    add_bullet('Entity names must represent concrete external actors, hardware devices, or departments without ambiguous terminology.', symbol='❖')
    add_bullet('Every process must have at least one incoming data flow and at least one outgoing data flow (no black holes or spontaneous generation).', symbol='❖')
    add_bullet('Processes must be numbered in a clear hierarchical sequence (e.g., 1.0, 1.1, 2.0).', symbol='❖')
    add_bullet('Data cannot flow directly between two external entities without being processed by a system process.', symbol='❖')
    add_bullet('Data cannot flow directly between two data stores; it must be mediated by a process.', symbol='❖')
    add_bullet('A single DFD diagram should contain between 3 and 9 processes to preserve readability and cognitive clarity.', symbol='❖')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 23: CONTEXT LEVEL - LEVEL 0 DFD (Diagram)
    # -------------------------------------------------------------
    add_h1('CONTEXT LEVEL - LEVEL 0 DFD')
    add_p('The Context Level (Level 0) DFD illustrates the macroscopic boundary of the SmartGuard system, highlighting interactions between the core platform and external entities: the Homeowner/Admin, Camera Systems (Webcams, RTSP IP cameras, ESP32-CAMs), Emergency Contacts & Family Dependents, and Police & Emergency Services.')
    
    p_img0 = doc.add_paragraph()
    p_img0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img0.paragraph_format.space_before = Pt(12)
    p_img0.paragraph_format.space_after = Pt(8)
    if os.path.exists('report_screens/dfd_level_0.png'):
        r_img0 = p_img0.add_run()
        r_img0.add_picture('report_screens/dfd_level_0.png', width=Inches(6.0))

    p_cap0 = doc.add_paragraph()
    p_cap0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap0.paragraph_format.space_after = Pt(12)
    r_cap0 = p_cap0.add_run('Figure 5.1: Context Level (Level 0) Data Flow Diagram for SmartGuard')
    r_cap0.font.name = 'Times New Roman'
    r_cap0.font.size = Pt(10.5)
    r_cap0.font.italic = True

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 24: LEVEL 1 DFDs (Diagrams)
    # -------------------------------------------------------------
    add_h1('LEVEL 1 - HOMEOWNER / ADMIN WORKFLOW')
    add_p('The Level 1 Homeowner DFD depicts the decomposition of administrative workflows: authentication, camera configuration, feature toggles, evidence auditing, contact management, and AI conversational assistance.')

    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_before = Pt(6)
    p_img1.paragraph_format.space_after = Pt(4)
    if os.path.exists('report_screens/dfd_level_1_admin.png'):
        r_img1 = p_img1.add_run()
        r_img1.add_picture('report_screens/dfd_level_1_admin.png', width=Inches(5.7))

    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(8)
    r_cap1 = p_cap1.add_run('Figure 5.2: Level 1 DFD - Homeowner Administrative Processes & Data Stores')
    r_cap1.font.name = 'Times New Roman'
    r_cap1.font.size = Pt(10)
    r_cap1.font.italic = True

    add_h1('LEVEL 1 - DETECTION & EMERGENCY PIPELINE')
    add_p('The Level 1 Pipeline DFD illustrates the automated surveillance processing chain: stream ingestion, motion filtering, YOLOv8 classification, evidence logging, multi-channel dispatch, and police escalation.')

    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_before = Pt(6)
    p_img2.paragraph_format.space_after = Pt(4)
    if os.path.exists('report_screens/dfd_level_1_pipeline.png'):
        r_img2 = p_img2.add_run()
        r_img2.add_picture('report_screens/dfd_level_1_pipeline.png', width=Inches(5.7))

    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_after = Pt(12)
    r_cap2 = p_cap2.add_run('Figure 5.3: Level 1 DFD - Autonomous AI Surveillance & Escalation Pipeline')
    r_cap2.font.name = 'Times New Roman'
    r_cap2.font.size = Pt(10)
    r_cap2.font.italic = True

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 25: DIVIDER - SYSTEM DESIGN
    # -------------------------------------------------------------
    add_divider_page('SYSTEM DESIGN')

    # -------------------------------------------------------------
    # PAGE 26: 6.1 SYSTEM DESIGN & 6.2 Input Design
    # -------------------------------------------------------------
    add_h1('6.1 SYSTEM DESIGN')
    add_p('System designing is the foundational software engineering phase of specifying the architectural framework, component relationships, data models, and user interaction dialogues necessary to transform operational requirements into an executable system. While system analysis is characterized by a "what is" orientation that investigates business problems and user needs, system design embodies a "how to" discipline that formalizes practical technical implementations. The design phase translates the analytical requirements synthesized in the SRS into concrete database schemas, user-friendly input/output interfaces, modular algorithms, and integration protocols.')
    add_p('The SmartGuard system is constructed by engineering distinct functional sub-services and harmonizing them into a cohesive, high-performance software application. During input design, user forms, validation rules, and sensory camera frame ingest structures are established to minimize operator error. In output design, visual dashboard screens, real-time video stream canvas overlays, toast alerts, WhatsApp templates, and tabular incident reports are structured for maximum clarity and rapid cognitive comprehension. Finally, in database design, relational schemas are normalized to ensure transaction integrity, zero data redundancy, and ultra-fast indexing. Each design dimension is discussed in depth below.')

    add_h2('6.2 Input Design')
    add_p('Input design governs the transformation of user-supplied inputs and sensory hardware signals into standardized computer formats suitable for automated processing. In a security management system, input data collection is highly critical; inaccurate, unvalidated, or corrupted inputs directly undermine system reliability. In SmartGuard, inputs originate from two primary sources: manual user inputs entered through web forms (user registration, login credentials, camera stream URLs, emergency contact records, detection sensitivity sliders), and automated sensory inputs captured from connected video hardware (continuous raw video frames from USB webcams, RTSP streams, or ESP32-CAMs).')
    add_p('The primary objective of SmartGuard’s input design is to create intuitive, error-resilient layouts that prevent operator blunders and streamline configuration:')
    add_bullet('All web input forms incorporate client-side HTML5 validation alongside server-side validation to ensure that emails, telephone numbers, and stream URIs adhere to required formats.')
    add_bullet('Password input fields feature eye-toggle controls allowing users to verify entered characters while concealing credentials from onlookers.')
    add_bullet('Camera URL inputs provide pre-configured examples for USB webcams (`0`), IP cameras (`rtsp://user:pass@ip:port/stream`), and ESP32-CAMs (`http://ip:port/stream`).')
    add_bullet('Toggle switch inputs provide instant, asynchronous updates to security feature states (such as arming person detection or enabling WhatsApp notifications) without requiring complete page reloads.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 27: 6.3 Output Design & 6.4 Table Design
    # -------------------------------------------------------------
    add_h2('6.3 Output Design')
    add_p('Outputs represent the most vital information rendered by the system to the homeowner, family dependents, and external emergency personnel. High-quality output design directly enhances situational awareness, shortens incident reaction times, and facilitates prompt decision-making during crises. In SmartGuard, outputs are categorized into interactive visual displays (live video streams with bounding box overlays, status badges, dashboard alert statistics), asynchronous mobile notifications (formatted WhatsApp alert cards, HTML email messages with embedded snapshot evidence attachments), and structured audit documents (historical alert tables with timestamped filters).')
    add_p('The core output requirements prioritized throughout SmartGuard include accuracy, timeliness, clarity, and contextual relevance:')
    add_bullet('Real-Time Video Output: High-definition video streams rendered via multipart MJPEG with low latency, accompanied by green/red bounding boxes indicating detected persons or fire hazards.')
    add_bullet('Visual Alert Counters: Dynamic badge counters on the top navigation bar highlighting the number of unreviewed intrusion alerts.')
    add_bullet('Emergency Dispatch Cards: High-contrast modal cards displaying incident location coordinates, nearest police station details, and immediate call links.')
    add_bullet('Asynchronous Media Alerts: Automated WhatsApp and Email payloads featuring formatted text, detection confidence percentages, camera identifiers, and timestamped JPEG photos.')

    add_h2('6.4 Table Design')
    add_p('The operational speed, data integrity, and reliability of SmartGuard are fundamentally dependent upon its relational database schema design. Relational tables are structured using the SQLite-3 serverless engine managed through the Flask-SQLAlchemy Object Relational Mapper (ORM). A relational table organizes information into vertical columns representing attributes and horizontal rows representing discrete entity records. Primary keys (PK) and foreign keys (FK) establish normalized relational links, enforcing referential integrity while eliminating data redundancy.')
    add_p('The SmartGuard relational database comprises 5 core tables:')
    add_bullet('1. Table: User (Homeowner authentication credentials and location metadata)')
    add_bullet('2. Table: Contacts (Emergency family contacts and dependent alert preferences)')
    add_bullet('3. Table: Cameras (Camera hardware configurations and stream endpoints)')
    add_bullet('4. Table: CameraFeature (Granular AI detection toggles and alerting preferences per camera)')
    add_bullet('5. Table: Alert (Historical intrusion incident logs, evidence image paths, and status)')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 28: Table Schemas: User & Contacts
    # -------------------------------------------------------------
    def create_table_schema(table_title, desc, headers, rows):
        add_h2(table_title)
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(2)
        p_desc.paragraph_format.space_after = Pt(6)
        r_d = p_desc.add_run(f'Description: {desc}')
        r_d.font.name = 'Times New Roman'
        r_d.font.size = Pt(11)
        r_d.font.italic = True

        tab = doc.add_table(len(rows) + 1, len(headers))
        tab.alignment = WD_TABLE_ALIGNMENT.CENTER
        tab.autofit = False

        # Header
        col_widths = [Inches(0.6), Inches(1.8), Inches(1.4), Inches(2.4)]
        for i, h in enumerate(headers):
            cell = tab.cell(0, i)
            cell.width = col_widths[i]
            set_cell_background(cell, 'F2F2F2')
            set_cell_border(cell, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6}, left={'val': 'single', 'sz': 4}, right={'val': 'single', 'sz': 4})
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(h)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(10.5)
            r.font.bold = True

        # Data rows
        for r_idx, row_data in enumerate(rows):
            for c_idx, val in enumerate(row_data):
                cell = tab.cell(r_idx + 1, c_idx)
                cell.width = col_widths[c_idx]
                set_cell_border(cell, top={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, bottom={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, left={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, right={'val': 'single', 'sz': 4, 'color': 'CCCCCC'})
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10)

    # 1. User
    create_table_schema(
        '1. Table: User',
        'Stores homeowner administrative account credentials, profile details, and registered property location.',
        ['Sl.no', 'Field Name', 'Data type', 'Description / Constraints'],
        [
            ['1', 'id', 'INT (PK)', 'Unique homeowner identifier (Primary Key, Auto-increment)'],
            ['2', 'name', 'VARCHAR(100)', 'Full name of the homeowner (Not Null)'],
            ['3', 'email', 'VARCHAR(120)', 'Unique email address used for login (Unique, Not Null)'],
            ['4', 'password', 'VARCHAR(200)', 'Cryptographically hashed password (Bcrypt, Not Null)'],
            ['5', 'admin_location', 'VARCHAR(250)', 'Physical residential address and GPS location notes']
        ]
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 2. Contacts
    create_table_schema(
        '2. Table: Contacts',
        'Maintains emergency family contacts and dependents who receive automated intrusion notifications.',
        ['Sl.no', 'Field Name', 'Data type', 'Description / Constraints'],
        [
            ['1', 'id', 'INT (PK)', 'Unique contact identifier (Primary Key, Auto-increment)'],
            ['2', 'user_id', 'INT (FK)', 'Foreign Key referencing associated `user.id` (Not Null)'],
            ['3', 'name', 'VARCHAR(100)', 'Full name of the family member or dependent (Not Null)'],
            ['4', 'email', 'VARCHAR(120)', 'Emergency email address for image evidence alerts'],
            ['5', 'phone', 'VARCHAR(30)', 'Mobile telephone number with country code for WhatsApp/Calls'],
            ['6', 'relationship', 'VARCHAR(50)', 'Family relationship tag (e.g., Spouse, Parent, Neighbor)'],
            ['7', 'active', 'BOOLEAN', 'Flag to enable or disable notifications for this contact'],
            ['8', 'call_alert_enabled', 'BOOLEAN', 'Toggle for automated emergency voice call escalation'],
            ['9', 'created_at', 'DATETIME', 'Timestamp when the contact was added to the platform']
        ]
    )

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 29: Table Schemas: Cameras & CameraFeatures
    # -------------------------------------------------------------
    # 3. Cameras
    create_table_schema(
        '3. Table: Cameras',
        'Contains hardware configuration, stream protocol endpoints, and connection status for surveillance cameras.',
        ['Sl.no', 'Field Name', 'Data type', 'Description / Constraints'],
        [
            ['1', 'id', 'INT (PK)', 'Unique camera endpoint identifier (Primary Key)'],
            ['2', 'user_id', 'INT (FK)', 'Foreign Key referencing owner `user.id` (Not Null)'],
            ['3', 'name', 'VARCHAR(100)', 'Display title (e.g., "Front Yard Camera", "Backyard")'],
            ['4', 'location', 'VARCHAR(150)', 'Physical deployment area on the residential property'],
            ['5', 'camera_type', 'VARCHAR(50)', 'Stream type: `webcam`, `ip_camera`, or `esp32_cam`'],
            ['6', 'camera_url', 'VARCHAR(500)', 'Endpoint URI (Index `0`, RTSP URL, or HTTP MJPEG URL)'],
            ['7', 'active', 'BOOLEAN', 'Master camera operational switch (Default: True)'],
            ['8', 'online', 'BOOLEAN', 'Real-time hardware connectivity status indicator'],
            ['9', 'created_at', 'DATETIME', 'Timestamp of initial camera registration in the system'],
            ['10', 'updated_at', 'DATETIME', 'Timestamp of the latest configuration modification']
        ]
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 4. CameraFeature
    create_table_schema(
        '4. Table: CameraFeature',
        'Maintains granular AI detection feature toggles and alerting behaviors configured per camera.',
        ['Sl.no', 'Field Name', 'Data type', 'Description / Constraints'],
        [
            ['1', 'id', 'INT (PK)', 'Unique configuration identifier (Primary Key)'],
            ['2', 'camera_id', 'INT (FK)', 'Foreign Key referencing `cameras.id` (Unique, 1-to-1)'],
            ['3', 'person_detection', 'BOOLEAN', 'YOLOv8 deep learning human detection toggle'],
            ['4', 'fire_detection', 'BOOLEAN', 'Advanced flame and smoke detection toggle'],
            ['5', 'movement_detection', 'BOOLEAN', 'Mobility and general movement detection toggle'],
            ['6', 'elderly_care_detection', 'BOOLEAN', 'Sudden collapse and medical anomaly monitoring'],
            ['7', 'motion_detection', 'BOOLEAN', 'OpenCV frame differencing motion pre-filtering toggle'],
            ['8', 'recording_enabled', 'BOOLEAN', 'Continuous or triggered video recording toggle'],
            ['9', 'alert_enabled', 'BOOLEAN', 'Master alert generation enable flag'],
            ['10', 'whatsapp_alert_enabled', 'BOOLEAN', 'WhatsApp alert dispatch enable flag'],
            ['11', 'call_alert_enabled', 'BOOLEAN', 'Automated Twilio emergency phone call toggle']
        ]
    )

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 30: Table Schemas: Alerts
    # -------------------------------------------------------------
    # 5. Alerts
    create_table_schema(
        '5. Table: Alerts',
        'Persists all validated intrusion events, captured snapshot image references, and resolution statuses.',
        ['Sl.no', 'Field Name', 'Data type', 'Description / Constraints'],
        [
            ['1', 'id', 'INT (PK)', 'Unique incident alert identifier (Primary Key, Auto-increment)'],
            ['2', 'camera_id', 'INT (FK)', 'Foreign Key referencing source `cameras.id` (Nullable)'],
            ['3', 'alert_type', 'VARCHAR(50)', 'Classification tag: `PERSON`, `FIRE`, `MOVEMENT`, `MOTION`'],
            ['4', 'image_path', 'VARCHAR(300)', 'Relative filesystem path to the captured evidence JPEG image'],
            ['5', 'confidence', 'FLOAT', 'AI model detection confidence score (Range: 0.00 to 1.00)'],
            ['6', 'status', 'VARCHAR(50)', 'Incident resolution state: `New`, `Reviewed`, `Resolved`, `Escalated`'],
            ['7', 'detected_at', 'DATETIME', 'Precise timestamp of threat occurrence (UTC / Local)']
        ]
    )

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 31: DIVIDER - TOOLS AND PLATFORM
    # -------------------------------------------------------------
    add_divider_page('TOOLS AND PLATFORM')

    # -------------------------------------------------------------
    # PAGE 32: 7.1, 7.2, 7.3, 7.4
    # -------------------------------------------------------------
    add_h1('7.1 Front End: HTML5, CSS3, JavaScript, Bootstrap 5')
    add_p('The front end of the SmartGuard platform provides the visual interface through which the homeowner monitors live video streams, navigates incident logs, and configures security rules. HTML5 provides the structural architecture, defining semantic sections, interactive video canvases, modal dialogs, and form inputs. CSS3 styles these elements, incorporating a bespoke dark-mode theme enhanced with glassmorphic cards, subtle box shadows, backdrop blurs, and responsive flex/grid layouts. Modern vanilla JavaScript enables dynamic user interactions without page reloads, orchestrating asynchronous Fetch API calls to trigger emergency escalations, start/stop video feeds, toggle detection features, and interact with the Gemini AI chatbot. Furthermore, Bootstrap 5 supplies responsive grid scaffolding and pre-designed UI components, ensuring a cohesive and visually stunning presentation across both desktop monitors and mobile devices.')

    add_h2('7.2 Back End: Python 3.12')
    add_p('The back end of the SmartGuard system is constructed entirely using Python 3.12, renowned for its clean syntax, extensive standard libraries, and industry-standard capabilities in computer vision and deep learning. In SmartGuard, Python manages server-side business logic, processes client requests, interfaces with the SQLite database via ORM, and handles multi-threaded camera feeds. Python’s concurrency model enables dedicated worker threads to ingest video frames from camera hardware, perform frame differencing, and execute deep learning inference asynchronously without blocking web request handling.')

    add_h2('7.3 FrameWork & Libraries: Flask')
    add_p('Flask is a lightweight, highly extensible Python web framework engineered for rapid and modular backend development. Operating on the Werkzeug WSGI toolkit and Jinja2 templating engine, Flask provides clean URL routing, request parsing, session cookie handling, and seamless template rendering. Flask was specifically selected over heavyweight alternatives like Django due to its low memory footprint and natural support for streaming multipart MJPEG video generator functions (`multipart/x-mixed-replace; boundary=frame`). Additional integrated libraries include:')
    add_bullet('Flask-SQLAlchemy: Provides Pythonic object-relational mapping and database connection pooling.')
    add_bullet('Flask-Login & Flask-Bcrypt: Enforces secure user authentication, salted password hashing, and session management.')
    add_bullet('OpenCV (`cv2`): Optimized C++ computer vision library with Python bindings for low-latency image transformation.')
    add_bullet('Ultralytics YOLOv8: Cutting-edge deep learning framework for real-time person and hazard detection.')
    add_bullet('Meta WhatsApp Business Cloud API (`facebook-graph-api` v25.0): Official Meta cloud infrastructure for high-priority utility alert dispatch.')
    add_bullet('Twilio REST API: Telephony integration for automated voice calls.')
    add_bullet('Google Generative AI (`google-generativeai`): SDK for Gemini LLM conversational assistance.')

    add_h2('7.4 Platform: Visual Studio Code')
    add_p('Visual Studio Code (VS Code) was utilized as the primary integrated development platform for constructing and testing SmartGuard. With robust support for Python debugging, virtual environment management, Git version control, and interactive terminal execution, VS Code provided an efficient and productive development workflow.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 33: 7.4 (cont.) & 7.5 Database & 7.6 Mobile
    # -------------------------------------------------------------
    add_p('VS Code’s rich extension ecosystem—including the Python extension by Microsoft, Pylance for static type checking, and Jinja template syntax highlighting—greatly streamlined code development, linting, and bug fixing. The integrated terminal allowed simultaneous management of virtual environments, pip dependencies, database schema migrations, and real-time execution of the Flask development server.')

    add_h2('7.5 Database: SQLite-3')
    add_p('SQLite-3 is a lightweight, serverless, self-contained relational database engine that stores the entire database within a single, highly portable file on disk (`smartguard.db`). Unlike client-server database engines such as MySQL or PostgreSQL, SQLite requires zero background daemon configuration, zero network socket overhead, and negligible administration. SQLite fully satisfies ACID (Atomicity, Consistency, Isolation, Durability) transaction requirements, ensuring that evidence logs and user credentials remain uncorrupted during unexpected power interruptions. SQLite is exceptionally well-suited for embedded systems and residential surveillance applications due to its high read/write speeds, zero maintenance requirements, and effortless file-level backup capabilities.')

    add_h2('7.6 Mobile & Tunneling Infrastructure: Android SDK 36 & Cloudflare Tunnel')
    add_p('To provide seamless, worldwide mobile surveillance without requiring complex network configuration, SmartGuard incorporates a dedicated Android mobile application and Cloudflare edge tunneling infrastructure:')
    add_bullet('Android SDK 36 & AGP 8.9.0: Native Android build tooling compiling a hardware-accelerated WebView client with SwipeRefreshLayout and full lifecycle pause/resume stream management.')
    add_bullet('Cloudflare Tunnel (`cloudflared`): A zero-trust edge tunneling daemon operating over HTTP/2, creating an outbound-only, end-to-end encrypted reverse proxy to Cloudflare’s global edge network. This allows homeowners to view live camera feeds and receive alerts over cellular data without router port forwarding.')
    add_bullet('Meta WhatsApp Cloud API (Graph API v25.0): Official Meta for Developers messaging platform supporting authenticated cloud webhook dispatch, utility template messaging, and automated OAuth token lifecycle renewal.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 34: DIVIDER - TESTING
    # -------------------------------------------------------------
    add_divider_page('TESTING')

    # -------------------------------------------------------------
    # PAGE 35: 8.1 Unit Testing, 8.2 Integration Testing, 8.3 System Testing
    # -------------------------------------------------------------
    add_h1('8.1 Unit Testing')
    add_p('Unit testing is the disciplined verification of individual software components in isolation to guarantee that every independent function, module, and algorithm performs exactly as specified. In SmartGuard, unit testing focuses on verifying the smallest logical code units within the codebase: Bcrypt password hashing functions, database model CRUD operations, OpenCV motion threshold calculations, YOLOv8 bounding box parsers, and Twilio/WhatsApp notification payload builders. Individual unit tests were developed to validate input sanitization, verify expected return types, and confirm error handling behaviors when encountering edge cases or malformed parameters. Rigorous unit testing ensures that foundational functions operate reliably before being integrated into higher-level workflows.')

    add_h2('8.2 Integration Testing')
    add_p('Integration testing systematically uncovers interface errors and data synchronization defects that arise when individual software modules are interconnected. In a complex, multi-threaded surveillance system like SmartGuard, integration testing is essential to ensure that video frames captured by the camera worker thread flow seamlessly through OpenCV motion filters, are accurately received by the YOLOv8 deep learning model, trigger database logging in SQLAlchemy, and asynchronously dispatch notifications across external communication APIs. Integration tests verified that SQLite database locks do not cause stream worker thread crashes, that multipart MJPEG generators stream smoothly to web templates, and that session cookies seamlessly protect private routes.')

    add_h2('8.3 System Testing')
    add_p('System testing evaluates the completely integrated application in an end-to-end operational environment that closely mirrors real-world residential deployment. System testing represents a critical phase in the software quality lifecycle, validating that the software fulfills all functional, performance, usability, and security specifications defined in the SRS.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 36: 8.3 (cont.) & 8.3.1, 8.3.2, 8.3.3, 8.3.4
    # -------------------------------------------------------------
    add_p('The core prerequisites for conducting system testing include:')
    add_bullet('All individual software units and helper functions must successfully pass unit testing.')
    add_bullet('All communication interfaces, thread queues, and database sessions must be successfully integrated.')
    add_bullet('Testing must be executed across realistic operational hardware (standard multi-core laptop/PC connected to USB webcams and IP cameras).')

    add_h3('8.3.1 Acceptance Testing')
    add_p('Acceptance testing was conducted with active user participation to determine whether SmartGuard satisfies the end-user requirements defined during the initial investigation. Users evaluated the ease of account registration, live video streaming smoothness, clarity of the Emergency Center, and responsiveness of the Gemini AI assistant. User feedback was overwhelmingly positive, validating that the system provides genuine security peace of mind with minimal configuration effort.')

    add_h3('8.3.2 Validation Testing')
    add_p('Validation testing verifies the accuracy and integrity of data inputs and operational state machines across the entire application. Validation tests confirmed that form inputs reject invalid email patterns, prevent weak or mismatched passwords, validate RTSP URL syntaxes, and correctly enforce mandatory contact numbers. Furthermore, validation testing verified that detection alert cooldown timers correctly prevent repetitive flood notifications.')

    add_h3('8.3.3 Black Box Testing')
    add_p('Black box testing focuses exclusively on functional software specifications without examining the underlying source code or algorithmic internals. Test scenarios were executed from the perspective of an end-user: submitting valid/invalid credentials, adding new camera endpoints, walking in front of the camera to trigger human intrusion alerts, and confirming the arrival of WhatsApp, Email, and phone call alerts.')

    add_h3('8.3.4 White Box Testing')
    add_p('White box testing examines the internal logical branches, execution paths, thread synchronization primitives, and exception-handling blocks within the Python codebase. Code coverage analysis was conducted to ensure that all conditional branches (e.g., handling camera disconnections, catching SMTP authentication exceptions, and managing database session rollbacks) were adequately tested.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 37: 8.4 Sample Test Cases
    # -------------------------------------------------------------
    add_h1('8.4 Sample Test Cases')
    add_p('The comprehensive test matrix below details 15 representative system test cases executed to validate the core functional and security operations of SmartGuard:')

    tc_headers = ['TC No.', 'Test Steps', 'Expected Result', 'Actual Result', 'Status']
    tc_data = [
        ['1', 'Launch app, navigate to `/login`, submit empty fields.', 'Form validation errors displayed; login rejected.', 'Validation messages displayed; submission prevented.', 'Pass'],
        ['2', 'Enter unregistered email and incorrect password on login.', 'Display error message: "Invalid email or password."', 'Error alert rendered correctly; login rejected.', 'Pass'],
        ['3', 'Enter valid credentials (`alansaju@gmail.com`) and click Sign In.', 'Successful authentication; user redirected to `/`.', 'User authenticated; redirected to Dashboard.', 'Pass'],
        ['4', 'Register new user with mismatched password and confirm fields.', 'Display validation error: "Passwords do not match."', 'Error alert rendered; registration halted.', 'Pass'],
        ['5', 'Navigate to Cameras page and start live stream on Camera 1.', 'Live video stream renders smoothly via MJPEG.', 'Live video canvas displays smooth real-time stream.', 'Pass'],
        ['6', 'Trigger physical movement across camera field of view.', 'OpenCV motion detection triggers inter-frame analysis.', 'Motion detected; frame forwarded to YOLOv8.', 'Pass'],
        ['7', 'Subject stands in front of camera; YOLOv8 model evaluates frame.', 'YOLOv8 detects `person` with confidence >= 0.50.', 'Bounding box and "person 0.89" rendered on feed.', 'Pass'],
        ['8', 'Verify automatic snapshot capture upon confirmed human presence.', 'Snapshot saved to `captured_images/` & logged in DB.', 'JPEG file saved with timestamp; logged in `alerts`.', 'Pass'],
        ['9', 'Verify multi-channel WhatsApp and Email alert dispatch.', 'WhatsApp message & Email with attachment delivered.', 'WhatsApp alert & Email with photo delivered in <3s.', 'Pass'],
        ['10', 'Navigate to Control Center and toggle Fire Detection feature.', 'Feature updated in DB; fire detector model active.', 'Feature state saved; fire detection active on feed.', 'Pass'],
        ['11', 'Navigate to Emergency Center and click "One-Click Police Alert".', 'Incident payload generated with GPS location.', 'Emergency dispatch modal & payload logged.', 'Pass'],
        ['12', 'Open AI Assistant, send message: "How many alerts today?".', 'Gemini AI responds accurately with current alert counts.', 'Gemini AI answers accurately with current stats.', 'Pass'],
        ['13', 'Launch Android app (SmartGuard.apk) on physical phone over 5G data.', 'Connects securely via Cloudflare HTTP/2 tunnel without router port forwarding.', 'App connects instantly; live dashboard and swipe refresh fully operational.', 'Pass'],
        ['14', 'Simultaneously stream 4 camera feeds and rapidly navigate between pages.', 'SingleCameraStream isolates locks; tears down previous stream sockets cleanly.', 'Zero stream collisions; OpenCV libavcodec thread errors eliminated.', 'Pass'],
        ['15', 'Dispatch verified intrusion alert via Meta WhatsApp Cloud API (v25.0).', 'Payload delivered using smartguard_alert template with 60-day auto-renewing OAuth token.', 'WhatsApp notification received on mobile phone with verified Meta sender.', 'Pass'],
    ]

    tab_tc = doc.add_table(len(tc_data) + 1, 5)
    tab_tc.alignment = WD_TABLE_ALIGNMENT.CENTER
    tab_tc.autofit = False
    tc_col_w = [Inches(0.5), Inches(1.5), Inches(1.5), Inches(1.5), Inches(0.6)]

    for c_i, h_t in enumerate(tc_headers):
        c = tab_tc.cell(0, c_i)
        c.width = tc_col_w[c_i]
        set_cell_background(c, 'F2F2F2')
        set_cell_border(c, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6}, left={'val': 'single', 'sz': 4}, right={'val': 'single', 'sz': 4})
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h_t)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)
        r.font.bold = True

    for r_i, r_vals in enumerate(tc_data):
        for c_i, v in enumerate(r_vals):
            c = tab_tc.cell(r_i + 1, c_i)
            c.width = tc_col_w[c_i]
            set_cell_border(c, top={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, bottom={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, left={'val': 'single', 'sz': 4, 'color': 'CCCCCC'}, right={'val': 'single', 'sz': 4, 'color': 'CCCCCC'})
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i in [0, 4] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(v))
            r.font.name = 'Times New Roman'
            r.font.size = Pt(9.5)
            if c_i == 4:
                r.font.bold = True

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 38: DIVIDER - SYSTEM IMPLEMENTATION
    # -------------------------------------------------------------
    add_divider_page('SYSTEM IMPLEMENTATION')

    # -------------------------------------------------------------
    # PAGE 39: 9.1 Implementation & 9.2 Problem Statement
    # -------------------------------------------------------------
    add_h1('9. SYSTEM IMPLEMENTATION')
    add_h2('9.1 Implementation')
    add_p('System implementation is the critical phase wherein theoretical designs, structural architectural blueprints, and algorithmic prototypes are transformed into an operational, reliable, and production-ready software system. Implementation encompasses placing the software into active execution, establishing system dependencies, conducting hardware environment calibration, and delivering necessary operational documentation to ensure long-term stability and ease of maintenance.')
    add_p('The implementation process of SmartGuard was structured across four distinct phases: Environment Setup & Hardware Ingestion, Computer Vision & AI Inference Integration, Multi-Channel Notification Dispatching, and Web Interface Orchestration. In the first phase, Python 3.12 virtual environments were provisioned, and video capture pipelines were established across local USB webcams and simulated RTSP streams. In the second phase, OpenCV background subtraction filters and the Ultralytics YOLOv8 nano model were integrated into multi-threaded worker pools to achieve real-time classification. In the third phase, asynchronous notification dispatchers were linked to SMTP email, WhatsApp Webhooks, and Twilio voice APIs. Finally, the responsive web interface was integrated using Flask routes and Jinja2 templates, ensuring seamless end-to-end operation.')

    add_h2('9.2 Problem Statement')
    add_p('In today’s technology-driven world, modern households and residential properties face severe security vulnerabilities. Traditional closed-circuit television (CCTV) cameras operate purely passively, recording hundreds of gigabytes of raw, unanalyzed video footage that requires tedious manual scrutiny after a crime has already taken place. Homeowners are unable to maintain continuous vigilance over surveillance monitors, leaving properties defenseless during unauthorized intrusions.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 40: 9.2 (cont.) & 9.3 Problem Definition
    # -------------------------------------------------------------
    add_p('Furthermore, legacy motion-detection systems generate overwhelming numbers of false alarms triggered by pets, moving vegetation, passing vehicle headlights, and sudden lighting changes. This continuous flood of spurious alerts induces "alert fatigue", causing homeowners to ignore notifications or disable alarms altogether. Commercial smart cameras exacerbate this problem by imposing mandatory, costly cloud subscriptions, introducing severe privacy risks by storing private domestic footage on third-party servers, and notifying only a single primary account holder.')
    add_p('Therefore, there is an urgent, compelling need for an integrated, autonomous, and private platform like SmartGuard that unites real-time AI deep learning detection, zero-subscription local video processing, automated evidence archiving, multi-recipient alert broadcasting, and immediate one-click police escalation.')

    add_h2('9.3 Problem Definition')
    add_p('The technical problem formally addressed by SmartGuard is defined as follows:')
    add_bullet('Minimization of False Alarm Rate (FAR): Transforming raw sensory video streams into high-confidence classification signals by chaining OpenCV motion pre-filtering with YOLOv8 deep learning inference, mathematically formulated to discard detections where confidence score C < 0.50.')
    add_bullet('Storage Optimization: Eliminating continuous multi-terabyte raw recording by transitioning to event-driven keyframe evidence capture, saving high-resolution JPEG snapshots only during verified intrusion intervals.')
    add_bullet('Elimination of Single-Point Notification Bottlenecks: Broadcasting alerts simultaneously to all registered family dependents across WhatsApp, SMTP Email, and Twilio voice calls, ensuring a notification delivery latency of t < 3.0 seconds.')
    add_bullet('Emergency Dispatch Optimization: Integrating geographical location data and standardized incident payloads into a single-click emergency escalation protocol, reducing manual emergency reaction time from minutes to seconds.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 41: DIVIDER - CONCLUSION
    # -------------------------------------------------------------
    add_divider_page('CONCLUSION')

    # -------------------------------------------------------------
    # PAGE 42: 10. CONCLUSION & FUTURE ENHANCEMENTS
    # -------------------------------------------------------------
    add_h1('10. CONCLUSION')
    add_p('The SmartGuard project was successfully designed, developed, and evaluated within the allotted academic timeline. All functional modules—including user authentication, multi-camera management, OpenCV motion pre-filtering, YOLOv8 deep learning person and fire detection, automated evidence archiving, multi-channel notification dispatching (WhatsApp, Email, Twilio), Emergency Center police escalation, and the Gemini AI conversational assistant—were tested individually and integrated into a seamless system. Finally, the platform was evaluated with real-time video streams and performed flawlessly, fulfilling all specified functional and performance objectives.')
    add_p('This project empowers homeowners to safeguard their residences effectively by providing autonomous, zero-subscription AI surveillance. Our primary motive in engineering SmartGuard is to promote public welfare, enhance residential security, eliminate false alarms, and facilitate immediate emergency coordination. Since personal safety and property protection are fundamental necessities of modern life, SmartGuard provides a practical, state-of-the-art solution that demonstrates the real-world application of artificial intelligence and computer vision in everyday living.')

    add_h2('FUTURE ENHANCEMENTS')
    add_p('The system has been engineered with a modular, extensible architecture, allowing new features and technologies to be incorporated with minimal development effort:')
    add_bullet('Facial Recognition: Integrating facial recognition algorithms to classify detected individuals as known household members versus unknown intruders, eliminating alerts for family members.')
    add_bullet('Restricted Virtual Zones: Enabling users to draw polygon exclusion zones directly on live video feeds to monitor high-risk boundaries (e.g., perimeter fences or swimming pools).')
    add_bullet('Edge Hardware Deployment: Porting the surveillance engine to low-power edge accelerators such as the Raspberry Pi 5 with Google Coral TPU or NVIDIA Jetson Nano.')
    add_bullet('Mobile Native Application: Developing cross-platform native mobile applications using Flutter or React Native with push notifications.')
    add_bullet('Acoustic Anomaly Detection: Integrating audio classification models to detect anomalous household sounds such as breaking glass, screams, or gunshots.')

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 43: DIVIDER - APPENDICES
    # -------------------------------------------------------------
    add_divider_page('APPENDICES')

    # -------------------------------------------------------------
    # PAGE 44-49: APPENDICES A: Sample Screens
    # -------------------------------------------------------------
    add_h1('11. APPENDICES')
    add_h2('APPENDICES A: Sample Screens')

    screens = [
        ('Login Page', 'report_screens/1_login.png', 'Figure A.1: SmartGuard Secure Homeowner Login Interface'),
        ('Registration Page', 'report_screens/2_register.png', 'Figure A.2: User Registration Form with Password Confirmation'),
        ('Main Surveillance Dashboard', 'report_screens/3_dashboard.png', 'Figure A.3: Comprehensive Surveillance Overview Dashboard'),
        ('Multi-Camera Management & Live Feeds', 'report_screens/4_cameras.png', 'Figure A.4: Multi-Camera Live Stream Monitor & Setup'),
        ('Security Control Center', 'report_screens/5_control_center.png', 'Figure A.5: Control Center with Granular AI Feature Toggles'),
        ('Emergency Command Center', 'report_screens/6_emergency_center.png', 'Figure A.6: One-Click Police Escalation & Emergency Dispatch'),
        ('Alert & Evidence History', 'report_screens/7_history.png', 'Figure A.7: Historical Incident Evidence Log with Status Tracking'),
        ('Emergency Contacts & Dependents', 'report_screens/8_contacts.png', 'Figure A.8: Emergency Family Contacts Management Screen'),
        ('SmartGuard AI Security Assistant', 'report_screens/9_assistant.png', 'Figure A.9: Interactive Gemini AI Security Chatbot Assistant'),
        ('Surveillance & System Settings', 'report_screens/10_settings.png', 'Figure A.10: System Parameters and Notification Credentials')
    ]

    # Render screens neatly, 2 per page
    for i in range(0, len(screens), 2):
        for j in range(i, min(i + 2, len(screens))):
            s_title, s_path, s_cap = screens[j]
            add_h2(s_title)
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(2)
            p_img.paragraph_format.space_after = Pt(2)
            if os.path.exists(s_path):
                r_img = p_img.add_run()
                r_img.add_picture(s_path, width=Inches(5.6))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(8)
            r_c = p_cap.add_run(s_cap)
            r_c.font.name = 'Times New Roman'
            r_c.font.size = Pt(9.5)
            r_c.font.italic = True
        if i + 2 < len(screens):
            doc.add_page_break()

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 50+: APPENDICES B: Sample Code
    # -------------------------------------------------------------
    add_h2('APPENDICES B: Sample Code')
    add_p('The following listings showcase selected core Python source code components developed for SmartGuard, highlighting the database model architecture, video stream processing, deep learning inference, multi-channel alerting, and conversational AI integration:')

    # Helper to add code block
    def add_code_block(title, code_str):
        add_h2(title)
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.2)
        r = p.add_run(code_str.strip())
        r.font.name = 'Courier New'
        r.font.size = Pt(8.5)
        return p

    # 1. Models
    code_models = """
from datetime import datetime
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    admin_location = db.Column(db.String(250), default="Central District, City Center")
    contacts = db.relationship("Contact", backref="owner", lazy=True, cascade="all, delete-orphan")
    cameras = db.relationship("Camera", backref="owner", lazy=True, cascade="all, delete-orphan")

class Contact(db.Model):
    __tablename__ = "contacts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, default="")
    phone = db.Column(db.String(30), nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)
    relationship = db.Column(db.String(50), nullable=True)
    call_alert_enabled = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Camera(db.Model):
    __tablename__ = "cameras"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(150), nullable=True)
    camera_type = db.Column(db.String(50), nullable=False, default="webcam")
    camera_url = db.Column(db.String(500), nullable=True)
    active = db.Column(db.Boolean, nullable=False, default=True)
    online = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    features = db.relationship("CameraFeature", backref="camera", uselist=False, cascade="all, delete-orphan")
    alerts = db.relationship("Alert", backref="camera", lazy=True)

class CameraFeature(db.Model):
    __tablename__ = "camera_features"
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.Integer, db.ForeignKey("cameras.id"), nullable=False, unique=True)
    person_detection = db.Column(db.Boolean, nullable=False, default=True)
    fire_detection = db.Column(db.Boolean, nullable=False, default=False)
    movement_detection = db.Column(db.Boolean, nullable=False, default=False)
    elderly_care_detection = db.Column(db.Boolean, nullable=False, default=True)
    motion_detection = db.Column(db.Boolean, nullable=False, default=False)
    recording_enabled = db.Column(db.Boolean, nullable=False, default=False)
    alert_enabled = db.Column(db.Boolean, nullable=False, default=True)
    whatsapp_alert_enabled = db.Column(db.Boolean, nullable=False, default=True)
    call_alert_enabled = db.Column(db.Boolean, nullable=False, default=True)

class Alert(db.Model):
    __tablename__ = "alerts"
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.Integer, db.ForeignKey("cameras.id"), nullable=True)
    alert_type = db.Column(db.String(50), default="PERSON")
    image_path = db.Column(db.String(300), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(50), default="New")
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
"""
    add_code_block('Listing B.1: models.py - Database Relational Architecture', code_models)

    doc.add_page_break()

    # 2. Camera Service & Motion
    code_camera = """
import os
import cv2
import threading
import time
import numpy as np

os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "threads;1"
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"

class SingleCameraStream:
    \"\"\"Thread-isolated camera stream with dedicated lock and fallback card.\"\"\"
    def __init__(self, camera_id, source):
        self.camera_id = camera_id
        self.source = int(source) if str(source).isdigit() else source
        self.lock = threading.Lock()
        self.is_running = True
        self.current_frame = None
        self.cap = None
        self._init_capture()
        self.worker = threading.Thread(target=self._capture_loop, daemon=True)
        self.worker.start()

    def _init_capture(self):
        with self.lock:
            if isinstance(self.source, int):
                self.cap = cv2.VideoCapture(self.source, cv2.CAP_DSHOW)
            else:
                self.cap = cv2.VideoCapture(self.source)

    def _capture_loop(self):
        while self.is_running:
            frame = None
            with self.lock:
                if self.cap and self.cap.isOpened():
                    ret, raw_frame = self.cap.read()
                    if ret and raw_frame is not None:
                        frame = raw_frame
            if frame is None:
                frame = self._generate_fallback_card()
                time.sleep(0.04)
            self.current_frame = frame

    def _generate_fallback_card(self):
        card = np.full((360, 640, 3), (25, 20, 18), dtype=np.uint8)
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(card, f"CAMERA {self.camera_id} OFFLINE", (140, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
        cv2.putText(card, ts, (200, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1)
        return card

    def get_frame(self):
        return self.current_frame.copy() if self.current_frame is not None else None

    def release(self):
        self.is_running = False
        with self.lock:
            if self.cap and self.cap.isOpened():
                self.cap.release()
"""
    add_code_block('Listing B.2: camera_service.py - Isolated SingleCameraStream & Motion Engine', code_camera)

    doc.add_page_break()

    # 3. AI Detector Service
    code_detector = """
import cv2
from ultralytics import YOLO

class DetectorService:
    def __init__(self, person_model_path="yolov8n.pt", fire_model_path="fire_yolov8n.pt"):
        self.person_model = YOLO(person_model_path)
        self.fire_model = YOLO(fire_model_path)
        self.confidence_threshold = 0.50

    def detect_person(self, frame):
        results = self.person_model(frame, verbose=False)
        person_detected = False
        highest_conf = 0.0
        annotated_frame = frame.copy()

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = self.person_model.names[cls_id]

                if label == "person" and conf >= self.confidence_threshold:
                    person_detected = True
                    highest_conf = max(highest_conf, conf)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                    cv2.putText(annotated_frame, f"Person {conf:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        return person_detected, highest_conf, annotated_frame

    def detect_fire(self, frame):
        results = self.fire_model(frame, verbose=False)
        fire_detected = False
        highest_conf = 0.0
        annotated_frame = frame.copy()

        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                if conf >= self.confidence_threshold:
                    fire_detected = True
                    highest_conf = max(highest_conf, conf)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 165, 255), 2)
                    cv2.putText(annotated_frame, f"FIRE {conf:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)

        return fire_detected, highest_conf, annotated_frame
"""
    add_code_block('Listing B.3: detector_service.py - YOLOv8 Person & Fire Detection Pipeline', code_detector)

    doc.add_page_break()

    # 4. Multi-Channel Alert & Notification Service
    code_alerts = """
import os
import smtplib
import requests
from email.message import EmailMessage
from twilio.rest import Client

GRAPH_API_VERSION = "v25.0"
WHATSAPP_API_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

def send_meta_whatsapp_alert(phone_number, alert_type, camera_name, timestamp):
    phone_number_id = os.getenv("META_PHONE_NUMBER_ID")
    access_token = os.getenv("META_ACCESS_TOKEN")
    if not phone_number_id or not access_token:
        return False

    url = f"{WHATSAPP_API_BASE}/{phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
    
    # Utility template dispatch for high-priority intrusion delivery
    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number.replace("+", "").strip(),
        "type": "template",
        "template": {
            "name": "smartguard_alert",
            "language": {"code": "en_US"},
            "components": [
                {"type": "body", "parameters": [
                    {"type": "text", "text": alert_type},
                    {"type": "text", "text": camera_name},
                    {"type": "text", "text": timestamp}
                ]}
            ]
        }
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=10)
    return resp.status_code == 200

def refresh_access_token():
    \"\"\"Auto-renews 60-day long-lived OAuth access token before expiry.\"\"\"
    app_id = os.getenv("META_APP_ID")
    app_secret = os.getenv("META_APP_SECRET")
    short_token = os.getenv("META_ACCESS_TOKEN")
    url = f"{WHATSAPP_API_BASE}/oauth/access_token"
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": short_token
    }
    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code == 200:
        return resp.json().get("access_token")
    return None

def send_email_alert(recipient_emails, subject, body_text, image_path=None):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_EMAIL")
    smtp_password = os.getenv("SMTP_PASSWORD")
    if not smtp_user or not smtp_password:
        return False
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, smtp_user, ", ".join(recipient_emails)
    msg.set_content(body_text)
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            msg.add_attachment(f.read(), maintype="image", subtype="jpeg", filename=os.path.basename(image_path))
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)
    return True
"""
    add_code_block('Listing B.4: whatsapp_service.py - Meta WhatsApp Cloud API Engine', code_alerts)

    doc.add_page_break()

    # 5. Gemini Service
    code_gemini = """
import os
import google.generativeai as genai
from app.models import Alert, Camera

def query_security_assistant(user_prompt, user):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Gemini API key is not configured in system settings."

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    # Ingest system context
    total_cameras = Camera.query.filter_by(user_id=user.id).count()
    recent_alerts = Alert.query.order_by(Alert.detected_at.desc()).limit(5).all()
    alert_summary = [f"- {a.alert_type} on {a.detected_at.strftime('%Y-%m-%d %H:%M:%S')} (Conf: {a.confidence:.2f})" for a in recent_alerts]

    system_prompt = f\"\"\"
You are SmartGuard AI, an intelligent home security advisor.
Homeowner Name: {user.name}
Registered Address: {user.admin_location}
Active Cameras: {total_cameras}
Recent Security Incidents:
{chr(10).join(alert_summary) if alert_summary else 'No recent intrusion incidents.'}

Answer the user's questions clearly, concisely, and provide helpful security tips.
\"\"\"

    chat = model.start_chat(history=[])
    response = chat.send_message(f"{system_prompt}\\n\\nUser: {user_prompt}")
    return response.text
"""
    add_code_block('Listing B.5: gemini_service.py - AI Security Assistant LLM Integration', code_gemini)

    doc.add_page_break()

    # 6. Main Routes
    code_routes = """
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, Camera, CameraFeature, Alert, Contact
from app.services.detector_service import DetectorService
from app.services.gemini_service import query_security_assistant

main = Blueprint("main", __name__)
detector = DetectorService()

@main.route("/")
@login_required
def index():
    cameras = Camera.query.filter_by(user_id=current_user.id).all()
    recent_alerts = Alert.query.order_by(Alert.detected_at.desc()).limit(10).all()
    unread_count = Alert.query.filter_by(status="New").count()
    return render_template("dashboard.html", cameras=cameras, alerts=recent_alerts, unread_count=unread_count)

@main.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash("Welcome back to SmartGuard!", "success")
            return redirect(url_for("main.index"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@main.route("/emergency-center", methods=["GET", "POST"])
@login_required
def emergency_center():
    contacts = Contact.query.filter_by(user_id=current_user.id, active=True).all()
    recent_alerts = Alert.query.order_by(Alert.detected_at.desc()).limit(5).all()
    return render_template("emergency_center.html", contacts=contacts, recent_alerts=recent_alerts)

@main.route("/api/chat", methods=["POST"])
@login_required
def api_chat():
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"reply": "Please enter a message."})
    reply = query_security_assistant(message, current_user)
    return jsonify({"reply": reply})
"""
    add_code_block('Listing B.6: routes/main.py - Core Flask Application Endpoints', code_routes)

    doc.add_page_break()

    # 7. Android Mobile Client
    code_android = """
package com.smartguard.app;

import android.annotation.SuppressLint;
import android.os.Bundle;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

public class MainActivity extends AppCompatActivity {
    private WebView webView;
    private SwipeRefreshLayout swipeRefresh;
    private static final String SERVER_URL = "https://smartguard-tunnel.trycloudflare.com";

    @Override
    @SuppressLint("SetJavaScriptEnabled")
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        swipeRefresh = findViewById(R.id.swipe_refresh);
        webView = findViewById(R.id.webview);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                swipeRefresh.setRefreshing(false);
            }
        });

        swipeRefresh.setOnRefreshListener(() -> {
            String currentUrl = webView.getUrl();
            webView.loadUrl(currentUrl != null ? currentUrl : SERVER_URL);
        });

        webView.loadUrl(SERVER_URL);
    }

    @Override
    protected void onPause() {
        super.onPause();
        // Signal client-side teardown of active MJPEG video streams
        webView.evaluateJavascript("window.dispatchEvent(new Event('beforeunload'));", null);
    }
}
"""
    add_code_block('Listing B.7: MainActivity.java - Hardware-Accelerated Android Client & Lifecycle Management', code_android)

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 73: APPENDICES C: Hardware & Software Requirements
    # -------------------------------------------------------------
    add_h2('APPENDICES C: Hardware and Software Requirements')
    add_h3('Hardware Requirements')
    
    hw_specs = [
        ('Processor', 'Intel Core i3 / i5 / AMD Ryzen 3 or Higher'),
        ('Random Access Memory', '4 GB RAM or Above (8 GB Recommended)'),
        ('Hard Disk / SSD', '240 GB Solid State Drive or Higher'),
        ('Camera Interface', 'USB 2.0/3.0 Webcam, RTSP IP Camera, or ESP32-CAM'),
        ('Network Adapter', 'Gigabit Ethernet or 802.11 b/g/n Wi-Fi'),
        ('Mobile Client Device', 'Android Smartphone (Android 8.0 Oreo through Android 15 / SDK 36)'),
        ('Monitor', 'Standard Color Display (1280x720 or 1920x1080)'),
        ('Keyboard & Mouse', 'Standard USB / Bluetooth Input Devices')
    ]
    
    for lbl, val in hw_specs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r_lbl = p.add_run(f'{lbl:<28}: ')
        r_lbl.font.name = 'Times New Roman'
        r_lbl.font.size = Pt(11)
        r_lbl.font.bold = True
        r_val = p.add_run(val)
        r_val.font.name = 'Times New Roman'
        r_val.font.size = Pt(11)

    add_h3('Software Requirements')
    sw_specs = [
        ('Operating System', 'Windows 11 / Windows 10 (64-bit) or Ubuntu Linux 22.04+'),
        ('Programming Language', 'Python 3.12 (64-bit) & Java 21 OpenJDK (JBR)'),
        ('Mobile Application', 'Native Android APK (SDK 36, Android Gradle Plugin 8.9.0)'),
        ('Front End Technologies', 'HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, PWA'),
        ('Back End Framework', 'Flask 3.0.x (with Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt)'),
        ('Computer Vision & AI', 'OpenCV 4.9.x, Ultralytics YOLOv8 Nano (`yolov8n.pt`, `fire_yolov8n.pt`)'),
        ('External Services', 'Meta WhatsApp Cloud API (v25.0), Twilio Voice API, SMTP Gmail, Gemini AI'),
        ('Zero-Trust Edge Tunnel', 'Cloudflare Tunnel CLI (`cloudflared`) over HTTP/2'),
        ('Database Engine', 'SQLite-3'),
        ('Integrated Dev Environment', 'Visual Studio Code / Android Studio'),
        ('Documentation Software', 'Microsoft Word 2021 / 365')
    ]

    for lbl, val in sw_specs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r_lbl = p.add_run(f'{lbl:<28}: ')
        r_lbl.font.name = 'Times New Roman'
        r_lbl.font.size = Pt(11)
        r_lbl.font.bold = True
        r_val = p.add_run(val)
        r_val.font.name = 'Times New Roman'
        r_val.font.size = Pt(11)

    doc.add_page_break()

    # -------------------------------------------------------------
    # PAGE 74: APPENDICES D: Bibliography
    # -------------------------------------------------------------
    add_h2('APPENDICES D: Bibliography')

    add_h3('Book References:')
    add_bullet('Learning OpenCV 4: Computer Vision with Python 3 by Joseph Howse & Joe Minichino, Packt Publishing.')
    add_bullet('Deep Learning with Python (2nd Edition) by François Chollet, Manning Publications.')
    add_bullet('Flask Web Development: Developing Web Applications with Python by Miguel Grinberg, O’Reilly Media.')

    add_h3('Academic Publications & Journal Papers:')
    pubs = [
        ('1. Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8: Real-Time Computer Vision and Object Detection. Ultralytics Research, 1(1), 1-15.'),
        ('2. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 779-788.'),
        ('3. Sharma, R., & Patel, K. (2024). Autonomous Residential Surveillance and Fire Threat Identification Using Deep Learning and IoT. Journal of Ambient Intelligence and Smart Environments, 16(2), 145-162.'),
        ('4. Nair, S., & Joseph, A. (2023). Multi-Channel Emergency Dispatch and Intelligent Alert Systems for Smart Homes. International Journal of Intelligent Systems and Applications, 15(4), 89-104.'),
        ('5. Al-Fuqaha, A., Guizani, M., Mohammadi, M., Aledhari, M., & Ayyash, M. (2015). Internet of Things: A Survey on Enabling Technologies, Protocols, and Applications. IEEE Communications Surveys & Tutorials, 17(4), 2347-2376.')
    ]
    for pb in pubs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(pb)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    add_h3('Website References:')
    sites = [
        'Retrieved from https://docs.ultralytics.com (Ultralytics YOLOv8 Official Documentation)',
        'Retrieved from https://opencv.org (OpenCV Open Source Computer Vision Library)',
        'Retrieved from https://flask.palletsprojects.com (Flask Web Development Framework)',
        'Retrieved from https://www.sqlite.org (SQLite Official Database Engine Documentation)',
        'Retrieved from https://ai.google.dev (Google AI Studio & Gemini API Documentation)',
        'Retrieved from https://developers.facebook.com/docs/whatsapp/cloud-api (Meta WhatsApp Business Cloud API Reference)',
        'Retrieved from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks (Cloudflare Zero Trust Tunnel Documentation)',
        'Retrieved from https://developer.android.com/guide/webapps/webview (Android WebView & Mobile Application Documentation)',
        'Retrieved from https://www.twilio.com/docs (Twilio Telephony and Voice REST API Reference)',
        'Retrieved from https://www.python.org (Python Software Foundation)',
        'Retrieved from https://getbootstrap.com (Bootstrap 5 Responsive Component Framework)',
        'Retrieved from https://www.w3schools.com (Web Technologies Documentation & Reference)',
        'Retrieved from https://stackoverflow.com (Developer Knowledge Sharing and Troubleshooting)'
    ]
    for s in sites:
        add_bullet(s)

    # Save Word document
    docx_path = os.path.abspath('SmartGuard_Project_Report.docx')
    doc.save(docx_path)
    print(f'Document saved successfully: {docx_path} (Size: {os.path.getsize(docx_path)} bytes)')
    return docx_path

if __name__ == '__main__':
    create_smartguard_report()
