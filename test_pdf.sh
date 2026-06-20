#!/bin/bash
cd /Users/muneerahmad/Desktop/Job_Hunter
pdflatex -interaction=nonstopmode -output-directory=/tmp data/user_resume_latex.tex > /tmp/pdflatex_out.log 2>&1
if [ -f /tmp/user_resume_latex.pdf ]; then
    echo "✓ PDF compilation successful"
    ls -lh /tmp/user_resume_latex.pdf
    file /tmp/user_resume_latex.pdf
else
    echo "✗ PDF compilation failed"
    tail -20 /tmp/pdflatex_out.log
fi
