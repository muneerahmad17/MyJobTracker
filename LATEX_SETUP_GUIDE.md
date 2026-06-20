# Job Hunter — LaTeX Resume Tailoring Setup Guide

## ✅ What's Been Configured

Your Job Hunter dashboard now has **full LaTeX resume support**. Here's what you can do:

### 1. **Upload Your LaTeX Resume**
- Go to **Settings** tab
- Click the **LaTeX (Overleaf)** button
- Paste your complete Overleaf LaTeX code
- Click **💾 Save LaTeX resume**

### 2. **Tailor Your Resume for Any Job**
- Go to **Resume Tailor** tab
- Select format: **LaTeX** (from dropdown)
- Enter:
  - **Job title**: e.g., "Senior Product Manager"
  - **Company**: e.g., "Google"
  - **Job description**: Paste the full JD (the more detail, the better)
- Click **✦ Tailor resume with AI**
- The system will:
  - Extract all `\resumeItem{...}` bullet points
  - Rewrite them using the senior recruiter framework
  - Preserve all metrics, dates, and accomplishments
  - Return the complete tailored LaTeX code

### 3. **Download Tailored Resume**
- After tailoring, click **⬇ .tex** button
- This downloads a Overleaf-compatible `.tex` file
- You can:
  - Open in Overleaf directly
  - Compile to PDF
  - Make further edits

---

## 📋 The Recruiter Framework

When you tailor your resume, the AI uses this exact prompt:

**"Act as a senior recruiter hiring for [target role] at [industry/company type]. Rewrite my resume points to:**
- **Pass ATS filters**
- **Impress humans in 6 seconds** 
- **Make it premium, concise, and impossible to ignore**
- **Align with the job description"**

---

## 🔧 Technical Details

### What Gets Tailored:
- ✓ Bullet points inside `\resumeItem{...}`
- ✓ Keyword optimization for ATS
- ✓ Reordering to highlight relevant experience first

### What Stays Unchanged:
- ✓ LaTeX structure & formatting
- ✓ All metrics and numbers (e.g., "16.9%", "Rs. 3+ crore")
- ✓ All dates and company names
- ✓ Section headers and layout
- ✓ No fabricated achievements

### File Locations:
- **LaTeX resume**: `/data/user_resume_latex.tex`
- **Plain text resume**: `/data/user_resume.txt` (for non-LaTeX mode)

---

## 🎯 Workflow Example

1. **Find a job posting** on LinkedIn
2. **Copy the job description**
3. Go to **Resume Tailor** → select **LaTeX** format
4. **Paste job details**:
   - Title: "Associate Product Manager"
   - Company: "MIKO"  
   - JD: [full description]
5. **Click Tailor** → Wait for AI optimization
6. **Review the tailored LaTeX** in the preview
7. **Download .tex** → Open in Overleaf
8. **Compile & apply!**

---

## 💡 Pro Tips

- **More detail in JD = Better optimization**: Paste the full job description, not just the title
- **Different tailoring for each role**: You can tailor multiple times for different jobs
- **Preserve your original**: The original LaTeX in Settings isn't modified
- **ATS + Human friendly**: The system optimizes for both ATS systems AND human recruiters

---

## 🚀 Ready to Use!

Your dashboard is now live at: **http://localhost:5001**

1. Open the dashboard
2. Go to **Settings** → Paste your LaTeX resume
3. Go to **Resume Tailor** → Select "LaTeX" → Start tailoring!

Good luck with your job hunt! 🎯
