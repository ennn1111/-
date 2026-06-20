from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import (
    LearningPath, 
    LearningPathNode, 
    LearningProgress, 
    LearningProfile, 
    LearningResource,
    ResourceRecommendation,
    LearningRecord
)
from schemas import (
    ResponseModel,
    LearningPathCreate,
    LearningPathResponse,
    LearningPathNodeResponse,
    LearningProgressCreate,
    LearningProgressResponse,
    ResourceRecommendationResponse,
    RecommendationFeedbackRequest,
    LearningBehaviorRequest,
    PathPlanningRequest
)
from datetime import datetime
from typing import List

router = APIRouter()

def calculate_path_progress(db: Session, student_id: int, path_id: int) -> float:
    nodes = db.query(LearningPathNode).filter(LearningPathNode.path_id == path_id).count()
    if nodes == 0:
        return 0.0
    
    completed_nodes = db.query(LearningProgress)\
        .filter(LearningProgress.student_id == student_id,
                LearningProgress.path_id == path_id,
                LearningProgress.status == "completed")\
        .count()
    
    return round((completed_nodes / nodes) * 100, 2)

def get_node_progress(db: Session, student_id: int, node_id: int):
    progress = db.query(LearningProgress)\
        .filter(LearningProgress.student_id == student_id,
                LearningProgress.node_id == node_id)\
        .first()
    
    if progress:
        return {"status": progress.status, "progress": progress.progress}
    return {"status": "not_started", "progress": 0.0}

@router.post("/plan", response_model=ResponseModel)
async def create_learning_path(
    request: PathPlanningRequest,
    db: Session = Depends(get_db)
):
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == request.student_id
    ).first()
    
    if not profile:
        return ResponseModel(code=404, msg="学生画像不存在", data={})
    
    profile_data = {
        "knowledge_level": profile.knowledge_level or "beginner",
        "weaknesses": profile.weaknesses or [],
        "strengths": profile.strengths or [],
        "learning_goals": profile.learning_goals or [],
        "learning_pace": profile.learning_pace or "normal",
        "difficulty_level": profile.difficulty_level or "medium"
    }
    
    topics = request.topics or profile_data["learning_goals"] or ["机器学习"]
    
    path_name = f"{topics[0]}学习路径" if topics else "个性化学习路径"
    
    new_path = LearningPath(
        student_id=request.student_id,
        name=path_name,
        description=f"基于您的学习画像为您定制的{path_name}，包含{len(topics)}个学习主题",
        status="active"
    )
    db.add(new_path)
    db.commit()
    db.refresh(new_path)
    
    path_nodes = []
    node_order = 1
    
    knowledge_level_map = {"beginner": 1, "intermediate": 2, "advanced": 3}
    current_level = knowledge_level_map.get(profile_data["knowledge_level"], 1)
    
    for topic in topics[:3]:
        stages = [
            {"title": f"{topic}基础概念", "difficulty": "easy", "estimated_time": 120},
            {"title": f"{topic}核心原理", "difficulty": "medium", "estimated_time": 180},
            {"title": f"{topic}实践应用", "difficulty": "medium", "estimated_time": 240},
            {"title": f"{topic}进阶拓展", "difficulty": "hard", "estimated_time": 300}
        ]
        
        for stage in stages:
            if knowledge_level_map.get(stage["difficulty"], 1) >= current_level:
                resources = db.query(LearningResource)\
                    .filter(LearningResource.type.in_(["document", "code", "exercise"]),
                            LearningResource.difficulty == stage["difficulty"])\
                    .order_by(LearningResource.id)\
                    .limit(3)\
                    .all()
                
                resource_id = resources[0].id if resources else None
                resource_type = resources[0].type if resources else "document"
                
                node = LearningPathNode(
                    path_id=new_path.id,
                    node_order=node_order,
                    title=stage["title"],
                    description=f"学习{stage['title']}，预计用时{stage['estimated_time']}分钟",
                    resource_id=resource_id,
                    resource_type=resource_type,
                    difficulty=stage["difficulty"],
                    estimated_time=stage["estimated_time"],
                    status="pending",
                    prerequisites=[f"{topic}基础概念" if node_order > 1 else None],
                    learning_objectives=[
                        f"理解{stage['title']}的核心概念",
                        f"掌握{stage['title']}的关键技能",
                        f"能够独立完成{stage['title']}相关练习"
                    ]
                )
                path_nodes.append(node)
                node_order += 1
    
    db.add_all(path_nodes)
    db.commit()
    
    await update_recommendations(request.student_id, db)
    
    return ResponseModel(
        code=200,
        msg="学习路径生成成功",
        data={
            "path_id": new_path.id,
            "path_name": new_path.name,
            "total_nodes": len(path_nodes),
            "estimated_duration": sum(n.estimated_time or 0 for n in path_nodes)
        }
    )

