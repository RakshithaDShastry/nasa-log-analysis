import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
print("--- PARAGRAPHS ---")
for p in doc.paragraphs:
    text = p.text.strip()
    if text:
        print(text)

print("\n--- TABLES ---")
for t_idx, table in enumerate(doc.tables):
    print(f"Table {t_idx}:")
    for r_idx, row in enumerate(table.rows):
        cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
        print(f"  Row {r_idx}: {cells}")

