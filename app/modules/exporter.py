from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from app.core.schemas import CourseSyllabus

def export_syllabus_to_docx(syllabus: CourseSyllabus, output_path: str) -> str:
    """Xuất dữ liệu CourseSyllabus chuẩn JSON sang tệp Microsoft Word (.docx) theo mẫu chuẩn đại học."""
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    title = doc.add_heading("ĐỀ CƯƠNG CHI TIẾT HỌC PHẦN", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p_info = doc.add_paragraph()
    r1 = p_info.add_run(f"Tên học phần: {syllabus.course_name} ({syllabus.course_name_en})\n")
    r1.bold = True
    p_info.add_run(f"Mã học phần: {syllabus.course_code}   |   Số tín chỉ: {syllabus.credits}   |   Thời lượng: {syllabus.total_weeks} tuần\n")
    p_info.add_run(f"Học phần tiên quyết: {', '.join(syllabus.prerequisites) if syllabus.prerequisites else 'Không'}")

    doc.add_heading("1. Mô tả tóm tắt học phần", level=1)
    doc.add_paragraph(syllabus.course_description)

    doc.add_heading("2. Chuẩn đầu ra của học phần (CLO)", level=1)
    clo_table = doc.add_table(rows=1, cols=4)
    clo_table.style = "Table Grid"
    hdr = clo_table.rows[0].cells
    hdr[0].text = "Mã CLO"
    hdr[1].text = "Mô tả chuẩn đầu ra"
    hdr[2].text = "Mức Bloom"
    hdr[3].text = "PLO tương ứng"
    for clo in syllabus.clos:
        row = clo_table.add_row().cells
        row[0].text = clo.clo_id
        row[1].text = clo.description
        row[2].text = clo.bloom_level
        row[3].text = ", ".join(clo.mapped_plos)

    doc.add_heading("3. Kế hoạch giảng dạy chi tiết theo tuần", level=1)
    plan_table = doc.add_table(rows=1, cols=5)
    plan_table.style = "Table Grid"
    ph = plan_table.rows[0].cells
    ph[0].text = "Tuần"
    ph[1].text = "Chủ đề & Chương tham chiếu"
    ph[2].text = "Nội dung chi tiết & Dàn ý Slide"
    ph[3].text = "Phương pháp"
    ph[4].text = "CLO"

    for wp in syllabus.weekly_plan:
        row = plan_table.add_row().cells
        row[0].text = str(wp.week)
        row[1].text = f"{wp.topic}\n({wp.chapter_ref})"
        content_txt = "\n".join([f"- {item}" for item in wp.detailed_content])
        slide_txt = "\n".join([f"  * Slide: {s}" for s in wp.lecture_slide_outline])
        row[2].text = f"{content_txt}\n{slide_txt}".strip()
        row[3].text = ", ".join(wp.teaching_methods)
        row[4].text = ", ".join(wp.clos_addressed)

    doc.add_heading("4. Phương pháp kiểm tra, đánh giá", level=1)
    ass_table = doc.add_table(rows=1, cols=4)
    ass_table.style = "Table Grid"
    ah = ass_table.rows[0].cells
    ah[0].text = "Thành phần"
    ah[1].text = "Trọng số (%)"
    ah[2].text = "Hình thức đánh giá"
    ah[3].text = "CLO đánh giá"
    for a in syllabus.assessments:
        row = ass_table.add_row().cells
        row[0].text = a.component
        row[1].text = f"{a.weight_percent}%"
        row[2].text = a.method
        row[3].text = ", ".join(a.clos_evaluated)

    doc.add_heading("5. Tài liệu học tập & Tham khảo", level=1)
    for ref in syllabus.references:
        doc.add_paragraph(f"[{ref.ref_type}] {ref.authors} ({ref.year or 'N/A'}). {ref.title}.", style="List Bullet")

    doc.save(output_path)
    return output_path