@router.get("/student/{student_id}", response_model=ResponseModel)
async def get_student_paths(student_id: int, db: Session = Depends(get_db)):
    paths = db.query(LearningPath)\
        .filter(LearningPath.student_id == student_id,
                LearningPath.status == "active")\
        .order_by(LearningPath.created_at.desc())\
        .all()
    
    result = []
    for path in paths:
        total_nodes = db.query(LearningPathNode)\
            .filter(LearningPathNode.path_id == path.id)\
            .count()
        
        completed_nodes = db.query(LearningProgress)\
            .filter(LearningProgress.student_id == student_id,
                    LearningProgress.path_id == path.id,
                    LearningProgress.status == "completed")\
            .count()
        
        result.append({
            "id": path.id,
            "student_id": path.student_id,
            "name": path.name,
            "description": path.description,
            "status": path.status,
            "progress": round((completed_nodes / total_nodes) * 100, 2) if total_nodes > 0 else 0.0,
            "total_nodes": total_nodes,
            "completed_nodes": completed_nodes,
            "created_at": path.created_at.isoformat(),
            "updated_at": path.updated_at.isoformat() if path.updated_at else path.created_at.isoformat()
        })
    
    return ResponseModel(code=200, msg="查询成功", data={"paths": result})

@router.get("/{path_id}", response_model=ResponseModel)
async def get_path_detail(path_id: int, student_id: int, db: Session = Depends(get_db)):
    path = db.query(LearningPath).filter(LearningPath.id == path_id).first()
    
    if not path:
        return ResponseModel(code=404, msg="学习路径不存在", data={})
    
    nodes = db.query(LearningPathNode)\
        .filter(LearningPathNode.path_id == path_id)\
        .order_by(LearningPathNode.node_order)\
        .all()
    
    node_list = []
    for node in nodes:
        progress_info = get_node_progress(db, student_id, node.id)
        
        resource_info = None
        if node.resource_id:
            resource = db.query(LearningResource).filter(LearningResource.id == node.resource_id).first()
            if resource:
                resource_info = {
                    "id": resource.id,
                    "title": resource.title,
                    "type": resource.type,
                    "difficulty": resource.difficulty
                }
        
        node_list.append({
            "id": node.id,
            "path_id": node.path_id,
            "node_order": node.node_order,
            "title": node.title,
            "description": node.description,
            "resource_id": node.resource_id,
            "resource_type": node.resource_type,
            "resource": resource_info,
            "difficulty": node.difficulty,
            "estimated_time": node.estimated_time,
            "status": node.status,
            "prerequisites": node.prerequisites,
            "learning_objectives": node.learning_objectives,
            "progress_status": progress_info["status"],
            "progress": progress_info["progress"]
        })
    
    total_nodes = len(node_list)
    completed_nodes = sum(1 for n in node_list if n["progress_status"] == "completed")
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "path": {
                "id": path.id,
                "name": path.name,
                "description": path.description,
                "status": path.status,
                "progress": round((completed_nodes / total_nodes) * 100, 2) if total_nodes > 0 else 0.0,
                "total_nodes": total_nodes,
                "completed_nodes": completed_nodes,
                "created_at": path.created_at.isoformat(),
                "updated_at": path.updated_at.isoformat() if path.updated_at else path.created_at.isoformat()
            },
            "nodes": node_list
        }
    )

@router.put("/{path_id}/node/{node_id}/progress", response_model=ResponseModel)
async def update_node_progress(
    path_id: int,
    node_id: int,
    student_id: int,
    progress_data: LearningProgressCreate,
    db: Session = Depends(get_db)
):
    existing_progress = db.query(LearningProgress)\
        .filter(LearningProgress.student_id == student_id,
                LearningProgress.node_id == node_id)\
        .first()
    
    if existing_progress:
        existing_progress.progress = progress_data.progress or existing_progress.progress
        existing_progress.status = progress_data.status or existing_progress.status
        existing_progress.score = progress_data.score if progress_data.score is not None else existing_progress.score
        existing_progress.time_spent = (progress_data.time_spent or 0) + (existing_progress.time_spent or 0)
        existing_progress.last_accessed_at = datetime.now()
        
        if progress_data.status == "completed":
            existing_progress.completed_at = datetime.now()
        
        db.commit()
        db.refresh(existing_progress)
    else:
        new_progress = LearningProgress(
            student_id=student_id,
            path_id=path_id,
            node_id=node_id,
            resource_id=progress_data.resource_id,
            progress=progress_data.progress or 0.0,
            status=progress_data.status or "not_started",
            score=progress_data.score,
            time_spent=progress_data.time_spent or 0,
            last_accessed_at=datetime.now()
        )
        db.add(new_progress)
        db.commit()
        db.refresh(new_progress)
        existing_progress = new_progress
    
    await update_profile_from_progress(student_id, node_id, progress_data, db)
    
    return ResponseModel(
        code=200,
        msg="进度更新成功",
        data={
            "id": existing_progress.id,
            "progress": existing_progress.progress,
            "status": existing_progress.status,
            "time_spent": existing_progress.time_spent
        }
    )

