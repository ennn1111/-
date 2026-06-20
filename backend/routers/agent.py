from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import LearningProfile, LearningResource, Student
from schemas import (
    ResponseModel,
    AgentChatRequest,
    AgentChatResponse,
    AgentScheduleRequest,
    AgentScheduleResponse,
    ResourceGenerationRequest,
    ResourceGenerationResponse,
    GeneratedResource,
    AuditResult
)
import uuid
import json

router = APIRouter()

# 智能体调度器实例
scheduler = None

def init_scheduler():
    """初始化智能体调度器，注册所有智能体"""
    global scheduler
    if scheduler is None:
        from services.agents.agent_scheduler import AgentScheduler
        from services.agents.profile_analysis_agent import ProfileAnalysisAgent
        from services.agents.path_planning_agent import PathPlanningAgent
        from services.agents.document_generation_agent import DocumentGenerationAgent
        from services.agents.practice_generation_agent import PracticeGenerationAgent
        from services.agents.audit_validation_agent import AuditValidationAgent
        
        scheduler = AgentScheduler()
        
        scheduler.register_agent(ProfileAnalysisAgent())
        scheduler.register_agent(PathPlanningAgent())
        scheduler.register_agent(DocumentGenerationAgent())
        scheduler.register_agent(PracticeGenerationAgent())
        scheduler.register_agent(AuditValidationAgent())

@router.post("/chat", response_model=ResponseModel)
async def agent_chat(
    request: AgentChatRequest,
    db: Session = Depends(get_db)
):
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == request.student_id
    ).first()
    
    mock_responses = {
        "general": "这是一个很好的问题！我来为您详细解答。\n\n机器学习是人工智能的一个分支，它使计算机能够从数据中学习并改进其性能。",
        "learning": "根据您的学习画像，我为您推荐以下学习路径：\n\n1. 首先巩固基础概念\n2. 实践项目练习\n3. 深入进阶内容",
        "resource": "为您找到相关学习资源：\n\n- 《机器学习入门》\n- 《深度学习实战》\n- 《Python数据分析》",
        "qa": "您的问题涉及多个方面，以下是详细解答：\n\n**要点1**：基础知识\n**要点2**：实践技巧\n**要点3**：进阶方向"
    }
    
    response_text = mock_responses.get(request.agent_type, mock_responses["general"])
    
    from models import ConversationHistory
    conversation = ConversationHistory(
        student_id=request.student_id,
        agent_type=request.agent_type,
        question=request.question,
        answer=response_text,
        tokens_used=len(response_text) // 4
    )
    db.add(conversation)
    db.commit()
    
    return ResponseModel(
        code=200,
        msg="对话成功",
        data=AgentChatResponse(
            answer=response_text,
            tokens_used=len(response_text) // 4,
            sources=["知识库", "学习资源"]
        )
    )

@router.post("/schedule", response_model=ResponseModel)
async def agent_schedule(
    request: AgentScheduleRequest,
    db: Session = Depends(get_db)
):
    task_id = str(uuid.uuid4())
    
    task_handlers = {
        "learning_plan": "已为您生成个性化学习计划",
        "resource_recommend": "已根据您的画像推荐学习资源",
        "progress_summary": "已生成学习进度报告",
        "knowledge_graph": "已构建知识图谱"
    }
    
    message = task_handlers.get(request.task_type, "任务已提交")
    
    return ResponseModel(
        code=200,
        msg="调度成功",
        data=AgentScheduleResponse(
            task_id=task_id,
            status="running",
            message=message
        )
    )

@router.get("/schedule/{task_id}", response_model=ResponseModel)
async def get_task_status(task_id: str):
    if scheduler and task_id in scheduler.task_registry:
        status = scheduler.get_task_status(task_id)
        return ResponseModel(
            code=200,
            msg="查询成功",
            data=status
        )
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "task_id": task_id,
            "status": "completed",
            "result": "任务执行完成"
        }
    )

@router.post("/generate/text", response_model=ResponseModel)
async def generate_text(
    prompt: str,
    max_length: int = 500,
    temperature: float = 0.7
):
    mock_response = f"基于您的提示词 '{prompt}'，我为您生成以下内容：\n\n这是一段根据您的需求生成的文本内容。生成文本是个性化学习多智能体系统的核心功能之一，可以帮助您快速获取所需的学习资料和解答。\n\n**生成内容要点：**\n\n1. 理解您的学习需求\n2. 提供针对性的解答\n3. 推荐相关学习资源\n4. 辅助知识巩固"
    
    return ResponseModel(
        code=200,
        msg="生成成功",
        data={
            "text": mock_response,
            "tokens_used": len(mock_response) // 4
        }
    )

@router.post("/generate/file", response_model=ResponseModel)
async def generate_file(
    content: str,
    filename: str = "output.txt",
    file_type: str = "txt"
):
    return ResponseModel(
        code=200,
        msg="文件生成成功",
        data={
            "filename": filename,
            "file_type": file_type,
            "download_url": f"/static/files/{filename}",
            "content_length": len(content)
        }
    )

