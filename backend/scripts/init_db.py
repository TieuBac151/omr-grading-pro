import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine
from app.models.main import Base, Teacher, School, Subject, ExamTemplate
from app.core.auth import get_password_hash

def init_database():
    """Initialize database with default data"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create default school
        school = db.query(School).filter(School.name == "Default School").first()
        if not school:
            school = School(
                name="Default School",
                address="123 Education Street",
                phone="+84-123-456-789",
                email="contact@school.edu.vn",
                website="www.school.edu.vn"
            )
            db.add(school)
            db.commit()
            db.refresh(school)
            print("✓ Created default school")
        
        # Create default subjects
        subjects_data = [
            {"name": "Toán", "code": "MATH"},
            {"name": "Vật Lý", "code": "PHYS"},
            {"name": "Hóa Học", "code": "CHEM"},
            {"name": "Ngữ Văn", "code": "LIT"},
            {"name": "Lịch Sử", "code": "HIST"},
            {"name": "Địa Lý", "code": "GEO"},
            {"name": "Tiếng Anh", "code": "ENG"},
        ]
        
        for subject_data in subjects_data:
            subject = db.query(Subject).filter(Subject.code == subject_data["code"]).first()
            if not subject:
                subject = Subject(**subject_data)
                db.add(subject)
                print(f"✓ Created subject: {subject_data['name']}")
        
        db.commit()
        
        # Create default teacher
        teacher = db.query(Teacher).filter(Teacher.email == "admin@school.edu.vn").first()
        if not teacher:
            teacher = Teacher(
                teacher_uid="admin_001",
                name="Admin Teacher",
                email="admin@school.edu.vn",
                hashed_password=get_password_hash("admin123"),
                school_id=school.id
            )
            db.add(teacher)
            db.commit()
            db.refresh(teacher)
            print("✓ Created default teacher (admin@school.edu.vn / admin123)")
        
        # Create standard templates
        standard_templates = [
            {
                "name": "Standard Template - 20 Questions",
                "template_uid": "std_20",
                "config": generate_standard_config(20),
                "is_standard": True,
                "teacher_id": teacher.id
            },
            {
                "name": "Standard Template - 40 Questions", 
                "template_uid": "std_40",
                "config": generate_standard_config(40),
                "is_standard": True,
                "teacher_id": teacher.id
            },
            {
                "name": "Standard Template - 50 Questions",
                "template_uid": "std_50", 
                "config": generate_standard_config(50),
                "is_standard": True,
                "teacher_id": teacher.id
            },
            {
                "name": "Standard Template - 60 Questions",
                "template_uid": "std_60",
                "config": generate_standard_config(60),
                "is_standard": True, 
                "teacher_id": teacher.id
            },
            {
                "name": "Standard Template - 100 Questions",
                "template_uid": "std_100",
                "config": generate_standard_config(100),
                "is_standard": True,
                "teacher_id": teacher.id
            }
        ]
        
        for template_data in standard_templates:
            template = db.query(ExamTemplate).filter(ExamTemplate.template_uid == template_data["template_uid"]).first()
            if not template:
                template = ExamTemplate(**template_data)
                db.add(template)
                print(f"✓ Created standard template: {template_data['name']}")
        
        db.commit()
        print("✓ Database initialization completed successfully!")
        
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        db.rollback()
    finally:
        db.close()

def generate_standard_config(question_count: int) -> dict:
    """Generate standard template configuration"""
    bubbles = []
    
    for i in range(1, question_count + 1):
        for j, choice in enumerate(['A', 'B', 'C', 'D']):
            bubbles.append({
                'question': i,
                'choice': choice,
                'bbox': [50 + j * 60, 100 + i * 25, 20, 20]
            })
    
    return {
        'width': 800,
        'height': 100 + (question_count + 2) * 25,
        'bubbles': bubbles,
        'fiducial_markers': [
            [50, 50], [750, 50], [750, 100 + (question_count + 1) * 25], [50, 100 + (question_count + 1) * 25]
        ],
        'metadata': {
            'question_count': question_count,
            'choices_per_question': 4,
            'template_type': 'standard'
        }
    }

if __name__ == "__main__":
    init_database()