import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
body = doc._body._body
for i in range(30, 48):
    child = body[i]
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        p = docx.text.paragraph.Paragraph(child, doc)
        print(f"Child {i} [p]: text='{p.text}' xml={child.xml[:120]}")
    elif tag == 'tbl':
        tbl = docx.table.Table(child, doc)
        print(f"Child {i} [tbl]: {len(tbl.rows)} rows")
    else:
        print(f"Child {i} [{tag}]")

