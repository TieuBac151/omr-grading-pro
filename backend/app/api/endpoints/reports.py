from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List, Dict, Any
import pandas as pd
import json

from app.db.session import get_db
from app.core.auth import get_current_teacher
from app.models.main import Teacher, Exam, ExamResult, Student, Class

router = APIRouter()

@router.get("/exam/{exam_id}/summary")
def get_exam_summary(
    exam_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get summary statistics for an exam"""
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.teacher_id == current_teacher.id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    # Basic statistics
    results = db.query(ExamResult).filter(ExamResult.exam_id == exam_id).all()
    
    if not results:
        return {
            "exam_id": exam_id,
            "exam_name": exam.name,
            "total_students": 0,
            "graded_students": 0,
            "statistics": {}
        }
    
    scores = [result.score for result in results if result.score is not None]
    
    statistics = {
        "total_students": len(results),
        "graded_students": len(scores),
        "average_score": sum(scores) / len(scores) if scores else 0,
        "max_score": max(scores) if scores else 0,
        "min_score": min(scores) if scores else 0,
        "pass_rate": len([s for s in scores if s >= exam.passing_score]) / len(scores) * 100 if scores else 0
    }
    
    # Score distribution
    score_ranges = ["0-2", "2-4", "4-6", "6-8", "8-10"]
    distribution = {range_: 0 for range_ in score_ranges}
    
    for score in scores:
        if score <= 2:
            distribution["0-2"] += 1
        elif score <= 4:
            distribution["2-4"] += 1
        elif score <= 6:
            distribution["4-6"] += 1
        elif score <= 8:
            distribution["6-8"] += 1
        else:
            distribution["8-10"] += 1
    
    return {
        "exam_id": exam_id,
        "exam_name": exam.name,
        "statistics": statistics,
        "score_distribution": distribution
    }

@router.get("/exam/{exam_id}/question-analysis")
def get_question_analysis(
    exam_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Analyze question-level performance"""
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.teacher_id == current_teacher.id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    results = db.query(ExamResult).filter(ExamResult.exam_id == exam_id).all()
    
    if not results:
        return {"exam_id": exam_id, "question_analysis": []}
    
    # Get answer key
    answer_key = exam.answer_key
    
    question_analysis = []
    
    for question_num, correct_answer in answer_key.items():
        total_attempts = 0
        correct_attempts = 0
        answer_distribution = {}
        
        for result in results:
            if result.answers and str(question_num) in result.answers:
                total_attempts += 1
                student_answer = result.answers[str(question_num)]
                
                # Count answer distribution
                answer_distribution[student_answer] = answer_distribution.get(student_answer, 0) + 1
                
                # Count correct answers
                if student_answer == correct_answer:
                    correct_attempts += 1
        
        difficulty = (1 - (correct_attempts / total_attempts)) * 100 if total_attempts > 0 else 0
        
        question_analysis.append({
            "question_number": int(question_num),
            "correct_answer": correct_answer,
            "total_attempts": total_attempts,
            "correct_attempts": correct_attempts,
            "accuracy_rate": (correct_attempts / total_attempts) * 100 if total_attempts > 0 else 0,
            "difficulty_level": difficulty,
            "answer_distribution": answer_distribution
        })
    
    return {
        "exam_id": exam_id,
        "question_analysis": question_analysis
    }

@router.get("/class/{class_id}/performance")
def get_class_performance(
    class_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get performance overview for a class across all exams"""
    class_ = db.query(Class).filter(Class.id == class_id, Class.teacher_id == current_teacher.id).first()
    if not class_:
        raise HTTPException(status_code=404, detail="Class not found")
    
    # Get all students in the class
    students = db.query(Student).filter(Student.class_id == class_id).all()
    
    # Get all exam results for these students
    student_performance = []
    
    for student in students:
        results = db.query(ExamResult).filter(ExamResult.student_id == student.id).all()
        
        if results:
            avg_score = sum(result.score for result in results if result.score is not None) / len(results)
            passed_exams = len([result for result in results if result.score and result.score >= 5.0])
            
            student_performance.append({
                "student_id": student.id,
                "student_name": student.name,
                "student_code": student.student_code,
                "total_exams": len(results),
                "average_score": avg_score,
                "passed_exams": passed_exams,
                "pass_rate": (passed_exams / len(results)) * 100
            })
    
    # Class overall statistics
    if student_performance:
        class_avg = sum(sp["average_score"] for sp in student_performance) / len(student_performance)
        class_pass_rate = sum(sp["pass_rate"] for sp in student_performance) / len(student_performance)
    else:
        class_avg = 0
        class_pass_rate = 0
    
    return {
        "class_id": class_id,
        "class_name": class_.name,
        "total_students": len(students),
        "class_average_score": class_avg,
        "class_pass_rate": class_pass_rate,
        "student_performance": student_performance
    }

@router.get("/teacher/dashboard")
def get_teacher_dashboard(
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get dashboard data for teacher"""
    # Count classes
    class_count = db.query(Class).filter(Class.teacher_id == current_teacher.id).count()
    
    # Count students
    student_count = db.query(Student).join(Class).filter(Class.teacher_id == current_teacher.id).count()
    
    # Count exams
    exam_count = db.query(Exam).filter(Exam.teacher_id == current_teacher.id).count()
    
    # Count graded papers
    graded_count = db.query(ExamResult).join(Exam).filter(Exam.teacher_id == current_teacher.id).count()
    
    # Recent exams with statistics
    recent_exams = db.query(Exam).filter(Exam.teacher_id == current_teacher.id).order_by(Exam.created_at.desc()).limit(5).all()
    
    recent_exam_data = []
    for exam in recent_exams:
        results = db.query(ExamResult).filter(ExamResult.exam_id == exam.id).all()
        scores = [r.score for r in results if r.score is not None]
        
        recent_exam_data.append({
            "exam_id": exam.id,
            "exam_name": exam.name,
            "exam_date": exam.exam_date,
            "total_students": len(results),
            "average_score": sum(scores) / len(scores) if scores else 0,
            "graded_count": len(scores)
        })
    
    return {
        "teacher_id": current_teacher.id,
        "teacher_name": current_teacher.name,
        "statistics": {
            "class_count": class_count,
            "student_count": student_count,
            "exam_count": exam_count,
            "graded_papers": graded_count
        },
        "recent_exams": recent_exam_data
    }

@router.get("/export/exam/{exam_id}/excel")
def export_exam_results_excel(
    exam_id: int,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Export exam results to Excel format"""
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.teacher_id == current_teacher.id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Exam not found")
    
    # Get all results with student information
    results = db.query(ExamResult, Student).join(
        Student, ExamResult.student_id == Student.id
    ).filter(ExamResult.exam_id == exam_id).all()
    
    # Create DataFrame
    data = []
    for result, student in results:
        row = {
            "student_code": student.student_code,
            "student_name": student.name,
            "score": result.score,
            "confidence": result.confidence,
            "grading_date": result.grading_date
        }
        
        # Add individual answers
        if result.answers:
            for question, answer in result.answers.items():
                row[f"Q{question}"] = answer
        
        data.append(row)
    
    df = pd.DataFrame(data)
    
    # Export to Excel (in real implementation, save to file and return URL)
    excel_filename = f"exam_{exam_id}_results.xlsx"
    excel_path = f"data/exports/{excel_filename}"
    
    df.to_excel(excel_path, index=False)
    
    return {
        "message": "Excel file generated successfully",
        "download_url": f"/exports/{excel_filename}",
        "filename": excel_filename
    }