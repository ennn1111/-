from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import LearningResource
from schemas import ResponseModel, LearningResourceCreate, LearningResourceResponse

router = APIRouter()

@router.get("/", response_model=ResponseModel)
async def get_resources(
    type: str = None,
    category: str = None,
    keyword: str = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(LearningResource).filter(LearningResource.is_active == 1)
    
    if type:
        query = query.filter(LearningResource.type == type)
    if category:
        query = query.filter(LearningResource.category == category)
    if keyword:
        query = query.filter(
            (LearningResource.title.contains(keyword)) |
            (LearningResource.description.contains(keyword))
        )
    
    total = query.count()
    resources = query.offset((page - 1) * size).limit(size).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "list": [LearningResourceResponse.model_validate(r) for r in resources],
            "total": total,
            "page": page,
            "size": size
        }
    )

@router.get("/{resource_id}", response_model=ResponseModel)
async def get_resource(resource_id: int, db: Session = Depends(get_db)):
    resource = db.query(LearningResource).filter(
        LearningResource.id == resource_id,
        LearningResource.is_active == 1
    ).first()
    if not resource:
        return ResponseModel(code=404, msg="资源不存在")
    
    resource.views += 1
    db.commit()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data=LearningResourceResponse.model_validate(resource)
    )

@router.post("/", response_model=ResponseModel)
async def create_resource(
    resource: LearningResourceCreate,
    db: Session = Depends(get_db)
):
    new_resource = LearningResource(
        title=resource.title,
        description=resource.description,
        type=resource.type,
        category=resource.category,
        tags=resource.tags,
        url=resource.url,
        file_path=resource.file_path,
        duration=resource.duration,
        difficulty=resource.difficulty,
        author=resource.author
    )
    
    db.add(new_resource)
    db.commit()
    db.refresh(new_resource)
    
    return ResponseModel(
        code=200,
        msg="创建成功",
        data=LearningResourceResponse.model_validate(new_resource)
    )

@router.put("/{resource_id}", response_model=ResponseModel)
async def update_resource(
    resource_id: int,
    resource_update: LearningResourceCreate,
    db: Session = Depends(get_db)
):
    resource = db.query(LearningResource).filter(LearningResource.id == resource_id).first()
    if not resource:
        return ResponseModel(code=404, msg="资源不存在")
    
    if resource_update.title is not None:
        resource.title = resource_update.title
    if resource_update.description is not None:
        resource.description = resource_update.description
    if resource_update.type is not None:
        resource.type = resource_update.type
    if resource_update.category is not None:
        resource.category = resource_update.category
    if resource_update.tags is not None:
        resource.tags = resource_update.tags
    if resource_update.url is not None:
        resource.url = resource_update.url
    if resource_update.file_path is not None:
        resource.file_path = resource_update.file_path
    if resource_update.duration is not None:
        resource.duration = resource_update.duration
    if resource_update.difficulty is not None:
        resource.difficulty = resource_update.difficulty
    if resource_update.author is not None:
        resource.author = resource_update.author
    
    db.commit()
    db.refresh(resource)
    
    return ResponseModel(
        code=200,
        msg="更新成功",
        data=LearningResourceResponse.model_validate(resource)
    )

@router.delete("/{resource_id}", response_model=ResponseModel)
async def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    resource = db.query(LearningResource).filter(LearningResource.id == resource_id).first()
    if not resource:
        return ResponseModel(code=404, msg="资源不存在")
    
    resource.is_active = 0
    db.commit()
    
    return ResponseModel(code=200, msg="删除成功")