@router.get("/recommend/{student_id}", response_model=ResponseModel)
async def get_recommendations(student_id: int, db: Session = Depends(get_db)):
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == student_id
    ).first()
    
    resources = db.query(LearningResource).filter(
        LearningResource.is_active == 1
    ).limit(5).all()
    
    recommended_resources = []
    for resource in resources:
        recommended_resources.append({
            "id": resource.id,
            "title": resource.title,
            "type": resource.type,
            "difficulty": resource.difficulty,
            "match_score": 0.8 + (resource.id % 3) * 0.05
        })
    
    return ResponseModel(
        code=200,
        msg="推荐成功",
        data={
            "recommendations": recommended_resources,
            "strategy": "基于学习画像的个性化推荐"
        }
    )

@router.post("/generate/resources", response_model=ResponseModel)
async def generate_personalized_resources(
    request: ResourceGenerationRequest,
    db: Session = Depends(get_db)
):
    init_scheduler()
    
    student = db.query(Student).filter(Student.id == request.student_id).first()
    if not student:
        return ResponseModel(code=404, msg="学生不存在", data={})
    
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == request.student_id
    ).first()
    
    if not profile:
        profile_data = {}
    else:
        profile_data = {
            "major": profile.major or "",
            "knowledge_level": profile.knowledge_level or "beginner",
            "learning_goals": profile.learning_goals or [],
            "learning_pace": profile.learning_pace or "normal",
            "strengths": profile.strengths or [],
            "weaknesses": profile.weaknesses or [],
            "interests": profile.interests or [],
            "learning_preferences": profile.learning_preferences or [],
            "learning_style": profile.learning_style or "",
            "daily_study_time": profile.daily_study_time or 60,
            "weekly_study_days": profile.weekly_study_days or 5,
            "difficulty_level": profile.difficulty_level or "medium"
        }
    
    topics = request.topics if request.topics else ["机器学习", "深度学习"]
    
    result = await scheduler.generate_personalized_resources(
        student_id=request.student_id,
        profile_data=profile_data,
        topics=topics
    )
    
    if result["status"] == "success" or result["status"] == "needs_revision":
        resources_saved = []
        
        for doc in result["resources"].get("documents", []):
            resource = LearningResource(
                title=doc.get("title", "未命名文档"),
                description=doc.get("content", "")[:500],
                type="document",
                category="course",
                tags=doc.get("sections", []),
                difficulty=profile_data.get("difficulty_level", "medium"),
                author="AI生成",
                is_active=1
            )
            db.add(resource)
            db.commit()
            resources_saved.append(resource.id)
        
        for mindmap in result["resources"].get("mindmaps", []):
            resource = LearningResource(
                title=mindmap.get("title", "未命名思维导图"),
                description=json.dumps(mindmap.get("structure", {})),
                type="mindmap",
                category="concept",
                tags=["思维导图"],
                difficulty=profile_data.get("difficulty_level", "medium"),
                author="AI生成",
                is_active=1
            )
            db.add(resource)
            db.commit()
            resources_saved.append(resource.id)
        
        for exercise in result["resources"].get("exercises", []):
            resource = LearningResource(
                title=f"{exercise.get('topic', '')}练习题",
                description=json.dumps(exercise.get("questions", [])),
                type="exercise",
                category="practice",
                tags=[exercise.get("topic", "")],
                difficulty=exercise.get("difficulty", "medium"),
                author="AI生成",
                is_active=1
            )
            db.add(resource)
            db.commit()
            resources_saved.append(resource.id)
        
        for code_case in result["resources"].get("code_cases", []):
            resource = LearningResource(
                title=code_case.get("title", "未命名代码案例"),
                description=code_case.get("description", ""),
                type="code",
                category="practice",
                tags=[code_case.get("language", "")],
                difficulty=profile_data.get("difficulty_level", "medium"),
                author="AI生成",
                is_active=1
            )
            db.add(resource)
            db.commit()
            resources_saved.append(resource.id)
        
        result["saved_resource_ids"] = resources_saved
    
    return ResponseModel(
        code=200 if result["status"] != "failed" else 500,
        msg="资源生成成功" if result["status"] != "failed" else "资源生成失败",
        data=ResourceGenerationResponse(
            task_id=result["task_id"],
            status=result["status"],
            resources=result["resources"],
            audit_results=result["audit_results"],
            steps=result["steps"],
            saved_resource_ids=result.get("saved_resource_ids", [])
        )
    )

@router.get("/resources/{student_id}", response_model=ResponseModel)
async def get_generated_resources(student_id: int, db: Session = Depends(get_db)):
    resources = db.query(LearningResource).filter(
        LearningResource.is_active == 1
    ).order_by(LearningResource.created_at.desc()).all()
    
    resource_list = []
    for resource in resources:
        resource_list.append({
            "id": resource.id,
            "title": resource.title,
            "type": resource.type,
            "category": resource.category,
            "tags": resource.tags,
            "difficulty": resource.difficulty,
            "views": resource.views,
            "created_at": resource.created_at.isoformat() if resource.created_at else None
        })
    
    return ResponseModel(
        code=200,
        msg="获取成功",
        data={
            "resources": resource_list,
            "count": len(resource_list)
        }
    )

@router.get("/agents", response_model=ResponseModel)
async def get_agent_list():
    init_scheduler()
    
    agent_list = []
    if scheduler:
        for agent_type, agent in scheduler.agents.items():
            agent_list.append({
                "agent_type": agent_type,
                "agent_name": agent.agent_name,
                "status": "available"
            })
    
    return ResponseModel(
        code=200,
        msg="获取成功",
        data={
            "agents": agent_list,
            "count": len(agent_list)
        }
    )
