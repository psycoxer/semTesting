from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Column, Integer, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5500"] if you want to restrict
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Models
class StudentDB(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    certificates = relationship("CertificateDB", back_populates="student", cascade="all, delete")


class CertificateDB(Base):
    __tablename__ = "certificates"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    title = Column(String)
    issuer = Column(String)
    student = relationship("StudentDB", back_populates="certificates")


Base.metadata.create_all(bind=engine)


# Schemas
class Student(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class Certificate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    student_id: int
    title: str
    issuer: str


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---- STUDENT CRUD ----
@app.post("/students", response_model=Student)
def create_student(student: Student, db: Session = Depends(get_db)):
    if db.query(StudentDB).filter(StudentDB.id == student.id).first():
        raise HTTPException(status_code=400, detail="Student already exists")
    db_student = StudentDB(id=student.id, name=student.name)
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, updated: Student, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    student.name = updated.name
    db.commit()
    db.refresh(student)
    return student


@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete(student)
    db.commit()
    return {"detail": "Student deleted"}


# ---- CERTIFICATE CRUD ----
@app.post("/certificates", response_model=Certificate)
def create_certificate(cert: Certificate, db: Session = Depends(get_db)):
    if db.query(CertificateDB).filter(CertificateDB.id == cert.id).first():
        raise HTTPException(status_code=400, detail="Certificate already exists")
    student = db.query(StudentDB).filter(StudentDB.id == cert.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    db_cert = CertificateDB(**cert.model_dump())
    db.add(db_cert)
    db.commit()
    db.refresh(db_cert)
    return db_cert


@app.get("/certificates/{cert_id}", response_model=Certificate)
def get_certificate(cert_id: int, db: Session = Depends(get_db)):
    cert = db.query(CertificateDB).filter(CertificateDB.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return cert


@app.put("/certificates/{cert_id}", response_model=Certificate)
def update_certificate(cert_id: int, updated: Certificate, db: Session = Depends(get_db)):
    cert = db.query(CertificateDB).filter(CertificateDB.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    cert.title = updated.title
    cert.issuer = updated.issuer
    db.commit()
    db.refresh(cert)
    return cert


@app.delete("/certificates/{cert_id}")
def delete_certificate(cert_id: int, db: Session = Depends(get_db)):
    cert = db.query(CertificateDB).filter(CertificateDB.id == cert_id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    db.delete(cert)
    db.commit()
    return {"detail": "Certificate deleted"}
