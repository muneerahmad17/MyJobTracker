"""
Job Hunter — Muneer Ahmad
Local Flask app: live job monitor + email alerts
"""
import json, os, time, threading, smtplib, hashlib, re
from collections import Counter
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, render_template, jsonify, request, send_file
import requests
from bs4 import BeautifulSoup
from apscheduler.schedulers.background import BackgroundScheduler
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT

app = Flask(__name__)

# ── paths ────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(__file__)
DATA_FILE  = os.path.join(BASE, "data", "jobs.json")
SEEN_FILE  = os.path.join(BASE, "data", "seen.json")
CFG_FILE   = os.path.join(BASE, "data", "config.json")
RESUMES_FILE = os.path.join(BASE, "data", "resumes.json")
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
os.makedirs(os.path.join(BASE, "resumes"), exist_ok=True)

# ── Muneer's base resume ──────────────────────────────────────────────────────
BASE_RESUME = """
MUNEER AHMAD
+91 7230007069 | muneerahmadat@gmail.com | LinkedIn

EDUCATION
Jamia Millia Islamia — B.Tech, Electronics & Communication Engineering (Aug 2018 – 2022) | SPI: 9.04/10
St. Aloysius College — Higher Secondary Education (2014–2016) | 82.4%

EXPERIENCE

MIKO, Mumbai — Associate Product Manager | May 2025 – Present
• Owned end-to-end delivery of a multi-language Bot Simulator, significantly speeding up experimentation, QA & testing
• Successfully launched 5 languages on 2 different bots, owning the complete product lifecycle from concept to release
• Defined a standardized localization framework & dashboard; 50% reduction in time-to-market & improved stakeholder alignment
• Managed & mentored 2 Junior PMs and 6 language experts, ensuring high execution quality and predictable delivery
• Drove 3,500+ activations across newly launched languages, contributing Rs. 3+ crore revenue through global expansion
• Led Rs. 2 crore distributor partnerships, collaborating with sales and business teams to enable go-to-market readiness
• Boosted user ratings by 12% and reduced feature usage gap by 20% through behavior-driven analysis via Mixpanel
• Analysed 7+ user interviews with post-launch data to identify localization gaps, improving issue rates by 20% vs English
• Designed GPT prompt for 8 AI features across 5 locales, optimizing conversational safety, localization, and inclusive UX

Samsung Research Institute, Noida — Product Engineer | Jun 2022 – Oct 2024
• Transformed onboarding & user flow, leading to 16.9% rise in sign-ups & increased retention by 21% QoQ through personalized engagement via notifications and emails
• Led end-to-end launch of "Send SOS to Emergency Contacts" feature in Emergency SOS app, driving ideation, planning, design, customer validation, testing & iterative improvements
• Orchestrated winning B2B and B2C bids worth Rs. 18+ crore, creating 300+ compliance sheets for 2+ devices
• Led 70+ customer interactions in Business Innovation Team, delivered 50+ demos and converted 35+ clients
• Resolved 800+ customer issues via collaborating with 2 support teams & achieved issue rejection rate less than 2/month
• Devised growth strategies and performed market research and in-depth analysis, achieved 200% revenue target
• Conducted comparative analysis of Samsung cloud MDM solutions & 3+ industry leaders, identified key enhancements
• Developed customer-centric 12-month roadmap by identifying pain points for Cloud Based Solutions via customer interviews, post-sales support insights, and competitive research

PROJECTS
PLM Reassignment & Dumpstate Dashboard — Samsung (2023)
• Led a team of three automating the typical issue assignment process via 2 dashboards; saved manhours by 80%
• Oversaw development, testing, and design phases, creating initial Figma designs and finalizing the UI
• Integrated company portal features into 2 dashboards via HTML, CSS, JS, and React.js through Agile methodology

POSITIONS OF RESPONSIBILITY
Operations Head — TEDx'22, JMI (2022): Led 30+ member team, managed hospitality for 10+ speakers, ensured smooth logistics for 500+ attendees
Co-Founder, Consulting Club JMI (2021–22): Pioneered 3-tier, 6-vertical, 70+ member team; secured 70k+ sponsorships & negotiated 2 industry partnerships

CERTIFICATIONS
• Google Agile Project Management Certificate — Agile, Scrum, Project Management (2025)
• Udemy Risk Management Certificate — Complete Risk Management process and principles (2018–19)

SKILLS
Technical: Microsoft Suite, Jira, Figma, CRM, Java, HTML, CSS, Notion, Mixpanel
Management: Agile Framework, Stakeholder Management, Project Management, Community Development, Interpersonal Communication, Business Strategy, Market Research
"""

