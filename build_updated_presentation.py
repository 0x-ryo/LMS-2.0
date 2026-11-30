import os
import shutil
import fitz
from PIL import Image, ImageDraw, ImageFont
import pptx
from pptx.util import Inches

BASE_DIR = r'e:\Antigravity Projects\LMS 2.0'
SLIDE_IMG_DIR = os.path.join(BASE_DIR, 'slide_images')
UPDATED_IMG_DIR = os.path.join(BASE_DIR, 'updated_slides')
os.makedirs(UPDATED_IMG_DIR, exist_ok=True)

# Copy all original slide images as baseline
for i in range(1, 16):
    src = os.path.join(SLIDE_IMG_DIR, f'slide_{i}.png')
    dst = os.path.join(UPDATED_IMG_DIR, f'slide_{i}.png')
    shutil.copy(src, dst)

# Fonts
FONT_BOLD = r'C:\Windows\Fonts\segoeuib.ttf'
FONT_REG = r'C:\Windows\Fonts\segoeui.ttf'
FONT_SEMIBOLD = r'C:\Windows\Fonts\seguisb.ttf'

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

# -------------------------------------------------------------
# SLIDE 1: Remove "The Slide That Skips a Step", Make "LMS 2.0" Bigger
# -------------------------------------------------------------
im1 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_1.png'))
draw1 = ImageDraw.Draw(im1)
# Sample background color at (120, 200)
bg_color_1 = im1.getpixel((120, 200))

# Clear the entire left text area
draw1.rectangle([100, 160, 1550, 1350], fill=bg_color_1)

# Draw huge LMS 2.0
font_lms = get_font(FONT_BOLD, 240)
font_sub1 = get_font(FONT_BOLD, 68)
font_sub2 = get_font(FONT_BOLD, 68)
font_badge = get_font(FONT_SEMIBOLD, 46)

draw1.text((120, 220), "LMS 2.0", font=font_lms, fill=(65, 213, 179)) # Teal #41d5b3
draw1.text((125, 520), "In-Context Interactive AI &", font=font_sub1, fill=(255, 255, 255))
draw1.text((125, 610), "Collaborative Social Learning Platform", font=font_sub2, fill=(255, 255, 255))

draw1.text((125, 780), "CSD233 Design Thinking · CA2 Group Project", font=font_badge, fill=(180, 200, 220))

im1.save(os.path.join(UPDATED_IMG_DIR, 'slide_1.png'))
print("Slide 1 updated: LMS 2.0 prominent")

# -------------------------------------------------------------
# SLIDE 2: Replace 1st 2 points with Problem Statement
# -------------------------------------------------------------
im2 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_2.png'))
draw2 = ImageDraw.Draw(im2)
bg_color_2 = im2.getpixel((120, 750))

# Clear first two points area: Y ~ 720 to 1100
draw2.rectangle([170, 720, 1400, 1100], fill=bg_color_2)

font_bullet_bold = get_font(FONT_BOLD, 46)
font_bullet_reg = get_font(FONT_REG, 42)

# Point 1: Problem Statement
draw2.text((180, 730), "• Problem Statement:", font=font_bullet_bold, fill=(65, 213, 179))
draw2.text((215, 790), "Students face severe context fracture when slides skip steps,", font=font_bullet_reg, fill=(240, 245, 250))
draw2.text((215, 845), "switching across 5+ tabs with zero in-context faculty support.", font=font_bullet_reg, fill=(240, 245, 250))

# Point 2: Core Objective
draw2.text((180, 920), "• Core Objective:", font=font_bullet_bold, fill=(65, 213, 179))
draw2.text((215, 980), "Provide real-time AI clarification and coordinate doubt pinning", font=font_bullet_reg, fill=(240, 245, 250))
draw2.text((215, 1035), "directly on lecture slides without tab switching.", font=font_bullet_reg, fill=(240, 245, 250))

im2.save(os.path.join(UPDATED_IMG_DIR, 'slide_2.png'))
print("Slide 2 updated: Problem statement added")

# -------------------------------------------------------------
# SLIDE 4: Keep 32 Participants, Remove 3 Tabs, Add Questions Asked
# -------------------------------------------------------------
im4 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_4.png'))
draw4 = ImageDraw.Draw(im4)
bg_color_4 = im4.getpixel((800, 700))

# Clear cards 2, 3, 4 (X from ~730 to 2850, Y from 480 to 1350)
draw4.rectangle([720, 480, 2850, 1360], fill=bg_color_4)

