import html
from typing import Dict, Any
import requests
from app.core.config import settings
from app.core.schemas import CourseSyllabus, AssessmentBank

class MoodleAPIClient:
    """
    Client kết nối Moodle Web Services REST API:
    - Tạo khóa học mới từ CourseSyllabus (core_course_create_courses)
    - Xuất ngân hàng câu hỏi sang định dạng Moodle XML chuẩn để nhập trực tiếp vào Moodle Quiz.
    """

    def __init__(self):
        self.base_url = f"{settings.MOODLE_URL.rstrip('/')}/webservice/rest/server.php"
        self.token = settings.MOODLE_TOKEN

    def _call(self, wsfunction: str, params: Dict[str, Any]) -> Any:
        if not self.token:
            raise ValueError("Chưa cấu hình MOODLE_TOKEN trong tệp .env")
        payload = {
            "wstoken": self.token,
            "wsfunction": wsfunction,
            "moodlewsrestformat": "json",
            **params
        }
        resp = requests.post(self.base_url, data=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, dict) and "exception" in data:
            raise RuntimeError(f"Moodle API Error [{data.get('errorcode')}]: {data.get('message')}")
        return data

    def create_course_from_syllabus(self, syllabus: CourseSyllabus) -> Dict[str, Any]:
        summary_html = f"<p>{html.escape(syllabus.course_description)}</p><h4>Chuẩn đầu ra (CLO):</h4><ul>"
        for clo in syllabus.clos:
            summary_html += f"<li><b>{html.escape(clo.clo_id)} ({html.escape(clo.bloom_level)}):</b> {html.escape(clo.description)}</li>"
        summary_html += "</ul>"

        params = {
            "courses[0][fullname]": f"{syllabus.course_code} - {syllabus.course_name}",
            "courses[0][shortname]": syllabus.course_code,
            "courses[0][categoryid]": settings.MOODLE_CATEGORY_ID,
            "courses[0][summary]": summary_html,
            "courses[0][summaryformat]": 1,
            "courses[0][format]": "topics",
            "courses[0][numsections]": syllabus.total_weeks
        }
        result = self._call("core_course_create_courses", params)
        return result[0] if isinstance(result, list) and result else result

    @staticmethod
    def export_assessments_to_moodle_xml(bank: AssessmentBank, output_path: str) -> str:
        """Chuyển đổi AssessmentBank sang định dạng Moodle XML chuẩn để Import vào ngân hàng câu hỏi."""
        lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<quiz>"]
        for idx, q in enumerate(bank.questions, 1):
            q_name = html.escape(f"[{q.clo_id} - {q.bloom_level}] Câu {idx}")
            q_text = html.escape(q.question_text)
            q_exp = html.escape(q.explanation)
            lines.append('  <question type="multichoice">')
            lines.append(f"    <name><text>{q_name}</text></name>")
            lines.append(f'    <questiontext format="html"><text><![CDATA[<p>{q_text}</p>]]></text></questiontext>')
            lines.append(f'    <generalfeedback format="html"><text><![CDATA[<p>{q_exp}</p>]]></text></generalfeedback>')
            lines.append("    <single>true</single>")
            lines.append("    <shuffleanswers>true</shuffleanswers>")
            for opt_i, opt_text in enumerate(q.options):
                fraction = "100" if opt_i == q.correct_answer_index else "0"
                lines.append(f'    <answer fraction="{fraction}" format="html">')
                lines.append(f"      <text><![CDATA[<p>{html.escape(opt_text)}</p>]]></text>")
                lines.append("    </answer>")
            lines.append("  </question>")
        lines.append("</quiz>")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return output_path
