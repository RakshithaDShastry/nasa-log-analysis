import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
for p in list(doc.paragraphs[37:]):
    p._element.getparent().remove(p._element)

last_p = doc.paragraphs[-1]
print("Last paragraph xml:", last_p._element.xml)

