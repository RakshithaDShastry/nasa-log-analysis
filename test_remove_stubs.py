import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
print(f"Initial paragraphs: {len(doc.paragraphs)}")

# Remove paragraphs from index 37 onward
for p in list(doc.paragraphs[37:]):
    p._element.getparent().remove(p._element)

print(f"Remaining paragraphs: {len(doc.paragraphs)}")
for i, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"P{i}: {p.text.strip()}")

