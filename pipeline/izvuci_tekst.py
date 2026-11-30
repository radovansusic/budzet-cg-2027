"""Ekstrakcija teksta, metod B (pdfplumber). Metod A je pdftotext -layout.
Upotreba: python izvuci_tekst.py ulaz.pdf od do izlaz.txt"""
import sys, pdfplumber
src, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
with pdfplumber.open(src) as pdf, open(out,'w',encoding='utf-8') as f:
    for i in range(a-1, b):
        f.write(f'<<<PAGE {i+1}>>>\n' + (pdf.pages[i].extract_text() or '') + '\n')
