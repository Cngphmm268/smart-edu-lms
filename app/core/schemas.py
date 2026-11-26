from typing import List, Optional, Literal
from pydantic import BaseModel, Field

class CLOItem(BaseModel):
    clo_id: str = Field(..., description="Mã chuẩn đầu ra, VD: CLO1, CLO2")
    description: str = Field(..., description="Mô tả chuẩn đầu ra bắt đầu bằng động từ hành động")
    bloom_level: Literal["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"] = Field(
        ..., description="Bậc nhận thức theo thang Bloom"
    )
    mapped_plos: List[str] = Field(default_factory=list, description="Mã chuẩn đầu ra CTĐT (PLO) tương ứng")

class WeekPlan(BaseModel):
    week: int = Field(..., ge=1, le=16, description="Số thứ tự tuần học")
    chapter_ref: str = Field(..., description="Chương/mục tham chiếu trong giáo trình")
    topic: str = Field(..., description="Chủ đề giảng dạy trong tuần")
    detailed_content: List[str] = Field(..., description="Các nội dung chi tiết cần truyền đạt")
    teaching_methods: List[str] = Field(..., description="Phương pháp dạy và học")
    clos_addressed: List[str] = Field(..., description="Các mã CLO được đáp ứng trong tuần")
    lecture_slide_outline: List[str] = Field(default_factory=list, description="Dàn ý chi tiết các slide bài giảng")
    recommended_readings: List[str] = Field(default_factory=list, description="Học liệu đọc thêm cho tuần học")

class AssessmentRubric(BaseModel):
    component: str = Field(..., description="Thành phần đánh giá (Chuyên cần, Giữa kỳ, Bài tập lớn, Cuối kỳ)")
    weight_percent: int = Field(..., ge=0, le=100, description="Trọng số phần trăm (%)")
    method: str = Field(..., description="Hình thức đánh giá")
    clos_evaluated: List[str] = Field(..., description="Các mã CLO được đánh giá")

class ReferenceItem(BaseModel):
    title: str
    authors: str
    year: Optional[str] = None
    ref_type: Literal["Giáo trình chính", "Tài liệu tham khảo", "Học liệu mở"]

class CourseSyllabus(BaseModel):
    course_code: str = Field(..., description="Mã học phần, VD: IT4611")
    course_name: str = Field(..., description="Tên học phần tiếng Việt")
    course_name_en: str = Field(..., description="Tên học phần tiếng Anh")
    credits: int = Field(..., ge=1, le=6, description="Số tín chỉ")
    total_weeks: int = Field(default=15, description="Tổng số tuần giảng dạy")
    prerequisites: List[str] = Field(default_factory=list, description="Học phần tiên quyết")
    course_description: str = Field(..., description="Mô tả tóm tắt nội dung và mục tiêu học phần")
    clos: List[CLOItem]
    weekly_plan: List[WeekPlan]
    assessments: List[AssessmentRubric]
    references: List[ReferenceItem]

class QuizQuestion(BaseModel):
    question_text: str
    options: List[str] = Field(..., min_length=4, max_length=4, description="4 phương án A, B, C, D")
    correct_answer_index: int = Field(..., ge=0, le=3)
    explanation: str
    bloom_level: str
    clo_id: str

class AssessmentBank(BaseModel):
    course_code: str
    questions: List[QuizQuestion]

class FeedbackReport(BaseModel):
    overall_score: int = Field(..., ge=0, le=100, description="Điểm chất lượng đề cương theo chuẩn OBE (0-100)")
    is_approved: bool = Field(..., description="Đạt tiêu chuẩn xuất bản hay chưa")
    clo_coverage_check: str = Field(..., description="Phân tích độ bao phủ của tất cả CLO qua các tuần & bài kiểm tra")
    bloom_balance_check: str = Field(..., description="Đánh giá sự tăng tiến mức độ nhận thức Bloom")
    weight_sum_valid: bool = Field(..., description="Tổng trọng số đánh giá có bằng 100% hay không")
    strengths: List[str]
    improvements_needed: List[str]
