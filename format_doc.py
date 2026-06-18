import docx
from docx.shared import Pt, Cm, Emu, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import copy

doc = docx.Document(r"C:\Users\hejia\Downloads\OS-lab9-实验报告模板-2026春.docx")

# =========================================================
# 1. Fix title page (Section 0) paragraphs
# =========================================================
for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if not text:
        continue

    # Set line spacing for all paragraphs
    para.paragraph_format.line_spacing = 1.5

    if i == 3:  # 网络空间安全学院
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(40)
        para.paragraph_format.space_after = Pt(8)
        for run in para.runs:
            run.font.size = Pt(26)
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
            run.font.bold = True

    elif i == 6:  # 《操作系统（OS）与安全》
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(36)
        para.paragraph_format.space_after = Pt(4)
        for run in para.runs:
            run.font.size = Pt(26)
            run.font.name = "华文隶书"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "华文隶书")
            run.font.bold = True

    elif i == 8:  # 实验（Linux）报告(2026春)
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(8)
        para.paragraph_format.space_after = Pt(30)
        for run in para.runs:
            run.font.name = "黑体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
            run.font.bold = True

    elif i in [9, 10, 11, 12, 13]:  # Metadata: 实验名称, Nachos, 完成人, 发布日期, 提交日期
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.first_line_indent = Cm(2.0)
        for run in para.runs:
            run.font.size = Pt(16)
            run.font.name = "黑体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
            run.font.bold = True

# =========================================================
# 2. Fix table formatting
# =========================================================
table = doc.tables[0]

# Set table borders - clean, thin borders
tbl = table._tbl
tblPr = tbl.tblPr
if tblPr is None:
    tblPr = parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    tbl.insert(0, tblPr)

# Remove any existing borders
for existing in tblPr.findall(qn("w:tblBorders")):
    tblPr.remove(existing)

# Add new clean borders
border_style = parse_xml(
    f'<w:tblBorders {nsdecls("w")}>'
    '  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
    '</w:tblBorders>'
)
tblPr.append(border_style)

# Set table width to 100%
for existing in tblPr.findall(qn("w:tblW")):
    tblPr.remove(existing)
tbl_width = parse_xml(f'<w:tblW {nsdecls("w")} w:type="pct" w:w="5000"/>')
tblPr.append(tbl_width)

# Process each row/cell
for ri, row in enumerate(table.rows):
    for ci, cell in enumerate(row.cells):
        tc = cell._tc
        tcPr = tc.tcPr
        if tcPr is None:
            tcPr = parse_xml(f'<w:tcPr {nsdecls("w")}/>')
            tc.insert(0, tcPr)

        # Set cell vertical alignment to center
        for existing in tcPr.findall(qn("w:vAlign")):
            tcPr.remove(existing)
        vAlign = parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>')
        tcPr.append(vAlign)

        # Left column (0) - label cells
        if ci == 0:
            # Width
            for existing in tcPr.findall(qn("w:tcW")):
                tcPr.remove(existing)
            tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="1800" w:type="dxa"/>')
            tcPr.append(tcW)

            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                para.paragraph_format.line_spacing = 1.5
                para.paragraph_format.space_before = Pt(3)
                para.paragraph_format.space_after = Pt(3)
                for run in para.runs:
                    run.font.size = Pt(12)
                    run.font.name = "宋体"
                    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(0, 0, 0)

        # Right column (1) - content cells
        elif ci == 1:
            # Width
            for existing in tcPr.findall(qn("w:tcW")):
                tcPr.remove(existing)
            tcW = parse_xml(f'<w:tcW {nsdecls("w")} w:w="8200" w:type="dxa"/>')
            tcPr.append(tcW)

            # Cell margins/padding
            for existing in tcPr.findall(qn("w:tcMar")):
                tcPr.remove(existing)
            tcMar = parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '  <w:top w:w="50" w:type="dxa"/>'
                '  <w:left w:w="120" w:type="dxa"/>'
                '  <w:bottom w:w="50" w:type="dxa"/>'
                '  <w:right w:w="120" w:type="dxa"/>'
                '</w:tcMar>'
            )
            tcPr.append(tcMar)

            for para in cell.paragraphs:
                para.paragraph_format.line_spacing = 1.35
                para.paragraph_format.space_before = Pt(1)
                para.paragraph_format.space_after = Pt(1)

                for run in para.runs:
                    if run.font.size is None:
                        run.font.size = Pt(11)
                    run.font.name = "宋体"
                    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
                    run.font.bold = False
                    run.font.color.rgb = RGBColor(0, 0, 0)

# =========================================================
# 3. Special handling for "实验过程描述和记录" (Cell [3,1])
#    Add blank space for flowchart and screenshots
# =========================================================
cell_31 = table.rows[3].cells[1]
cell_31_body = cell_31._tc

