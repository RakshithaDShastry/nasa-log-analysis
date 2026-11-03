import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
for i, part in enumerate(doc.part.related_parts.values()):
    print(f"Part {i}: {part.content_type}")

# Check section 0 and section 1
print("Section 0 header:", [p.text for p in doc.sections[0].header.paragraphs])
print("Section 0 footer:", [p.text for p in doc.sections[0].footer.paragraphs])
if len(doc.sections) > 1:
    print("Section 1 header:", [p.text for p in doc.sections[1].header.paragraphs])
    print("Section 1 footer:", [p.text for p in doc.sections[1].footer.paragraphs])

# Check where the section break is located
for p_idx, p in enumerate(doc.paragraphs):
    if p._element.xpath('.//w:sectPr'):
        print(f"Section break found in paragraph {p_idx}")

