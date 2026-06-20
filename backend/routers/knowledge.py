from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import KnowledgeBase
from schemas import ResponseModel, KnowledgeBaseCreate, KnowledgeBaseResponse

router = APIRouter()

@router.get("/", response_model=ResponseModel)
async def get_knowledge(
    category: str = None,
    keyword: str = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(KnowledgeBase).filter(KnowledgeBase.is_active == 1)
    
    if category:
        query = query.filter(KnowledgeBase.category == category)
    if keyword:
        query = query.filter(
            (KnowledgeBase.title.contains(keyword)) |
            (KnowledgeBase.content.contains(keyword))
        )
    
    total = query.count()
    knowledge = query.offset((page - 1) * size).limit(size).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "list": [KnowledgeBaseResponse.model_validate(k) for k in knowledge],
            "total": total,
            "page": page,
            "size": size
        }
    )

@router.get("/{knowledge_id}", response_model=ResponseModel)
async def get_knowledge_by_id(knowledge_id: int, db: Session = Depends(get_db)):
    knowledge = db.query(KnowledgeBase).filter(
        KnowledgeBase.id == knowledge_id,
        KnowledgeBase.is_active == 1
    ).first()
    if not knowledge:
        return ResponseModel(code=404, msg="知识不存在")
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data=KnowledgeBaseResponse.model_validate(knowledge)
    )

@router.post("/", response_model=ResponseModel)
async def create_knowledge(
    knowledge: KnowledgeBaseCreate,
    db: Session = Depends(get_db)
):
    new_knowledge = KnowledgeBase(
        title=knowledge.title,
        content=knowledge.content,
        summary=knowledge.summary,
        tags=knowledge.tags,
        category=knowledge.category,
        source=knowledge.source,
        embedding=knowledge.embedding
    )
    
    db.add(new_knowledge)
    db.commit()
    db.refresh(new_knowledge)
    
    return ResponseModel(
        code=200,
        msg="创建成功",
        data=KnowledgeBaseResponse.model_validate(new_knowledge)
    )

@router.put("/{knowledge_id}", response_model=ResponseModel)
async def update_knowledge(
    knowledge_id: int,
    knowledge_update: KnowledgeBaseCreate,
    db: Session = Depends(get_db)
):
    knowledge = db.query(KnowledgeBase).filter(KnowledgeBase.id == knowledge_id).first()
    if not knowledge:
        return ResponseModel(code=404, msg="知识不存在")
    
    if knowledge_update.title is not None:
        knowledge.title = knowledge_update.title
    if knowledge_update.content is not None:
        knowledge.content = knowledge_update.content
    if knowledge_update.summary is not None:
        knowledge.summary = knowledge_update.summary
    if knowledge_update.tags is not None:
        knowledge.tags = knowledge_update.tags
    if knowledge_update.category is not None:
        knowledge.category = knowledge_update.category
    if knowledge_update.source is not None:
        knowledge.source = knowledge_update.source
    if knowledge_update.embedding is not None:
        knowledge.embedding = knowledge_update.embedding
    
    db.commit()
    db.refresh(knowledge)
    
    return ResponseModel(
        code=200,
        msg="更新成功",
        data=KnowledgeBaseResponse.model_validate(knowledge)
    )

@router.delete("/{knowledge_id}", response_model=ResponseModel)
async def delete_knowledge(knowledge_id: int, db: Session = Depends(get_db)):
    knowledge = db.query(KnowledgeBase).filter(KnowledgeBase.id == knowledge_id).first()
    if not knowledge:
        return ResponseModel(code=404, msg="知识不存在")
    
    knowledge.is_active = 0
    db.commit()
    
    return ResponseModel(code=200, msg="删除成功")

@router.post("/batch", response_model=ResponseModel)
async def batch_create_knowledge(
    knowledge_list: list[KnowledgeBaseCreate],
    db: Session = Depends(get_db)
):
    new_knowledge_list = []
    for knowledge in knowledge_list:
        new_knowledge = KnowledgeBase(
            title=knowledge.title,
            content=knowledge.content,
            summary=knowledge.summary,
            tags=knowledge.tags,
            category=knowledge.category,
            source=knowledge.source,
            embedding=knowledge.embedding
        )
        db.add(new_knowledge)
        new_knowledge_list.append(new_knowledge)
    
    db.commit()
    
    return ResponseModel(
        code=200,
        msg="批量创建成功",
        data={"count": len(new_knowledge_list)}
    )