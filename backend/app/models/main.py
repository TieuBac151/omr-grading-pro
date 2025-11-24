from sqlalchemy import Column, String, Integer, Float, Boolean, JSON, Text, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

# Association table for many-to-many relationship
exam_class_association = Table(
    'exam_class_association',
    Base.metadata,
    Column('exam_id', Integer, ForeignKey('exams.id')),
    Column('class_id', Integer, ForeignKey('classes.id'))
)

class School(Base):
    __tablename__ = "schools"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    address = Column(Text)
    phone = Column(String)
    email = Column(String)
    website = Column(String)
    
    # Relationships
    teachers = relationship("Teacher", back_populates="school")
    classes = relationship("Class", back_populates="school")

class Subject(Base):
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    code = Column(String)
    description = Column(Text)
    
    # Relationships
    classes = relationship("Class", back_populates="subject")
    exams = relationship("Exam", back_populates="subject")

class Teacher(Base):
    __tablename__ = "teachers"
    
    id = Column(Integer, primary_key=True, index=True)
    teacher_uid = Column(String, unique=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    school_id = Column(Integer, ForeignKey("schools.id"))
    
    # Relationships
    school = relationship("School", back_populates="teachers")
    classes = relationship("Class", back_populates="teacher")
    templates = relationship("ExamTemplate", back_populates="teacher")
    exams = relationship("Exam", back_populates="teacher")

class Class(Base):
    __tablename__ = "classes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    grade = Column(String)
    academic_year = Column(String)
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    school_id = Column(Integer, ForeignKey("schools.id"))
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    
    # Relationships
    teacher = relationship("Teacher", back_populates="classes")
    school = relationship("School", back_populates="classes")
    subject = relationship("Subject", back_populates="classes")
    students = relationship("Student", back_populates="class_")
    exams = relationship("Exam", secondary=exam_class_association, back_populates="classes")

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_uid = Column(String, unique=True, index=True)
    name = Column(String)
    student_code = Column(String)
    email = Column(String, nullable=True)
    class_id = Column(Integer, ForeignKey("classes.id"))
    
    # Relationships
    class_ = relationship("Class", back_populates="students")
    exam_results = relationship("ExamResult", back_populates="student")
    personalizations = relationship("Personalization", back_populates="student")

class ExamTemplate(Base):
    __tablename__ = "exam_templates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    template_uid = Column(String, unique=True, index=True)
    config = Column(JSON)  # Template configuration
    version = Column(Integer, default=1)
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    is_public = Column(Boolean, default=False)
    is_standard = Column(Boolean, default=False)  # Standard template (20/40/50 questions)
    
    # Relationships
    teacher = relationship("Teacher", back_populates="templates")
    exams = relationship("Exam", back_populates="template")

class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True, index=True)
    exam_uid = Column(String, unique=True, index=True)
    name = Column(String)
    description = Column(Text, nullable=True)
    template_id = Column(Integer, ForeignKey("exam_templates.id"))
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    answer_key = Column(JSON)  # Correct answers
    shuffle_config = Column(JSON)  # For multiple versions
    max_score = Column(Float)
    passing_score = Column(Float, default=5.0)
    exam_date = Column(DateTime, default=func.now())
    duration_minutes = Column(Integer, default=60)
    
    # Relationships
    template = relationship("ExamTemplate", back_populates="exams")
    subject = relationship("Subject", back_populates="exams")
    teacher = relationship("Teacher", back_populates="exams")
    classes = relationship("Class", secondary=exam_class_association, back_populates="exams")
    results = relationship("ExamResult", back_populates="exam")
    versions = relationship("ExamVersion", back_populates="exam")
    personalizations = relationship("Personalization", back_populates="exam")

class ExamVersion(Base):
    __tablename__ = "exam_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    version_code = Column(String)  # e.g., "A", "B", "C"
    shuffle_map = Column(JSON)  # Mapping from original to shuffled
    answer_key = Column(JSON)  # Answer key for this version
    
    # Relationships
    exam = relationship("Exam", back_populates="versions")

class ExamResult(Base):
    __tablename__ = "exam_results"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_id = Column(Integer, ForeignKey("exams.id"))
    answers = Column(JSON)  # Student's answers
    score = Column(Float)
    confidence = Column(Float)  # OMR confidence level
    processed_image_path = Column(String)
    grading_date = Column(DateTime, default=func.now())
    is_manual_review = Column(Boolean, default=False)
    manual_score = Column(Float, nullable=True)
    
    # Relationships
    student = relationship("Student", back_populates="exam_results")
    exam = relationship("Exam", back_populates="results")

class Personalization(Base):
    __tablename__ = "personalizations"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_id = Column(Integer, ForeignKey("exams.id"))
    qr_code_data = Column(String)  # Data encoded in QR
    bubble_id = Column(String)  # Bubble ID for identification
    metadata = Column(JSON)  # Additional metadata
    template_data = Column(JSON)  # Personalized template data
    
    # Relationships
    student = relationship("Student", back_populates="personalizations")
    exam = relationship("Exam", back_populates="personalizations")

class AnswerKey(Base):
    __tablename__ = "answer_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    version_code = Column(String)  # For multiple versions
    answers = Column(JSON)  # {1: "A", 2: "B", ...}
    created_by = Column(Integer, ForeignKey("teachers.id"))
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    exam = relationship("Exam")
    teacher = relationship("Teacher")

class GradingQueue(Base):
    __tablename__ = "grading_queue"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String, unique=True, index=True)
    file_path = Column(String)
    file_type = Column(String)  # 'image', 'pdf', 'mobile'
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    status = Column(String, default='pending')  # pending, processing, completed, failed
    progress = Column(Integer, default=0)  # 0-100
    result_data = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    teacher = relationship("Teacher")

class SystemSettings(Base):
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    setting_key = Column(String)
    setting_value = Column(JSON)
    
    # Relationships
    teacher = relationship("Teacher")