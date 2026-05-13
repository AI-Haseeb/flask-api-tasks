#Beginner Level Task Lab Manuals
# Step 1: Import Everything We Need
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
 
# Create the FastAPI app
app = FastAPI(
    title="Student Management API",
    description="A fully-typed REST API to manage students",
    version="1.0.0"
)

# Pydantic model for creating a new student
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="Full name")
    phone_number: str = Field(None,  description="Student phone number")
    course: str = Field(..., min_length=2, max_length=100, description="Student's course")
    email: str = Field(..., description="Student email address")
    grade: Optional[float] = Field(None, ge=0.0, le=100.0, description="Grade out of 100")

    # Custom validator to ensure email ends with @gmail.com or @yahoo.com
    @field_validator('email')
    def validate_email(cls, value):
        if not (value.endswith("@gmail.com") or value.endswith("@yahoo.com")):
            raise ValueError("Email must end with @gmail.com or @yahoo.com")
        return value


# Pydantic model for updating a student (all fields optional)
class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    phone_number: Optional[str] = None
    course: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = None
    grade: Optional[float] = Field(None, ge=0.0, le=100.0)

# Full student model (includes the ID)
class Student(BaseModel):
    id: int
    name: str
    phone_number: str
    course: str
    email: str
    grade: Optional[float] = Field(None, ge=0.0, le=100.0)

# In-memory "database" — a simple dictionary
students_db: dict = {}
student_id_counter: int = 1  # Auto-incrementing ID



@app.get("/students/count", response_model=int, tags=["Students"])
def get_student_count():
    """
    📊 Retrieve the total count of students.
    """
    return len(students_db)


@app.post("/students", response_model=Student, status_code=201, tags=["Students"])
def create_student(student: StudentCreate):
    """
    ➕ Create a NEW student record.
    Returns the created student with their assigned ID.
    """
    global student_id_counter
 
    # Build the student object with the new ID
    new_student = Student(
        id=student_id_counter,
        **student.dict()   # Unpack all fields from the request body
    )
 
    # Save to our "database"
    students_db[student_id_counter] = new_student
    student_id_counter += 1
 
    return new_student

@app.get("/students/search", response_model=List[Student], tags=["Students"])
def search_students(course: str):
    # filter students_db by course
    results = [student for student in students_db.values() if student.course == course]
    return results

# To fix the issue where FastAPI treats "search" as an ID, we need to declare the more specific route (GET /students/search) before the more general route (GET /students/{student_id}). This way, FastAPI will correctly match the "search" route before trying to match it as an ID.


@app.post("/students/bulk", response_model=List[Student], status_code=201, tags=["Students"])
def create_students_bulk(students: List[StudentCreate]):
    global student_id_counter
    created_students = []
 
    for student in students:
        new_student = Student(
            id=student_id_counter,
            **student.dict()
        )
        students_db[student_id_counter] = new_student
        created_students.append(new_student)
        student_id_counter += 1
 
    return created_students


@app.get("/students/stats", response_model=dict, tags=["Students"])
def get_students_stats():
    total_students = len(students_db)
    grades = [student.grade for student in students_db.values() if student.grade is not None]
    
    if not grades:
        avg_grade = None
        highest_grade = None
        lowest_grade = None
    else:
        avg_grade = sum(grades) / len(grades)
        highest_grade = max(grades)
        lowest_grade = min(grades)
    
    courses = list(set(student.course for student in students_db.values()))
    
    return {
        "total_students": total_students,
        "average_grade": avg_grade,
        "highest_grade": highest_grade,
        "lowest_grade": lowest_grade,
        "courses": courses
    }