# Draw a large, modern question container card
card_rect = [740, 500, 2820, 1330]
draw4.rounded_rectangle(card_rect, radius=35, fill=(240, 247, 253), outline=(210, 225, 240), width=4)

font_q_title = get_font(FONT_BOLD, 52)
font_q_num = get_font(FONT_BOLD, 42)
font_q_text = get_font(FONT_REG, 40)
font_q_sub = get_font(FONT_SEMIBOLD, 36)

draw4.text((790, 545), "Core Primary Research Questions Explored:", font=font_q_title, fill=(20, 40, 65))

questions = [
    ("Q1:", "Where does your comprehension usually break down when reading complex slides?"),
    ("Q2:", "How do you currently reach out when stuck on a mathematical derivation during self-study?"),
    ("Q3:", "What stops you from asking questions in large lecture halls or class WhatsApp groups?"),
    ("Q4:", "How would having an in-slide interactive AI copilot impact your learning momentum?")
]

y_pos = 650
for num, q in questions:
    draw4.text((800, y_pos), num, font=font_q_num, fill=(50, 130, 220))
    draw4.text((890, y_pos), q, font=font_q_text, fill=(35, 55, 80))
    y_pos += 150

im4.save(os.path.join(UPDATED_IMG_DIR, 'slide_4.png'))
print("Slide 4 updated: 32 participants kept, questions container added")

# -------------------------------------------------------------
# SLIDE 6: Reorder 3 points, remove 3 & 4
# -------------------------------------------------------------
im6 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_6.png'))
draw6 = ImageDraw.Draw(im6)
bg_color_6 = im6.getpixel((300, 400))

# Clear the numbered list on the left (X from 100 to 1450, Y from 380 to 1600)
draw6.rectangle([100, 380, 1450, 1600], fill=bg_color_6)

font_num_circle = get_font(FONT_BOLD, 46)
font_s6_bold = get_font(FONT_BOLD, 44)
font_s6_reg = get_font(FONT_REG, 42)

points_s6 = [
    ("1", "Students struggle silently because they fear judgment and lack immediate clarification.", 440),
    ("2", "They avoid asking publicly because they fear embarrassment in front of peers.", 750),
    ("3", "Traditional LMS platforms were designed as administrative file cabinets, not interactive learning canvases.", 1060)
]

for num, text, y in points_s6:
    # Circle badge
    draw6.ellipse([140, y, 220, y + 80], fill=(65, 213, 179))
    draw6.text((168, y + 10), num, font=font_num_circle, fill=(15, 30, 50))
    
    # Wrapped text
    if num == "1":
        draw6.text((260, y), "Students struggle silently because they fear judgment", font=font_s6_reg, fill=(255, 255, 255))
        draw6.text((260, y + 55), "and lack immediate in-context clarification.", font=font_s6_reg, fill=(255, 255, 255))
    elif num == "2":
        draw6.text((260, y), "They avoid asking publicly because they fear", font=font_s6_reg, fill=(255, 255, 255))
        draw6.text((260, y + 55), "embarrassment and appearing behind their peers.", font=font_s6_reg, fill=(255, 255, 255))
    else:
        draw6.text((260, y), "Traditional LMS platforms were designed as administrative", font=font_s6_reg, fill=(255, 255, 255))
        draw6.text((260, y + 55), "file cabinets, not interactive learning canvases.", font=font_s6_reg, fill=(255, 255, 255))

im6.save(os.path.join(UPDATED_IMG_DIR, 'slide_6.png'))
print("Slide 6 updated: 3 numbered points cleanly aligned")

# -------------------------------------------------------------
# SLIDE 7: Change 92% to 90–95%
# -------------------------------------------------------------
im7 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_7.png'))
draw7 = ImageDraw.Draw(im7)
# Top left card background inside 92%
bg_card_7 = im7.getpixel((300, 500))

# Clear "92%" area
draw7.rectangle([130, 420, 500, 610], fill=bg_card_7)

font_stat = get_font(FONT_BOLD, 120)
draw7.text((135, 435), "90–95%", font=font_stat, fill=(65, 213, 179))

im7.save(os.path.join(UPDATED_IMG_DIR, 'slide_7.png'))
print("Slide 7 updated: 90-95% stat updated")

