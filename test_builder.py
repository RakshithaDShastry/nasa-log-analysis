import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')

# Remove stub paragraphs 37+
for p in list(doc.paragraphs[37:]):
    p._element.getparent().remove(p._element)

# Add page break
doc.add_page_break()

# Test adding a section heading
p_head = doc.add_paragraph()
r = p_head.add_run("1. Abstract")
r.bold = True
r.font.size = Pt(16)
r.font.color.rgb = RGBColor(0, 51, 102)

# Test adding picture
doc.add_picture('/home/rakshitha/project/charts/system_architecture.png', width=Inches(6.0))

doc.save('/home/rakshitha/project/test_out.docx')
print("Successfully saved test_out.docx")

