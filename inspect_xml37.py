import docx

doc = docx.Document('/home/rakshitha/project/BDA_ ABA_Report_Front Page.docx')
body = doc._body._body
print("Child 36 XML:", body[36].xml)
print("Child 37 XML:", body[37].xml)

