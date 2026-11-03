import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
body = doc._body._body
for i, child in enumerate(body):
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        p = docx.text.paragraph.Paragraph(child, doc)
        if p.text.strip():
            print(f"Child {i} [p]: {p.text.strip()[:60]}")
    elif tag == 'tbl':
        tbl = docx.table.Table(child, doc)
        print(f"Child {i} [tbl]: {len(tbl.rows)} rows")
    else:
        print(f"Child {i} [{tag}]")

