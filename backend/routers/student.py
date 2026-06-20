from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from database import get_db
from models import Student, LearningProfile
from schemas import (
    ResponseModel,
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    LearningProfileCreate
)

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return pwd_context.verify(password, hashed_password)

@router.post("/register", response_model=ResponseModel)
async def register_student(student: StudentCreate, db: Session = Depends(get_db)):
    db_student = db.query(Student).filter(Student.username == student.username).first()
    if db_student:
        return ResponseModel(code=400, msg="用户名已存在")
    
    db_student = db.query(Student).filter(Student.email == student.email).first()
    if db_student:
        return ResponseModel(code=400, msg="邮箱已注册")
    
    hashed_password = hash_password(student.password)
    new_student = Student(
        username=student.username,
        email=student.email,
        password_hash=hashed_password,
        nickname=student.nickname or student.username
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    
    default_profile = LearningProfile(student_id=new_student.id)
    db.add(default_profile)
    db.commit()
    
    return ResponseModel(
        code=200, 
        msg="注册成功",
        data=StudentResponse.from_orm(new_student)
    )

@router.post("/login", response_model=ResponseModel)
async def login_student(username: str, password: str, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.username == username).first()
    if not student or not verify_password(password, student.password_hash):
        return ResponseModel(code=401, msg="用户名或密码错误")
    
    return ResponseModel(
        code=200,
        msg="登录成功",
        data=StudentResponse.from_orm(student)
    )

@router.get("/{student_id}", response_model=ResponseModel)
async def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        return ResponseModel(code=404, msg="学生不存在")
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data=StudentResponse.from_orm(student)
    )

@router.put("/{student_id}", response_model=ResponseModel)
async def update_student(
    student_id: int,
    student_update: StudentUpdate,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        return ResponseModel(code=404, msg="学生不存在")
    
    if student_update.nickname is not None:
        student.nickname = student_update.nickname
    if student_update.avatar is not None:
        student.avatar = student_update.avatar
    
    db.commit()
    db.refresh(student)
    
    return ResponseModel(
        code=200,
        msg="更新成功",
        data=StudentResponse.from_orm(student)
    )

@router.delete("/{student_id}", response_model=ResponseModel)
async def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        return ResponseModel(code=404, msg="学生不存在")
    
    db.delete(student)
    db.commit()
    
    return ResponseModel(code=200, msg="删除成功")