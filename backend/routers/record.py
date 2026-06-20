from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import LearningRecord
from schemas import ResponseModel, LearningRecordCreate, LearningRecordResponse
from services.profile_service import ProfileService

router = APIRouter()

@router.get("/{student_id}", response_model=ResponseModel, summary="获取学习记录列表")
async def get_records(
    student_id: int,
    record_type: str = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    获取学生的学习记录列表
    
    **入参：**
    - student_id: 学生ID
    - record_type: 记录类型筛选（可选）
    - page: 页码（默认1）
    - size: 每页数量（默认10）
    
    **出参：**
    - list: 学习记录列表
    - total: 总数
    - page: 当前页码
    - size: 每页数量
    """
    query = db.query(LearningRecord).filter(LearningRecord.student_id == student_id)
    
    if record_type:
        query = query.filter(LearningRecord.record_type == record_type)
    
    total = query.count()
    records = query.order_by(LearningRecord.created_at.desc()).offset((page - 1) * size).limit(size).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "list": [LearningRecordResponse.model_validate(r) for r in records],
            "total": total,
            "page": page,
            "size": size
        }
    )

@router.post("/", response_model=ResponseModel, summary="创建学习记录（自动更新画像）")
async def create_record(
    record: LearningRecordCreate,
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    创建学习记录，并自动更新学生画像
    
    **接口说明：**
    - 创建学习记录后，自动分析并更新学生画像
    - 根据分数评估知识水平
    - 完成课程后添加到擅长领域
    
    **入参：**
    - student_id: 学生ID
    - record: 学习记录数据
      - resource_id: 资源ID（可选）
      - resource_title: 资源标题（可选）
      - record_type: 记录类型（必填）
      - duration: 学习时长（可选）
      - progress: 进度（可选，默认0）
      - score: 分数（可选）
      - notes: 备注（可选）
    
    **出参：**
    - record: 创建的学习记录
    - profile_updated: 画像是否已更新
    """
    new_record = LearningRecord(
        student_id=student_id,
        resource_id=record.resource_id,
        resource_title=record.resource_title,
        record_type=record.record_type,
        duration=record.duration,
        progress=record.progress,
        score=record.score,
        notes=record.notes
    )
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    profile_updated = False
    if record.score is not None or (record.progress is not None and record.progress >= 100):
        ProfileService.update_profile_from_learning(db, student_id, new_record)
        profile_updated = True
    
    return ResponseModel(
        code=200,
        msg="创建成功",
        data={
            "record": LearningRecordResponse.model_validate(new_record),
            "profile_updated": profile_updated
        }
    )

@router.get("/{student_id}/stats", response_model=ResponseModel, summary="获取学习统计")
async def get_student_stats(student_id: int, db: Session = Depends(get_db)):
    """
    获取学生的学习统计数据
    
    **入参：**
    - student_id: 学生ID
    
    **出参：**
    - total_duration: 总学习时长（秒）
    - total_records: 记录总数
    - completed_courses: 完成课程数
    """
    records = db.query(LearningRecord).filter(LearningRecord.student_id == student_id).all()
    
    total_duration = sum(r.duration or 0 for r in records)
    total_records = len(records)
    completed_courses = sum(1 for r in records if r.progress >= 100)
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "total_duration": total_duration,
            "total_records": total_records,
            "completed_courses": completed_courses
        }
    )