async def update_profile_from_progress(student_id: int, node_id: int, progress_data: LearningProgressCreate, db: Session):
    profile = db.query(LearningProfile).filter(LearningProfile.student_id == student_id).first()
    
    if not profile:
        return
    
    if progress_data.status == "completed":
        node = db.query(LearningPathNode).filter(LearningPathNode.id == node_id).first()
        if node:
            weaknesses = profile.weaknesses or []
            if node.title in weaknesses:
                weaknesses.remove(node.title)
                profile.weaknesses = weaknesses
            
            strengths = profile.strengths or []
            if node.title not in strengths:
                strengths.append(node.title)
                profile.strengths = strengths
            
            if progress_data.score and progress_data.score >= 80:
                current_level = profile.knowledge_level
                level_order = ["beginner", "intermediate", "advanced"]
                current_idx = level_order.index(current_level) if current_level in level_order else 0
                if current_idx < len(level_order) - 1:
                    profile.knowledge_level = level_order[current_idx + 1]
            
            profile.last_updated_at = datetime.now()
            db.commit()

@router.post("/behavior", response_model=ResponseModel)
async def record_learning_behavior(
    student_id: int,
    request: LearningBehaviorRequest,
    db: Session = Depends(get_db)
):
    record = LearningRecord(
        student_id=student_id,
        resource_id=request.resource_id,
        record_type=request.behavior_type,
        duration=request.duration,
        progress=request.progress,
        score=request.score
    )
    db.add(record)
    db.commit()
    
    await update_profile_from_behavior(student_id, request, db)
    
    await update_recommendations(student_id, db)
    
    return ResponseModel(code=200, msg="行为记录成功", data={"record_id": record.id})

async def update_profile_from_behavior(student_id: int, request: LearningBehaviorRequest, db: Session):
    profile = db.query(LearningProfile).filter(LearningProfile.student_id == student_id).first()
    
    if not profile:
        return
    
    resource = db.query(LearningResource).filter(LearningResource.id == request.resource_id).first()
    
    if resource:
        interests = profile.interests or []
        if resource.category and resource.category not in interests:
            interests.append(resource.category)
            profile.interests = interests
        
        for tag in resource.tags or []:
            if tag not in interests:
                interests.append(tag)
                profile.interests = interests
    
    profile.last_updated_at = datetime.now()
    db.commit()

@router.get("/recommendations/{student_id}", response_model=ResponseModel)
async def get_recommendations(student_id: int, db: Session = Depends(get_db)):
    recommendations = db.query(ResourceRecommendation)\
        .filter(ResourceRecommendation.student_id == student_id,
                ResourceRecommendation.status == "pending")\
        .order_by(ResourceRecommendation.match_score.desc())\
        .limit(10)\
        .all()
    
    result = []
    for rec in recommendations:
        resource = db.query(LearningResource).filter(LearningResource.id == rec.resource_id).first()
        if resource:
            result.append({
                "id": rec.id,
                "student_id": rec.student_id,
                "resource_id": rec.resource_id,
                "resource_title": resource.title,
                "resource_type": resource.type,
                "resource_description": resource.description,
                "recommendation_type": rec.recommendation_type,
                "match_score": rec.match_score,
                "reason": rec.reason,
                "status": rec.status,
                "viewed": rec.viewed,
                "clicked": rec.clicked,
                "feedback_score": rec.feedback_score,
                "created_at": rec.created_at.isoformat()
            })
    
    return ResponseModel(code=200, msg="查询成功", data={"recommendations": result})

@router.post("/recommendations/{student_id}/refresh", response_model=ResponseModel)
async def refresh_recommendations(student_id: int, db: Session = Depends(get_db)):
    await update_recommendations(student_id, db)
    return await get_recommendations(student_id, db)