# Find paragraphs that need space after (for inserting flowcharts/screenshots)
insert_points = []
for pi, para in enumerate(cell_31.paragraphs):
    t = para.text.strip()
    if "给出按优先级进行线程切换的设计流程图" in t:
        insert_points.append((pi, para, "设计流程图"))
    elif "给出关键代码截图" in t:
        insert_points.append((pi, para, "关键代码截图"))
    elif "给出./nachos -K运行结果截图" in t:
        insert_points.append((pi, para, "运行结果截图"))

# Insert blank paragraphs + placeholder text for each insertion point
# Work backwards to preserve indices
for pi, para, label in reversed(insert_points):
    blank_lines = 6  # Number of blank lines for the placeholder area

    for _ in range(blank_lines):
        new_p = parse_xml(
            f'<w:p {nsdecls("w")}>'
            '  <w:pPr>'
            '    <w:spacing w:line="240" w:lineRule="auto"/>'
            '    <w:rPr>'
            '      <w:sz w:val="24"/>'
            '      <w:szCs w:val="24"/>'
            '      <w:rFonts w:ascii="宋体" w:eastAsia="宋体"/>'
            '    </w:rPr>'
            '  </w:pPr>'
            '  <w:r>'
            '    <w:rPr>'
            '      <w:sz w:val="24"/>'
            '      <w:szCs w:val="24"/>'
            '      <w:rFonts w:ascii="宋体" w:eastAsia="宋体"/>'
            '    </w:rPr>'
            '    <w:t xml:space="preserve"> </w:t>'
            '  </w:r>'
            '</w:p>'
        )
        para._element.addnext(new_p)

    # Add a note paragraph showing where to insert
    note_p = parse_xml(
        f'<w:p {nsdecls("w")}>'
        '  <w:pPr>'
        '    <w:jc w:val="center"/>'
        '    <w:spacing w:line="240" w:lineRule="auto"/>'
        '    <w:rPr>'
        '      <w:sz w:val="20"/>'
        '      <w:szCs w:val="20"/>'
        '      <w:color w:val="999999"/>'
        '      <w:rFonts w:ascii="宋体" w:eastAsia="宋体"/>'
        '    </w:rPr>'
        '  </w:pPr>'
        '  <w:r>'
        '    <w:rPr>'
        '      <w:sz w:val="20"/>'
        '      <w:szCs w:val="20"/>'
        '      <w:color w:val="999999"/>'
        '      <w:rFonts w:ascii="宋体" w:eastAsia="宋体"/>'
        '    </w:rPr>'
        f'    <w:t>（此处插入{label}）</w:t>'
        '  </w:r>'
        '</w:p>'
    )
    # Find the last blank paragraph we just inserted
    current = para._element
    for _ in range(blank_lines):
        siblings = list(current.itersiblings(tag=qn("w:p")))
        if siblings:
            current = siblings[0]
    current.addnext(note_p)


# =========================================================
# 4. Handle "参考资料和相关网站" (Cell [4,1]) - fix formatting
# =========================================================
cell_41 = table.rows[4].cells[1]
for para in cell_41.paragraphs:
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in para.runs:
        run.font.size = Pt(11)
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        run.font.bold = False
        run.font.color.rgb = RGBColor(0, 0, 0)

# =========================================================
# 5. Handle "本实验的总结" (Cell [5,1]) - fix formatting
# =========================================================
cell_51 = table.rows[5].cells[1]
for para in cell_51.paragraphs:
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    para.paragraph_format.first_line_indent = Cm(0.74)  # 2 chars indent
    for run in para.runs:
        run.font.size = Pt(11)
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        run.font.bold = False
        run.font.color.rgb = RGBColor(0, 0, 0)

# =========================================================
# 6. Handle "指导老师评议" (Cell [6,1]) - clean up
# =========================================================
cell_61 = table.rows[6].cells[1]
for para in cell_61.paragraphs:
    para.paragraph_format.line_spacing = 1.5
    for run in para.runs:
        if run.font.size is None:
            run.font.size = Pt(11)
        run.font.name = "宋体"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        run.font.color.rgb = RGBColor(0, 0, 0)

# =========================================================
# 7. Update section margins for better layout
# =========================================================
for section in doc.sections:
    if section.page_height > 10000000:  # Section 0 (A4)
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.17)
        section.right_margin = Cm(3.17)
    else:  # Section 1
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)

# =========================================================
# 8. Save
# =========================================================
output_path = r"C:\Users\hejia\Downloads\OS-lab9-实验报告模板-2026春_格式化.docx"
doc.save(output_path)
print(f"Document saved to: {output_path}")
print("Done! Formatting complete.")
