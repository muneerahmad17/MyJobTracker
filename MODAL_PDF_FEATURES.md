# New Features: LaTeX Modal & PDF Compilation

## ✅ What's Been Added

### 1. LaTeX Tailoring in Job Card Modal
**When you click "Tailor resume" on a job card:**
- New format selector appears (Plain text | LaTeX)
- Choose your preferred format before tailoring
- Tailor your resume directly from the job listing

### 2. PDF Download for LaTeX
**After tailoring a LaTeX resume:**
- **⬇ .tex** button - Download raw LaTeX code
- **⬇ PDF** button - Auto-compile to PDF and download

**Note**: PDF button requires BasicTeX installed on your Mac

### 3. Enhanced Resume Tailor Tab
**In the manual tailoring tab:**
- Format selector at the top (Plain text | LaTeX)
- LaTeX-specific download buttons:
  - .tex (raw code)
  - PDF (compiled resume)

---

## 🛠️ Installing BasicTeX for PDF Compilation

### Option 1: Homebrew (Easiest)
```bash
brew install basictex
```

### Option 2: Manual Installation
1. Visit: https://www.tug.org/mactex/
2. Download "BasicTeX" (smaller than full MacTeX)
3. Install the .pkg file
4. Restart your terminal

### Verify Installation
```bash
pdflatex --version
```
Should show version info if installed correctly

---

## 📋 How to Use

### From Job Card Modal (Fastest):
1. **Browse jobs** in "Job Feed" tab
2. **Click "Tailor resume"** on any job card
3. **Select format**: Choose "LaTeX"
4. **Tailor**: Click "✦ Tailor with AI"
5. **Download**: Choose either:
   - "⬇ .tex" for code only
   - "⬇ PDF" for compiled PDF

### From Resume Tailor Tab (Manual):
1. Go to **Resume Tailor** tab
2. Select **"LaTeX"** from format dropdown
3. Enter job title, company, and description
4. Click **"✦ Tailor resume with AI"**
5. Download as **.tex** or **PDF**

---

## 🚀 Key Features

✅ **LaTeX format support in modal** - Tailor directly from job listings  
✅ **PDF compilation** - One-click PDF generation from LaTeX  
✅ **No data upload** - Everything happens locally  
✅ **Graceful error handling** - Clear messages if BasicTeX not installed  
✅ **Same recruiter prompt** - ATS optimization applied to both formats  
✅ **Multiple downloads** - .tex code, PDF, .docx, .pdf text formats  

---

## ⚙️ Technical Details

### New API Endpoints:
- **POST /api/download-resume-latex-pdf** - Compile LaTeX to PDF

### New JavaScript Functions:
- `updateModalFormat()` - Handle format switching in modal
- Enhanced `downloadFromModal()` - Support .tex and LaTeX PDF downloads
- Enhanced `downloadResume()` - Support LaTeX PDF downloads
- Enhanced `tailorFromModal()` - Support LaTeX format selection

### New Python Function:
- `compile_latex_to_pdf()` - Uses pdflatex to compile LaTeX code

### Imports Added:
- `subprocess` - For running pdflatex command
- `tempfile` - For temporary LaTeX compilation
- `shutil` - For cleanup of temporary files

---

## 🔍 Error Handling

If you see this error when downloading PDF:
```
"PDF Compilation Error: pdflatex not found on system"
```

**Fix**: Install BasicTeX via Homebrew:
```bash
brew install basictex
```

Then restart your app and try again.

---

## 📂 Files Modified

### Backend (app.py):
- Added `subprocess`, `tempfile`, `shutil` imports
- Added `compile_latex_to_pdf()` function
- Added `/api/download-resume-latex-pdf` endpoint

### Frontend (index.html):
- Added format selector to modal
- Added .tex and PDF download buttons to modal
- Added PDF download button to Resume Tailor tab
- Updated `tailorFromModal()` function
- Added `updateModalFormat()` function
- Enhanced `downloadFromModal()` function
- Enhanced `downloadResume()` function
- Enhanced `tailorResume()` function
- Added `modalTailorFormat` state variable

---

## 💡 Tips

1. **First time PDF?** Make sure BasicTeX is installed (see above)
2. **Large JD?** Paste the full job description for better optimization
3. **Error on compile?** Check the preview - syntax errors show up there
4. **Want to edit?** Download .tex, edit in Overleaf, recompile

---

## 🎯 Workflow Examples

### Example 1: Quick PDF from Job Card
1. Browse jobs
2. Find a job you like
3. Click "Tailor resume"
4. Select "LaTeX" format
5. Tailor with AI
6. Click "⬇ PDF"
7. Done! PDF ready to apply

### Example 2: Manual Tailoring with Multiple Formats
1. Go to Resume Tailor tab
2. Select "LaTeX" format
3. Paste job details
4. Tailor resume
5. Download .tex for Overleaf editing
6. Or download PDF to apply immediately

---

## ✨ What Stays the Same

- Same recruiter prompt framework
- Same tailoring quality
- Same ATS optimization
- No fabrication of achievements
- All metrics and dates preserved
- Structure unchanged

---

**Status**: ✅ Fully Implemented
**Version**: 2.0 - LaTeX Modal + PDF Compilation
**Last Updated**: May 19, 2026
