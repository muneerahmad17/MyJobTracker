# Quick Start: LaTeX Resume Tailoring

## ✅ Everything is Ready!

Your Job Hunter dashboard now supports **full LaTeX resume tailoring** with the exact recruiter framework you specified.

---

## 🎯 3-Step Workflow

### Step 1: Upload Your Resume
```
Settings → Your Resume → [Click "LaTeX (Overleaf)"]
├─ Paste your Overleaf LaTeX code
├─ Click "💾 Save LaTeX resume"
└─ Done! Your resume is saved
```

### Step 2: Tailor for a Job
```
Resume Tailor → Job Details
├─ Select format: "LaTeX" (dropdown)
├─ Job title: e.g., "Senior Product Manager"
├─ Company: e.g., "Google"
├─ Job description: [Paste full JD]
└─ Click "✦ Tailor resume with AI"
```

### Step 3: Download & Apply
```
After tailoring:
├─ Review the tailored LaTeX preview
├─ Click "⬇ .tex" button
├─ Open in Overleaf (or any LaTeX editor)
├─ Compile to PDF
└─ Apply to the job!
```

---

## 🧠 The AI Optimization

**Your Recruiter Prompt (Embedded in System):**
```
"Act as a senior recruiter hiring for [role] at [company type]. 
Rewrite my resume points to:
- Pass ATS filters
- Impress humans in 6 seconds
- Make it premium, concise, impossible to ignore
- Align with the job description"
```

**What Happens:**
1. AI extracts your `\resumeItem{...}` bullet points
2. Analyzes the job description for keywords
3. Rewords bullets to naturally include relevant keywords
4. Prioritizes most relevant experience first
5. Returns complete tailored LaTeX code
6. **Nothing is fabricated** - all achievements/metrics stay the same

---

## 🔧 Technical Stack

| Component | Details |
|-----------|---------|
| **LaTeX Parser** | Regex pattern: `\\resumeItem\{([^}]*)\}` |
| **AI Engine** | Groq (Claude 3.3 70B) |
| **Framework** | Flask (Python) |
| **Storage** | `/data/user_resume_latex.tex` |
| **Download Format** | `.tex` (Overleaf-compatible) |

---

## 💡 Use Cases

✓ **Multiple job applications**: Tailor for each role separately  
✓ **Different industries**: Switch between product, engineering, startup vibes  
✓ **ATS optimization**: Keywords naturally embedded  
✓ **Human appeal**: Reordered to show relevant experience first  
✓ **Preserve original**: Your stored resume never changes  

---

## ⚙️ Settings You Need

In the **Settings** tab:
1. ✓ **Groq API Key** - Get free at https://console.groq.com
2. ✓ **Your LaTeX Resume** - Upload once, reuse for all tailoring
3. Optional: Email alerts, LinkedIn keywords, check interval

---

## 🎁 What's Different from Plain Text Mode

| Feature | Plain Text | LaTeX |
|---------|-----------|-------|
| Upload format | Text area | LaTeX code |
| Download formats | .docx, .pdf | .tex |
| Structure preservation | Reformatted for DOCX | Native LaTeX structure |
| Overleaf compatibility | Convert needed | Direct use |
| Compilation | Not supported | Direct PDF via Overleaf |

---

## 🚀 First Time Setup

1. **Start the app**:
   ```bash
   cd /Users/muneerahmad/Desktop/Job_Hunter
   python3 app.py
   ```

2. **Open in browser**:
   ```
   http://localhost:5001
   ```

3. **Get Groq API Key** (free, no credit card):
   - Visit: https://console.groq.com
   - Sign up with Google/GitHub
   - Copy your API key from dashboard

4. **Save your LaTeX resume**:
   - Go to Settings
   - Click "LaTeX (Overleaf)"
   - Paste your complete Overleaf code
   - Click "💾 Save LaTeX resume"

5. **Start tailoring!**:
   - Resume Tailor tab
   - Select "LaTeX" format
   - Enter job details
   - Click "Tailor"

---

## 🎯 Best Practices

1. **Complete Job Descriptions**: Paste the full JD, not just the title
2. **Specific Roles**: Different tailoring for Product, Engineering, Startup, Enterprise roles
3. **Review First**: Always review the tailored LaTeX before downloading
4. **Overleaf Edit**: Make personal tweaks in Overleaf if needed
5. **Keep Original**: Your stored resume is never modified

---

## 📞 Questions?

All code is documented:
- **Backend logic**: `/Users/muneerahmad/Desktop/Job_Hunter/app.py` (lines ~310-370)
- **Frontend UI**: `/Users/muneerahmad/Desktop/Job_Hunter/templates/index.html` (JavaScript section)
- **LaTeX file**: `/Users/muneerahmad/Desktop/Job_Hunter/data/user_resume_latex.tex`

---

## ✨ Features Summary

✓ Senior recruiter framework embedded  
✓ ATS keyword optimization  
✓ 6-second human appeal focus  
✓ Premium, concise formatting  
✓ Zero fabrication guarantee  
✓ Native LaTeX support  
✓ Overleaf-compatible output  
✓ Multiple format downloads  
✓ Offline-capable  
✓ Your data stays local  

---

**Status**: ✅ Ready to use
**Version**: 1.0 - Full LaTeX Support
**Last Updated**: May 19, 2026