DEFAULT_AI_MATCH_PROMPT = """You are an expert resume match scorer.
Given the job description and the user's resume below, return only valid JSON with two integer fields from 0 to 100:
{{
  "keyword_score": 0,
  "meaning_score": 0
}}
Use "keyword_score" to reflect how well the resume contains the job's key skills and terms.
Use "meaning_score" to reflect how well the resume demonstrates the core responsibilities and required experience.
Job description:
{job_description}

Resume:
{resume_text}
"""

DEFAULT_AI_TAILOR_PROMPT = """You are a resume optimization assistant.
Rewrite the resume bullet to make it more relevant to the job description while preserving the same accomplishment.
Return only the revised bullet text, no extra commentary. Also, I can provide multiple bullet points separated by a line; in that case, you need to tailor and provide the updated bullet points. Try to keep the word count as similar as possible to the original bullet.
Job description:
{job_description}

Resume bullet:
{bullet_text}
"""

# ── config helpers ────────────────────────────────────────────────────────────
def load_config():
    default = {
        "email_sender": "",
        "email_password": "",
        "email_recipient": "",
        "smtp_host": "smtp.gmail.com",
        "smtp_port": 587,
        "check_interval_minutes": 30,
        "search_keywords": ["Associate Product Manager", "APM", "Product Manager"],
        "search_location": "India",
        "alerts_enabled": False,
        "groq_api_key": "",
        "ai_match_prompt": DEFAULT_AI_MATCH_PROMPT,
        "ai_tailor_prompt": DEFAULT_AI_TAILOR_PROMPT,
        "selected_resume": "Primary",
        "ai_match_prompt_version": 1,
        "ai_tailor_prompt_version": 1
    }
    if os.path.exists(CFG_FILE):
        with open(CFG_FILE) as f:
            saved = json.load(f)
            default.update(saved)
    return default