# -------------------------------------------------------------
# SLIDE 11: Simplify Prioritization into Plain, Easy Language
# -------------------------------------------------------------
im11 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_11.png'))
draw11 = ImageDraw.Draw(im11)
bg_color_11 = im11.getpixel((1400, 300))

# Clear right half containing matrix and bottom card
draw11.rectangle([1400, 150, 2900, 1600], fill=bg_color_11)

# Card 1: Core Priority (High Impact)
draw11.rounded_rectangle([1420, 170, 2850, 540], radius=28, fill=(235, 245, 253), outline=(190, 215, 240), width=3)
draw11.text((1460, 205), "⭐ Priority 1: Core High-Impact Features", font=get_font(FONT_BOLD, 46), fill=(15, 45, 80))
draw11.text((1460, 275), "• Coordinate Slide Doubt Pins: Pin doubts directly onto equations.", font=get_font(FONT_REG, 38), fill=(40, 60, 85))
draw11.text((1460, 335), "• Pre-Class Confusion Heatmap: Aggregated signals for professors.", font=get_font(FONT_REG, 38), fill=(40, 60, 85))
draw11.text((1460, 395), "• Immediate Impact: Eliminates student isolation and teacher blindness.", font=get_font(FONT_SEMIBOLD, 36), fill=(50, 120, 190))

# Card 2: Quick Wins
draw11.rounded_rectangle([1420, 580, 2850, 950], radius=28, fill=(240, 253, 248), outline=(190, 235, 215), width=3)
draw11.text((1460, 615), "⚡ Priority 2: Quick Wins & Effortless Flow", font=get_font(FONT_BOLD, 46), fill=(10, 65, 45))
draw11.text((1460, 685), "• 4 Inline AI Modes: Explain, ELI5, Real Example, and Practice Quiz.", font=get_font(FONT_REG, 38), fill=(30, 70, 55))
draw11.text((1460, 745), "• Anonymous Doubt Posting: Overcomes the fear of peer judgment.", font=get_font(FONT_REG, 38), fill=(30, 70, 55))
draw11.text((1460, 805), "• 1-Click Resolution: 'I Understand Now!' clears resolved doubts.", font=get_font(FONT_SEMIBOLD, 36), fill=(20, 120, 80))

# Card 3: Deferred to v2.0
draw11.rounded_rectangle([1420, 990, 2850, 1260], radius=28, fill=(248, 245, 255), outline=(220, 210, 245), width=3)
draw11.text((1460, 1025), "⏳ Deferred to Version 2.0 (To Avoid Scope Creep)", font=get_font(FONT_BOLD, 44), fill=(70, 30, 110))
draw11.text((1460, 1095), "• 3D Virtual Reality Avatars and Automated Voice Dubbing.", font=get_font(FONT_REG, 38), fill=(60, 45, 90))
draw11.text((1460, 1155), "• Deferred because they add complexity without solving core friction.", font=get_font(FONT_SEMIBOLD, 36), fill=(100, 70, 150))

# Bottom Banner
draw11.rounded_rectangle([1420, 1310, 2850, 1530], radius=28, fill=(65, 213, 179))
draw11.text((1460, 1350), "Implementation Strategy:", font=get_font(FONT_BOLD, 44), fill=(15, 35, 55))
draw11.text((1460, 1420), "Focus first on high-impact features that eliminate student friction immediately.", font=get_font(FONT_SEMIBOLD, 38), fill=(15, 35, 55))

im11.save(os.path.join(UPDATED_IMG_DIR, 'slide_11.png'))
print("Slide 11 updated: Plain language implementation strategy")

# -------------------------------------------------------------
# SLIDE 14: Future Tense Objectives, Remove SUS Benchmark
# -------------------------------------------------------------
im14 = Image.open(os.path.join(UPDATED_IMG_DIR, 'slide_14.png'))
draw14 = ImageDraw.Draw(im14)
bg_color_14 = im14.getpixel((200, 200))

# Clear header title
draw14.rectangle([100, 80, 1800, 480], fill=bg_color_14)
font_s14_title = get_font(FONT_BOLD, 95)
draw14.text((105, 100), "Testing: target usability benchmarks", font=font_s14_title, fill=(255, 255, 255))
draw14.text((105, 220), "and evaluation goals across five users", font=font_s14_title, fill=(65, 213, 179))

