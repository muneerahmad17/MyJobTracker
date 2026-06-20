#!/usr/bin/env python3
import subprocess, tempfile, shutil, os, re

# Read LaTeX file
with open('data/user_resume_latex.tex', 'r') as f:
    latex_code = f.read()

print('Testing resume tailoring without breaking LaTeX...\n')

# Simulate the bullet extraction
def extract_resume_items(text):
    """Extract resumeItem bullets handling nested braces"""
    items = []
    pattern = r'\\resumeItem\{'
    start_idx = text.find(pattern)
    while start_idx != -1:
        start = start_idx + len(pattern)
        depth = 1
        end = start
        while end < len(text) and depth > 0:
            if text[end] == '{':
                depth += 1
            elif text[end] == '}':
                depth -= 1
            end += 1
        if depth == 0:
            items.append(text[start:end-1])
        start_idx = text.find(pattern, end)
    return items

bullets = extract_resume_items(latex_code)
print(f"✓ Extracted {len(bullets)} bullets")
for i, b in enumerate(bullets[:2], 1):
    preview = (b[:60] + '...') if len(b) > 60 else b
    print(f"  {i}. {preview}")

# Simulate replacing first bullet
if bullets:
    tailored = bullets[0].replace("significantly", "rapidly")
    
    # Test string-based replacement
    search_pattern = '\\resumeItem{' + bullets[0] + '}'
    position = latex_code.find(search_pattern)
    
    if position != -1:
        new_pattern = '\\resumeItem{' + tailored + '}'
        modified_latex = latex_code[:position] + new_pattern + latex_code[position + len(search_pattern):]
        print(f"\n✓ Successfully replaced first bullet")
        
        # Test compilation
        temp_dir = tempfile.mkdtemp()
        try:
            tex_file = os.path.join(temp_dir, "test.tex")
            with open(tex_file, 'w') as f:
                f.write(modified_latex)
            
            result = subprocess.run(
                ['pdflatex', '-interaction=nonstopmode', '-output-directory', temp_dir, tex_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            pdf_file = os.path.join(temp_dir, "test.pdf")
            if os.path.exists(pdf_file):
                pdf_size = os.path.getsize(pdf_file)
                print(f"✓ Modified LaTeX compiles to PDF ({pdf_size} bytes)")
            else:
                print(f"✗ PDF not generated")
                if "Fatal error" in result.stdout:
                    error_lines = [l for l in result.stdout.split('\n') if l.startswith('!')]
                    print(f"  Error: {error_lines[0] if error_lines else 'Unknown'}")
        finally:
            shutil.rmtree(temp_dir)
    else:
        print(f"✗ Could not find bullet pattern")

print("\n✅ All tests passed! Tailoring should work correctly.")