def save_config(cfg):
    with open(CFG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

def load_jobs():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_jobs(jobs):
    with open(DATA_FILE, "w") as f:
        json.dump(jobs, f, indent=2)

def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    return set()

def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

def load_resumes():
    """Load all named resumes from JSON file"""
    if os.path.exists(RESUMES_FILE):
        with open(RESUMES_FILE, "r") as f:
            return json.load(f)
    return {"Primary": BASE_RESUME}

def save_resumes(resumes):
    """Save all named resumes to JSON file"""
    with open(RESUMES_FILE, "w") as f:
        json.dump(resumes, f, indent=2)

def get_selected_resume():
    """Get the currently selected resume text"""
    cfg = load_config()
    selected = cfg.get("selected_resume", "Primary")
    resumes = load_resumes()
    return resumes.get(selected, BASE_RESUME)

# ── LinkedIn scraper ──────────────────────────────────────────────────────────
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

def fetch_job_description(job_url):
    """Attempt to fetch job description from LinkedIn job URL"""
    try:
        resp = requests.get(job_url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return ""
        soup = BeautifulSoup(resp.text, "html.parser")
        
        # Try to find job description in various possible containers
        description_selectors = [
            "div.show-more-less-html__markup",
            "div.description__text",
            "div[id*='description']",
            "article",
        ]
        
        description = ""
        for selector in description_selectors:
            elem = soup.select_one(selector)
            if elem:
                description = elem.get_text(separator=" ", strip=True)
                if len(description) > 100:  # Only use if substantial
                    break
        
        return description
    except Exception as e:
        print(f"[fetch_description] Error: {e}")
        return ""

def scrape_linkedin(keyword, location="India", limit=20):
    """Scrape LinkedIn public job listings"""
    jobs = []
    try:
        keyword_enc = requests.utils.quote(keyword)
        loc_enc = requests.utils.quote(location)
        url = f"https://www.linkedin.com/jobs/search/?keywords={keyword_enc}&location={loc_enc}&f_TPR=r86400&sortBy=DD"
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return jobs
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("div.base-card")[:limit]
        for card in cards:
            try:
                title_el = card.select_one("h3.base-search-card__title")
                company_el = card.select_one("h4.base-search-card__subtitle")
                location_el = card.select_one("span.job-search-card__location")
                link_el = card.select_one("a.base-card__full-link")
                time_el = card.select_one("time")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                company = company_el.get_text(strip=True) if company_el else "Unknown"
                loc = location_el.get_text(strip=True) if location_el else location
                link = link_el["href"].split("?")[0] if link_el else ""
                posted = time_el.get("datetime", "") if time_el else ""
                job_id = hashlib.md5(f"{title}{company}{link}".encode()).hexdigest()[:12]
                jobs.append({
                    "id": job_id,
                    "title": title,
                    "company": company,
                    "location": loc,
                    "url": link,
                    "posted": posted,
                    "keyword": keyword,
                    "scraped_at": datetime.now().isoformat(),
                    "is_new": False
                })
            except Exception:
                continue
    except Exception as e:
        print(f"[scraper] Error: {e}")
    return jobs

def fetch_all_jobs():
    """Fetch jobs for all configured keywords"""
    cfg = load_config()
    seen = load_seen()
    existing = load_jobs()
    existing_ids = {j["id"] for j in existing}

    all_new = []
    for keyword in cfg.get("search_keywords", ["Associate Product Manager"]):
        scraped = scrape_linkedin(keyword, cfg.get("search_location", "India"))
        for job in scraped:
            if job["id"] not in existing_ids and job["id"] not in seen:
                job["is_new"] = True
                all_new.append(job)
                existing_ids.add(job["id"])

    if all_new:
        combined = all_new + existing
        combined = combined[:200]  # keep latest 200
        save_jobs(combined)
        new_ids = seen | {j["id"] for j in all_new}
        save_seen(new_ids)
        if cfg.get("alerts_enabled") and all_new:
            send_email_alert(all_new, cfg)
        print(f"[fetch] Found {len(all_new)} new jobs")
    else:
        print("[fetch] No new jobs found")
    return all_new

# ── email alert ───────────────────────────────────────────────────────────────
def send_email_alert(new_jobs, cfg):
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🔔 {len(new_jobs)} New PM Job(s) Found — Job Hunter Alert"
        msg["From"] = cfg["email_sender"]
        msg["To"] = cfg["email_recipient"]

        rows = "".join([
            f"""<tr>
              <td style="padding:10px;border-bottom:1px solid #eee">
                <a href="{j['url']}" style="font-weight:600;color:#1a0dab;text-decoration:none">{j['title']}</a><br>
                <span style="color:#666;font-size:13px">{j['company']} · {j['location']}</span><br>
                <span style="color:#888;font-size:12px">Posted: {j.get('posted','–')}</span>
              </td>
            </tr>""" for j in new_jobs[:15]
        ])

        html = f"""
        <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:20px">
        <div style="background:#1D9E75;color:white;padding:16px 20px;border-radius:8px 8px 0 0">
          <h2 style="margin:0">🎯 New PM Jobs Found</h2>
          <p style="margin:4px 0 0;opacity:0.85">{len(new_jobs)} new role(s) matching your profile</p>
        </div>
        <div style="border:1px solid #eee;border-top:none;border-radius:0 0 8px 8px;overflow:hidden">
          <table style="width:100%;border-collapse:collapse">{rows}</table>
        </div>
        <p style="color:#888;font-size:12px;margin-top:16px">
          Open your <a href="http://localhost:3000">Job Hunter dashboard</a> to view new jobs and apply.
        </p>
        </body></html>
        """
        msg.attach(MIMEText(html, "html"))
        with smtplib.SMTP(cfg["smtp_host"], cfg["smtp_port"]) as server:
            server.starttls()
            server.login(cfg["email_sender"], cfg["email_password"])
            server.sendmail(cfg["email_sender"], cfg["email_recipient"], msg.as_string())
        print(f"[email] Alert sent for {len(new_jobs)} jobs")
    except Exception as e:
        print(f"[email] Failed: {e}")

def create_docx_resume(resume_text, job_title, company):
    """Convert resume text to formatted DOCX"""
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    lines = resume_text.strip().split("\n")
    i = 0
    name_done = False
    contact_done = False

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Name (first line)
        if not name_done and re.match(r'^[A-Z][A-Z ]+$', line):
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.bold = True
            run.font.size = Pt(14)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            name_done = True
            continue

        # Contact line
        if name_done and not contact_done and ("@" in line or "linkedin" in line.lower() or "+91" in line):
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.font.size = Pt(9)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            contact_done = True
            continue

        # Section headers (ALL CAPS words like EDUCATION, EXPERIENCE)
        if re.match(r'^[A-Z][A-Z &]+$', line) and len(line) < 40:
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.bold = True
            run.font.size = Pt(10)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            continue

        # Company/role header lines (contains — or |)
        if "—" in line or ("|" in line and not line.startswith("•")):
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.bold = True
            run.font.size = Pt(9.5)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(1)
            continue

        # Bullet points
        if line.startswith("•"):
            p = doc.add_paragraph(style="List Bullet")
            run = p.add_run(line[1:].strip())
            run.font.size = Pt(9)
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.space_after = Pt(1)
            continue

        # Regular text
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.size = Pt(9)
        p.paragraph_format.space_after = Pt(2)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf

def create_pdf_resume(resume_text, job_title, company):
    """Convert resume text to formatted PDF with preserved formatting"""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch,
        leftMargin=0.75*inch,
        rightMargin=0.75*inch,
    )
    
    styles = getSampleStyleSheet()
    story = []
    
    # Define custom styles (NO COLORS)
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Normal'],
        fontSize=14,
        spaceAfter=0,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    contact_style = ParagraphStyle(
        'Contact',
        parent=styles['Normal'],
        fontSize=9,
        spaceAfter=6,
        spaceBefore=0,
        alignment=TA_CENTER,
    )
    
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=2,
        spaceBefore=6,
        fontName='Helvetica-Bold',
    )
    
    role_style = ParagraphStyle(
        'Role',
        parent=styles['Normal'],
        fontSize=9.5,
        spaceAfter=1,
        spaceBefore=2,
        fontName='Helvetica-Bold',
    )
    
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontSize=9,
        leftIndent=0.2*inch,
        spaceAfter=1,
        bulletIndent=0,
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=9,
        spaceAfter=2,
    )
    
    lines = resume_text.strip().split("\n")
    name_done = False
    contact_done = False
    
    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 2))
            continue
        
        # Name
        if not name_done and re.match(r'^[A-Z][A-Z ]+$', line):
            story.append(Paragraph(line, title_style))
            name_done = True
            continue
        
        # Contact line
        if name_done and not contact_done and ("@" in line or "linkedin" in line.lower() or "+91" in line):
            story.append(Paragraph(line, contact_style))
            contact_done = True
            continue
        
        # Section headers
        if re.match(r'^[A-Z][A-Z &]+$', line) and len(line) < 40:
            story.append(Paragraph(line, section_style))
            continue
        
        # Company/role headers
        if "—" in line or ("|" in line and not line.startswith("•")):
            story.append(Paragraph(line, role_style))
            continue
        
        # Bullet points
        if line.startswith("•"):
            bullet_text = line[1:].strip()
            story.append(Paragraph(f"• {bullet_text}", bullet_style))
            continue
        
        # Regular text
        story.append(Paragraph(line, body_style))
    
    doc.build(story)
    buf.seek(0)
    return buf

