import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.modules.ingestion import DocumentIngestor
from app.modules.rag_engine import HybridRAGEngine
from app.modules.llm_agents import AIEDMultiAgentEngine
from app.modules.exporter import export_syllabus_to_docx
from app.integrations.moodle_client import MoodleAPIClient
from app.core.schemas import CourseSyllabus, AssessmentBank

app = FastAPI(
    title="AIED Auto Syllabus & Lecture Generator",
    description="Hệ thống tạo bài giảng và đề cương môn học tự động bằng LLM, RAG & Moodle API",
    version="2.0.0"
)

os.makedirs("static", exist_ok=True)
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("output", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

ingestor = DocumentIngestor()
rag_engine = HybridRAGEngine()

class GenerateRequest(BaseModel):
    course_code: str
    course_name: str
    credits: int = 3
    total_weeks: int = 15
    topic_query: str = "Mục tiêu môn học, nội dung các chương và tài liệu tham khảo"

class AssessmentRequest(BaseModel):
    syllabus: CourseSyllabus
    num_questions: int = 10

class TutorRequest(BaseModel):
    question: str

@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")

@app.get("/api/v1/kb/stats")
def kb_stats():
    return rag_engine.get_stats()

@app.post("/api/v1/ingest")
async def ingest_document(file: UploadFile = File(...)):
    try:
        save_path = f"data/uploads/{file.filename}"
        with open(save_path, "wb") as f:
            f.write(await file.read())
        chunks = ingestor.ingest_file(save_path)
        rag_engine.index_chunks(chunks)
        return {
            "status": "success",
            "filename": file.filename,
            "chunks_indexed": len(chunks),
            "kb_stats": rag_engine.get_stats()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/generate-syllabus")
def create_syllabus(req: GenerateRequest):
    try:
        agent = AIEDMultiAgentEngine()
        contexts = rag_engine.retrieve(req.topic_query, top_k=8)
        syllabus = agent.generate_syllabus(
            course_code=req.course_code,
            course_name=req.course_name,
            credits=req.credits,
            total_weeks=req.total_weeks,
            retrieved_contexts=contexts
        )
        feedback = agent.evaluate_syllabus_feedback(syllabus)
        docx_filename = f"{req.course_code}_Syllabus.docx"
        docx_path = f"output/{docx_filename}"
        export_syllabus_to_docx(syllabus, docx_path)
        return {
            "syllabus": syllabus,
            "feedback": feedback,
            "docx_download_url": f"/api/v1/download/{docx_filename}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/generate-assessments")
def create_assessments(req: AssessmentRequest):
    try:
        agent = AIEDMultiAgentEngine()
        bank = agent.generate_assessments(req.syllabus, num_questions=req.num_questions)
        xml_filename = f"{req.syllabus.course_code}_Moodle_Quiz.xml"
        xml_path = f"output/{xml_filename}"
        MoodleAPIClient.export_assessments_to_moodle_xml(bank, xml_path)
        return {
            "assessment_bank": bank,
            "moodle_xml_download_url": f"/api/v1/download/{xml_filename}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/tutor/ask")
def ask_tutor(req: TutorRequest):
    try:
        agent = AIEDMultiAgentEngine()
        contexts = rag_engine.retrieve(req.question, top_k=4)
        answer = agent.intelligent_tutor_chat(req.question, contexts)
        return {"answer": answer, "sources": [c["metadata"] for c in contexts]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/moodle/sync")
def sync_moodle(syllabus: CourseSyllabus):
    try:
        moodle = MoodleAPIClient()
        created = moodle.create_course_from_syllabus(syllabus)
        return {"status": "synced", "moodle_course": created}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/download/{filename}")
def download_output(filename: str):
    file_path = f"output/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp")
    return FileResponse(file_path, filename=filename)
