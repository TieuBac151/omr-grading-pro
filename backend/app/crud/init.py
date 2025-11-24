from .teacher_crud import (
    get_teacher, get_teacher_by_email, get_teacher_by_uid,
    get_teachers, create_teacher, update_teacher, delete_teacher
)
from .student_crud import (
    get_student, get_student_by_uid, get_students_by_class,
    get_all_students, create_student, create_students_bulk,
    update_student, delete_student
)
from .class_crud import (
    get_class, get_classes_by_teacher, get_all_classes,
    create_class, update_class, delete_class
)
from .exam_crud import (
    get_exam, get_exam_by_uid, get_exams_by_teacher,
    create_exam, update_exam, delete_exam
)
from .template_crud import (
    get_template, get_template_by_uid, get_templates_by_teacher,
    create_template, update_template, delete_template
)

__all__ = [
    # Teacher CRUD
    "get_teacher", "get_teacher_by_email", "get_teacher_by_uid",
    "get_teachers", "create_teacher", "update_teacher", "delete_teacher",
    
    # Student CRUD  
    "get_student", "get_student_by_uid", "get_students_by_class",
    "get_all_students", "create_student", "create_students_bulk",
    "update_student", "delete_student",
    
    # Class CRUD
    "get_class", "get_classes_by_teacher", "get_all_classes",
    "create_class", "update_class", "delete_class",
    
    # Exam CRUD
    "get_exam", "get_exam_by_uid", "get_exams_by_teacher",
    "create_exam", "update_exam", "delete_exam",
    
    # Template CRUD
    "get_template", "get_template_by_uid", "get_templates_by_teacher", 
    "create_template", "update_template", "delete_template"
]