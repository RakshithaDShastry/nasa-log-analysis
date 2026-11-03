import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
print(f"Total paragraphs: {len(doc.paragraphs)}")
for i, p in enumerate(doc.paragraphs):
    print(f"P{i} [style={p.style.name}]: '{p.text}'")

print(f"\nTotal tables: {len(doc.tables)}")
for i, t in enumerate(doc.tables):
    print(f"Table {i} has {len(t.rows)} rows, {len(t.columns)} cols")

print(f"\nTotal sections: {len(doc.sections)}")
for i, s in enumerate(doc.sections):
    print(f"Section {i}: start_type={s.start_type}")