async def update_recommendations(student_id: int, db: Session):
    profile = db.query(LearningProfile).filter(LearningProfile.student_id == student_id).first()
    
    if not profile:
        return
    
    profile_data = {
        "weaknesses": profile.weaknesses or [],
        "strengths": profile.strengths or [],
        "interests": profile.interests or [],
        "knowledge_level": profile.knowledge_level or "beginner"
    }
    
    all_resources = db.query(LearningResource).filter(LearningResource.is_active == 1).all()
    
    difficulty_weights = {"beginner": 0.3, "intermediate": 0.5, "advanced": 0.7}
    target_weight = difficulty_weights.get(profile_data["knowledge_level"], 0.5)
    
    existing_recs = db.query(ResourceRecommendation)\
        .filter(ResourceRecommendation.student_id == student_id)\
        .all()
    existing_resource_ids = {rec.resource_id for rec in existing_recs}
    
    recommendations = []
    
    for resource in all_resources:
        if resource.id in existing_resource_ids:
            continue
        
        score = 0.0
        reasons = []
        
        if profile_data["weaknesses"]:
            for weakness in profile_data["weaknesses"]:
                if weakness.lower() in resource.title.lower() or \
                   weakness.lower() in (resource.description or "").lower():
                    score += 0.3
                    reasons.append(f"匹配您的薄弱点: {weakness}")
        
        if profile_data["interests"]:
            for interest in profile_data["interests"]:
                if interest.lower() in resource.title.lower() or \
                   interest.lower() in (resource.description or "").lower():
                    score += 0.2
                    reasons.append(f"匹配您的兴趣: {interest}")
        
        if resource.difficulty:
            resource_weight = difficulty_weights.get(resource.difficulty, 0.5)
            score += abs(target_weight - resource_weight) * 0.3
        
        if resource.tags:
            for tag in resource.tags:
                if tag.lower() in str(profile_data["learning_goals"]).lower():
                    score += 0.1
        
        if score > 0.2:
            recommendations.append({
                "resource": resource,
                "score": score,
                "reason": "; ".join(reasons[:3])
            })
    
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    
    for rec in recommendations[:8]:
        new_rec = ResourceRecommendation(
            student_id=student_id,
            resource_id=rec["resource"].id,
            recommendation_type="personalized",
            match_score=round(rec["score"], 2),
            reason=rec["reason"],
            status="pending"
        )
        db.add(new_rec)
    
    db.commit()

@router.post("/recommendations/feedback", response_model=ResponseModel)
async def submit_recommendation_feedback(
    request: RecommendationFeedbackRequest,
    db: Session = Depends(get_db)
):
    recommendation = db.query(ResourceRecommendation)\
        .filter(ResourceRecommendation.id == request.recommendation_id)\
        .first()
    
    if not recommendation:
        return ResponseModel(code=404, msg="推荐记录不存在", data={})
    
    recommendation.feedback_score = request.feedback_score
    recommendation.status = "completed" if request.feedback_score >= 4 else "ignored"
    db.commit()
    
    return ResponseModel(code=200, msg="反馈提交成功", data={})

@router.get("/progress/{student_id}", response_model=ResponseModel)
async def get_student_progress(student_id: int, db: Session = Depends(get_db)):
    paths = db.query(LearningPath)\
        .filter(LearningPath.student_id == student_id,
                LearningPath.status == "active")\
        .all()
    
    total_progress = 0.0
    path_progresses = []
    
    for path in paths:
        nodes = db.query(LearningPathNode).filter(LearningPathNode.path_id == path.id).count()
        completed = db.query(LearningProgress)\
            .filter(LearningProgress.student_id == student_id,
                    LearningProgress.path_id == path.id,
                    LearningProgress.status == "completed")\
            .count()
        
        progress = round((completed / nodes) * 100, 2) if nodes > 0 else 0.0
        total_progress += progress
        path_progresses.append({
            "path_id": path.id,
            "path_name": path.name,
            "progress": progress,
            "total_nodes": nodes,
            "completed_nodes": completed
        })
    
    avg_progress = round(total_progress / len(paths), 2) if paths else 0.0
    
    total_time_spent = db.query(LearningProgress)\
        .filter(LearningProgress.student_id == student_id)\
        .with_entities(LearningProgress.time_spent)\
        .all()
    total_time = sum(t[0] for t in total_time_spent)
    
    completed_resources = db.query(LearningProgress)\
        .filter(LearningProgress.student_id == student_id,
                LearningProgress.status == "completed")\
        .count()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "overall_progress": avg_progress,
            "path_progresses": path_progresses,
            "total_time_spent": total_time,
            "completed_resources": completed_resources
        }
    )