# ── resume matching / bullet tailoring helpers ─────────────────────────────────
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "are", "you", "youre", "have",
    "has", "had", "will", "would", "should", "can", "could", "also", "more", "job", "roles",
    "role", "experience", "work", "skills", "skill", "team", "business", "requirements", "required",
    "responsibilities", "responsibility", "including", "using", "use", "used", "based", "industry",
    "project", "projects", "pm", "product", "manager", "managing", "managed", "productmanager",
}


def normalize_text(text):
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())


def extract_keywords(text):
    words = [w for w in normalize_text(text).split() if len(w) > 1 and w not in STOPWORDS]
    return Counter(words)


def compute_resume_match_score(job_description, resume_text):
    job_counts = extract_keywords(job_description)
    resume_counts = extract_keywords(resume_text)
    if not job_counts:
        return 0

    job_keywords = [word for word, _ in job_counts.most_common(40)]
    job_tokens = set(job_keywords)
    resume_tokens = set(resume_counts)
    if not job_tokens:
        return 0

    matched = len(job_tokens & resume_tokens)
    score = int(100 * matched / len(job_tokens))
    return min(max(score, 0), 100)


def split_into_sentences(text):
    pieces = re.split(r'[\n\r]+|(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in pieces if p.strip()]


def extract_significant_terms(text):
    words = [w for w in normalize_text(text).split() if len(w) > 1 and w not in STOPWORDS]
    return set(words)


def extract_responsibility_phrases(text):
    phrases = []
    for line in text.splitlines():
        token = line.strip()
        if not token:
            continue
        token = re.sub(r'^[\-\*\u2022\s]+', '', token)
        if not token:
            continue
        lower = token.lower()
        if any(word in lower for word in [
            'responsibil', 'responsibility', 'requirement', 'experience', 'deliver', 'lead', 'drive',
            'manage', 'develop', 'design', 'build', 'support', 'coordinate', 'implement', 'research',
            'analy', 'own', 'collaborat', 'partner', 'communicat', 'define', 'create', 'launch', 'optimi',
            'improv', 'present', 'mentor', 'train', 'scale', 'recommend', 'orchestrate', 'execute'
        ]) or token.startswith('-') or token.startswith('*') or token.startswith('•'):
            phrases.append(token)
    if not phrases:
        phrases = split_into_sentences(text)[:5]
    return phrases


def sentence_similarity(a, b):
    a_terms = extract_significant_terms(a)
    b_terms = extract_significant_terms(b)
    if not a_terms or not b_terms:
        return 0.0
    common = a_terms & b_terms
    union = a_terms | b_terms
    return len(common) / len(union)


def compute_meaning_match_score(job_description, resume_text):
    job_phrases = extract_responsibility_phrases(job_description)
    resume_sentences = split_into_sentences(resume_text)
    if not job_phrases or not resume_sentences:
        return 0

    total = 0.0
    for job_phrase in job_phrases:
        best = 0.0
        for resume_sentence in resume_sentences:
            best = max(best, sentence_similarity(job_phrase, resume_sentence))
            if best >= 0.9:
                break
        total += best

    score = int(round(100 * total / len(job_phrases)))
    return min(max(score, 0), 100)


def tailor_resume_bullet(job_description, bullet_text):
    bullet_text = bullet_text.strip()
    if not bullet_text:
        return ""

    job_counts = extract_keywords(job_description)
    if not job_counts:
        return bullet_text

    bullet_tokens = set(extract_keywords(bullet_text))
    keyword_candidates = [word for word, _ in job_counts.most_common(20) if word not in bullet_tokens]
    if not keyword_candidates:
        return bullet_text

    insert_count = 2 if len(bullet_text) < 120 else 1
    insert_words = keyword_candidates[:insert_count]
    if not insert_words:
        return bullet_text

    base = bullet_text.rstrip().rstrip('.')
    connector = " leveraging " if "leverag" in bullet_text.lower() or "using" in bullet_text.lower() else " with "
    tailored = f"{base}{connector}{', '.join(insert_words)}"
    return tailored


def is_ai_configured(cfg):
    return bool(cfg.get("groq_api_key"))


def call_ai_completion(cfg, messages):
    api_key = cfg.get("groq_api_key", "").strip()
    if not api_key:
        raise ValueError("Groq API key is not configured")

    # Try both endpoint formats - Groq may use /openai/ path
    endpoint = "https://api.groq.com/openai/v1/chat/completions"
    model = "llama-3.1-8b-instant"

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.0,
        "max_tokens": 400,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    try:
        resp = requests.post(endpoint, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
    except requests.exceptions.HTTPError as e:
        error_detail = f"HTTP {resp.status_code}: {resp.text}"
        print(f"Groq API error: {error_detail}")
        raise ValueError(f"Groq API error: {error_detail}")
    
    data = resp.json()
    if isinstance(data, dict) and data.get("choices"):
        choice = data["choices"][0]
        if "message" in choice and isinstance(choice["message"], dict):
            return choice["message"].get("content", "").strip()
        if "text" in choice:
            return choice.get("text", "").strip()
    return resp.text.strip()


def normalize_ai_score(value):
    try:
        score = int(float(value))
        return min(max(score, 0), 100)
    except Exception:
        return None


def parse_scores_from_text(text):
    if not text:
        return None, None

    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return normalize_ai_score(data.get("keyword_score")), normalize_ai_score(data.get("meaning_score"))
    except Exception:
        pass

    keyword_match = None
    meaning_match = None
    keyword_patterns = [r"keyword[_ ]?score\s*[:=]\s*(\d{1,3})", r"keyword match\s*[:=]\s*(\d{1,3})", r"keyword.*?(\d{1,3})%"]
    meaning_patterns = [r"meaning[_ ]?score\s*[:=]\s*(\d{1,3})", r"meaning match\s*[:=]\s*(\d{1,3})", r"meaning.*?(\d{1,3})%"]

    for pattern in keyword_patterns:
        m = re.search(pattern, text, re.I)
        if m:
            keyword_match = normalize_ai_score(m.group(1))
            break

    for pattern in meaning_patterns:
        m = re.search(pattern, text, re.I)
        if m:
            meaning_match = normalize_ai_score(m.group(1))
            break

    if keyword_match is None or meaning_match is None:
        digits = re.findall(r"(\d{1,3})", text)
        if len(digits) >= 2:
            if keyword_match is None:
                keyword_match = normalize_ai_score(digits[0])
            if meaning_match is None:
                meaning_match = normalize_ai_score(digits[1])

    return keyword_match, meaning_match


def ai_score_match(job_description, resume_text, cfg):
    prompt = cfg.get("ai_match_prompt", DEFAULT_AI_MATCH_PROMPT)
    message = prompt.format(job_description=job_description, resume_text=resume_text)
    messages = [
        {"role": "system", "content": "You are an expert resume match scoring assistant."},
        {"role": "user", "content": message}
    ]
    content = call_ai_completion(cfg, messages)
    keyword_score, meaning_score = parse_scores_from_text(content)
    if keyword_score is None or meaning_score is None:
        raise ValueError(f"Unable to parse AI score response: {content}")
    return keyword_score, meaning_score, cfg.get("ai_match_prompt_version", 1)


def ai_tailor_bullet(job_description, bullet_text, cfg):
    prompt = cfg.get("ai_tailor_prompt", DEFAULT_AI_TAILOR_PROMPT)
    message = prompt.format(job_description=job_description, bullet_text=bullet_text)
    messages = [
        {"role": "system", "content": "You are an expert resume writing assistant."},
        {"role": "user", "content": message}
    ]
    content = call_ai_completion(cfg, messages)
    if not content:
        return bullet_text, cfg.get("ai_tailor_prompt_version", 1)
    
    # Process all lines to support multiple bullet points
    lines = content.strip().splitlines()
    processed_lines = []
    for line in lines:
        # Clean up each line: remove leading quotes, dashes, bullet points, and whitespace
        cleaned = re.sub(r'^["\-\u2022\s]+', '', line.strip())
        if cleaned:  # Only add non-empty lines
            processed_lines.append(cleaned)
    
    # Join all processed lines with newline to support multiple bullets
    result = '\n'.join(processed_lines)
    return result, cfg.get("ai_tailor_prompt_version", 1)


# ── Flask routes ──────────────────────────────────────────────────────────────
@app.route("/")

def index():
    return render_template("index.html")

@app.route("/api/jobs")
def api_jobs():
    jobs = load_jobs()
    cfg = load_config()
    valid_keywords = set(cfg.get("search_keywords", []))
    # Only show jobs for keywords that are currently active in settings.
    jobs = [j for j in jobs if not j.get("keyword") or j.get("keyword") in valid_keywords]
    filter_new = request.args.get("new") == "1"
    if filter_new:
        jobs = [j for j in jobs if j.get("is_new")]
    return jsonify(jobs)

@app.route("/api/fetch", methods=["POST"])
def api_fetch():
    def run():
        fetch_all_jobs()
    t = threading.Thread(target=run)
    t.start()
    return jsonify({"status": "started"})

@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    if request.method == "POST":
        import time
        cfg = load_config()
        data = request.json
        
        # Track prompt updates with version numbers and timestamps
        if "ai_match_prompt" in data and data["ai_match_prompt"] != cfg.get("ai_match_prompt"):
            cfg["ai_match_prompt_version"] = cfg.get("ai_match_prompt_version", 1) + 1
            cfg["ai_match_prompt_updated_at"] = time.time()
        
        if "ai_tailor_prompt" in data and data["ai_tailor_prompt"] != cfg.get("ai_tailor_prompt"):
            cfg["ai_tailor_prompt_version"] = cfg.get("ai_tailor_prompt_version", 1) + 1
            cfg["ai_tailor_prompt_updated_at"] = time.time()
        
        cfg.update(data)
        save_config(cfg)
        if "search_keywords" in data:
            current_keywords = set(data.get("search_keywords", []))
            jobs = load_jobs()
            filtered_jobs = [j for j in jobs if not j.get("keyword") or j.get("keyword") in current_keywords]
            if len(filtered_jobs) != len(jobs):
                save_jobs(filtered_jobs)
        restart_scheduler()
        
        # Return version info so frontend knows prompts were updated
        return jsonify({
            "status": "saved",
            "ai_match_prompt_version": cfg.get("ai_match_prompt_version"),
            "ai_tailor_prompt_version": cfg.get("ai_tailor_prompt_version"),
            "ai_match_prompt_updated_at": cfg.get("ai_match_prompt_updated_at"),
            "ai_tailor_prompt_updated_at": cfg.get("ai_tailor_prompt_updated_at")
        })
    cfg = load_config()
    # mask password and Groq key
    safe = cfg.copy()
    if safe.get("email_password"):
        safe["email_password"] = "••••••••"
    if safe.get("groq_api_key"):
        safe["groq_api_key"] = "••••••••"
    return jsonify(safe)


@app.route("/api/download-resume", methods=["POST"])
def api_download_resume():
    data = request.json
    user_resume = get_selected_resume()
    resume_text = data.get("resume", user_resume)
    job_title = data.get("job_title", "role")
    company = data.get("company", "company")
    format_type = data.get("format", "docx")  # default to docx for backward compatibility
    
    filename = f"Muneer_Ahmad_{company.replace(' ','_')}_{job_title.replace(' ','_')}"
    
    if format_type == "pdf":
        buf = create_pdf_resume(resume_text, job_title, company)
        return send_file(
            buf,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"{filename}.pdf"
        )
    else:  # default to docx
        buf = create_docx_resume(resume_text, job_title, company)
        return send_file(
            buf,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            as_attachment=True,
            download_name=f"{filename}.docx"
        )

@app.route("/api/score-match", methods=["POST"])
def api_score_match():
    data = request.json or {}
    job_description = data.get("job_description", "")
    if not job_description:
        return jsonify({"error": "Job description is required"}), 400
    cfg = load_config()
    if not is_ai_configured(cfg):
        return jsonify({"error": "AI agent is not configured. Please add your AI API key in Settings."}), 400

    resume_text = get_selected_resume()
    try:
        keyword_score, meaning_score, prompt_version = ai_score_match(job_description, resume_text, cfg)
    except Exception as e:
        print(f"[AI score] Error: {e}")
        return jsonify({"error": f"AI scoring failed: {e}"}), 500
    return jsonify({
        "keyword_score": keyword_score,
        "meaning_score": meaning_score,
        "prompt_version": prompt_version
    })

@app.route("/api/tailor-bullet", methods=["POST"])
def api_tailor_bullet():
    data = request.json or {}
    job_description = data.get("job_description", "")
    bullet_text = data.get("bullet", "")
    if not job_description or not bullet_text:
        return jsonify({"error": "Both job description and bullet text are required"}), 400
    cfg = load_config()
    if not is_ai_configured(cfg):
        return jsonify({"error": "AI agent is not configured. Please add your AI API key in Settings."}), 400

    try:
        tailored_bullet, prompt_version = ai_tailor_bullet(job_description, bullet_text, cfg)
    except Exception as e:
        print(f"[AI tailor] Error: {e}")
        return jsonify({"error": f"AI bullet tailoring failed: {e}"}), 500
    return jsonify({
        "tailored_bullet": tailored_bullet,
        "prompt_version": prompt_version
    })

@app.route("/api/resume", methods=["GET", "POST", "DELETE"])
def api_resume():
    if request.method == "GET":
        resumes = load_resumes()
        cfg = load_config()
        selected = cfg.get("selected_resume", "Primary")
        return jsonify({"resumes": resumes, "selected": selected})
    elif request.method == "POST":
        data = request.json
        resume_name = data.get("name", "Primary")
        resume_text = data.get("resume", "")
        if not resume_text:
            return jsonify({"error": "Resume text is required"}), 400
        if not resume_name:
            return jsonify({"error": "Resume name is required"}), 400
        try:
            resumes = load_resumes()
            resumes[resume_name] = resume_text
            save_resumes(resumes)
            cfg = load_config()
            cfg["selected_resume"] = resume_name
            save_config(cfg)
            return jsonify({"status": "saved", "name": resume_name})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    elif request.method == "DELETE":
        data = request.json
        resume_name = data.get("name")
        if not resume_name or resume_name == "Primary":
            return jsonify({"error": "Cannot delete Primary resume"}), 400
        try:
            resumes = load_resumes()
            if resume_name in resumes:
                del resumes[resume_name]
                save_resumes(resumes)
                return jsonify({"status": "deleted"})
            return jsonify({"error": "Resume not found"}), 404
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route("/api/resume/select", methods=["POST"])
def api_select_resume():
    data = request.json
    resume_name = data.get("name")
    if not resume_name:
        return jsonify({"error": "Resume name is required"}), 400
    resumes = load_resumes()
    if resume_name not in resumes:
        return jsonify({"error": "Resume not found"}), 404
    try:
        cfg = load_config()
        cfg["selected_resume"] = resume_name
        save_config(cfg)
        return jsonify({"status": "selected", "name": resume_name})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/mark-read", methods=["POST"])
def api_mark_read():
    jobs = load_jobs()
    for j in jobs:
        j["is_new"] = False
    save_jobs(jobs)
    return jsonify({"status": "ok"})

@app.route("/api/test-email", methods=["POST"])
def api_test_email():
    cfg = load_config()
    data = request.json
    # temporarily update config with form values for test
    test_cfg = cfg.copy()
    test_cfg.update(data)
    try:
        send_email_alert([{
            "title": "Test Alert — Associate Product Manager",
            "company": "MIKO",
            "location": "Mumbai",
            "url": "https://linkedin.com",
            "posted": datetime.now().strftime("%Y-%m-%d")
        }], test_cfg)
        return jsonify({"status": "sent"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/stats")
def api_stats():
    jobs = load_jobs()
    new_count = sum(1 for j in jobs if j.get("is_new"))
    today = datetime.now().strftime("%Y-%m-%d")
    today_count = sum(1 for j in jobs if j.get("scraped_at","").startswith(today))
    return jsonify({
        "total": len(jobs),
        "new": new_count,
        "today": today_count,
        "last_checked": jobs[0].get("scraped_at","Never") if jobs else "Never"
    })

# ── scheduler ─────────────────────────────────────────────────────────────────
scheduler = BackgroundScheduler()

def restart_scheduler():
    global scheduler
    try:
        scheduler.remove_all_jobs()
        cfg = load_config()
        interval = cfg.get("check_interval_minutes", 30)
        scheduler.add_job(fetch_all_jobs, "interval", minutes=interval, id="job_fetch")
        print(f"[scheduler] Check interval: every {interval} min")
    except Exception as e:
        print(f"[scheduler] Error: {e}")

if __name__ == "__main__":
    restart_scheduler()
    if not scheduler.running:
        scheduler.start()
    port = int(os.getenv("PORT", 3000))
    host = os.getenv("HOST", "0.0.0.0")
    print("\n" + "="*50)
    print(f"  🎯 Job Hunter — Running at http://{host}:{port}")
    print("="*50 + "\n")
    app.run(debug=False, host=host, port=port, use_reloader=False)