# Update Task A card (Y 620 to 1050)
draw14.rectangle([150, 630, 650, 1040], fill=(238, 245, 252))
draw14.text((170, 650), "Task A · AI Explanation", font=get_font(FONT_BOLD, 36), fill=(20, 40, 65))
draw14.text((170, 740), "Target: ~30s", font=get_font(FONT_BOLD, 68), fill=(40, 140, 200))
draw14.text((170, 860), "Expected: 30–35 seconds", font=get_font(FONT_REG, 34), fill=(70, 90, 115))
draw14.text((170, 915), "Locate formula & read AI help", font=get_font(FONT_REG, 30), fill=(100, 120, 140))

# Update Task B card
draw14.rectangle([780, 630, 1280, 1040], fill=(238, 245, 252))
draw14.text((800, 650), "Task B · Pin & Resolve", font=get_font(FONT_BOLD, 36), fill=(20, 40, 65))
draw14.text((800, 740), "Target: ~35s", font=get_font(FONT_BOLD, 68), fill=(40, 140, 200))
draw14.text((800, 860), "Expected: 35–40 seconds", font=get_font(FONT_REG, 34), fill=(70, 90, 115))
draw14.text((800, 915), "Drop pin, post & self-resolve", font=get_font(FONT_REG, 30), fill=(100, 120, 140))

# Update Task Errors card
draw14.rectangle([1400, 630, 1850, 1040], fill=(238, 245, 252))
draw14.text((1420, 650), "Target Errors", font=get_font(FONT_BOLD, 36), fill=(20, 40, 65))
draw14.text((1420, 740), "< 1.0", font=get_font(FONT_BOLD, 85), fill=(40, 140, 200))
draw14.text((1420, 860), "Target: Under 1 error", font=get_font(FONT_REG, 34), fill=(70, 90, 115))
draw14.text((1420, 915), "per user workflow session", font=get_font(FONT_REG, 30), fill=(100, 120, 140))

# Bottom SUS Banner: Remove the right benchmark box (X 1950 to 2850)
draw14.rectangle([1900, 1150, 2880, 1580], fill=bg_color_14)
# Expand the left SUS banner cleanly across
draw14.rounded_rectangle([150, 1160, 2800, 1560], radius=30, fill=(238, 245, 252))
draw14.text((200, 1200), "Target System Usability Scale (SUS) Benchmark:", font=get_font(FONT_BOLD, 46), fill=(20, 40, 65))
draw14.text((200, 1290), "Expected 80–84 / 100", font=get_font(FONT_BOLD, 100), fill=(40, 160, 180))
draw14.text((1400, 1315), "Grade A · High Usability Tier", font=get_font(FONT_BOLD, 60), fill=(65, 200, 170))
draw14.text((200, 1450), "Evaluation criteria focuses on immediate student comprehension and zero tab-switching fatigue.", font=get_font(FONT_SEMIBOLD, 38), fill=(70, 90, 115))

im14.save(os.path.join(UPDATED_IMG_DIR, 'slide_14.png'))
print("Slide 14 updated: Future tense objectives, SUS benchmark removed")

# -------------------------------------------------------------
# COMPILE INTO PPTX (16:9 Widescreen)
# -------------------------------------------------------------
prs = pptx.Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

for i in range(1, 16):
    slide_img_path = os.path.join(UPDATED_IMG_DIR, f'slide_{i}.png')
    slide = prs.slides.add_slide(blank_layout)
    slide.shapes.add_picture(slide_img_path, 0, 0, width=Inches(13.333), height=Inches(7.5))

pptx_out_path = os.path.join(BASE_DIR, 'LMS_2.0_Updated_Presentation.pptx')
prs.save(pptx_out_path)
print(f"SUCCESS: Generated {pptx_out_path}")

# -------------------------------------------------------------
# COMPILE INTO PDF (1440 x 810)
# -------------------------------------------------------------
pdf_doc = fitz.open()
for i in range(1, 16):
    slide_img_path = os.path.join(UPDATED_IMG_DIR, f'slide_{i}.png')
    img_doc = fitz.open(slide_img_path)
    rect = fitz.Rect(0, 0, 1440, 810)
    pdf_bytes = img_doc.convert_to_pdf()
    img_pdf = fitz.open("pdf", pdf_bytes)
    page = pdf_doc.new_page(width=1440, height=810)
    page.show_pdf_page(rect, img_pdf, 0)

pdf_out_path = os.path.join(BASE_DIR, 'LMS_2.0_Updated_Presentation.pdf')
pdf_doc.save(pdf_out_path)
print(f"SUCCESS: Generated {pdf_out_path}")
