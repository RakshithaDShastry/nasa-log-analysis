import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
for i, p in enumerate(doc.paragraphs):
    for r in p.runs:
        if 'lastRenderedPageBreak' in r._element.xml:
            print(f"lastRenderedPageBreak in P{i}")
        if 'br' in r._element.xml:
            print(f"br in P{i}: {r._element.xml}")

