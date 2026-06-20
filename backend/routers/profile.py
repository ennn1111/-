from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import LearningProfile, ConversationHistory, LearningRecord
from schemas import (
    ResponseModel,
    LearningProfileCreate,
    LearningProfileResponse,
    ChatWithProfileRequest,
    ChatWithProfileResponse,
    ExtractedFeatures,
    ProfileAnalysisRequest,
    ProfileAnalysisResponse
)
from services.profile_service import ProfileService
from datetime import datetime

router = APIRouter()

@router.get("/{student_id}", response_model=ResponseModel, summary="获取学生学习画像")
async def get_profile(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    获取指定学生的学习画像信息
    
    :param student_id: 学生ID
    :param db: 数据库会话
    :return: 学习画像数据
    """
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == student_id
    ).first()
    
    if not profile:
        return ResponseModel(code=404, msg="学习画像不存在")
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data=LearningProfileResponse.model_validate(profile)
    )

@router.put("/{student_id}", response_model=ResponseModel, summary="更新学生学习画像")
async def update_profile(
    student_id: int,
    profile_update: LearningProfileCreate,
    db: Session = Depends(get_db)
):
    """
    更新学生学习画像信息
    
    :param student_id: 学生ID
    :param profile_update: 更新的画像数据
    :param db: 数据库会话
    :return: 更新后的画像数据
    """
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == student_id
    ).first()
    
    if not profile:
        profile = LearningProfile(student_id=student_id)
        db.add(profile)
    
    if profile_update.major is not None:
        profile.major = profile_update.major
    if profile_update.knowledge_level is not None:
        profile.knowledge_level = profile_update.knowledge_level
    if profile_update.learning_goals is not None:
        profile.learning_goals = profile_update.learning_goals
    if profile_update.learning_pace is not None:
        profile.learning_pace = profile_update.learning_pace
    if profile_update.strengths is not None:
        profile.strengths = profile_update.strengths
    if profile_update.weaknesses is not None:
        profile.weaknesses = profile_update.weaknesses
    if profile_update.learning_preferences is not None:
        profile.learning_preferences = profile_update.learning_preferences
    if profile_update.interests is not None:
        profile.interests = profile_update.interests
    if profile_update.learning_style is not None:
        profile.learning_style = profile_update.learning_style
    if profile_update.daily_study_time is not None:
        profile.daily_study_time = profile_update.daily_study_time
    if profile_update.weekly_study_days is not None:
        profile.weekly_study_days = profile_update.weekly_study_days
    if profile_update.difficulty_level is not None:
        profile.difficulty_level = profile_update.difficulty_level
    
    profile.last_updated_at = datetime.now()
    
    db.commit()
    db.refresh(profile)
    
    return ResponseModel(
        code=200,
        msg="更新成功",
        data=LearningProfileResponse.model_validate(profile)
    )

@router.post("/chat", response_model=ResponseModel, summary="对话式画像更新")
async def chat_with_profile(
    request: ChatWithProfileRequest,
    db: Session = Depends(get_db)
):
    """
    接收用户对话，分析内容并更新学习画像
    
    **接口说明：**
    - 接收前端发送的聊天文本
    - 调用特征提取服务分析对话内容
    - 自动提取特征并更新学生画像
    - 返回回答内容和画像更新状态
    
    **入参：**
    - student_id: 学生ID
    - question: 用户问题/对话文本
    - conversation_context: 可选，对话历史上下文
    
    **出参：**
    - answer: 智能助手回答
    - profile_updated: 画像是否更新
    - extracted_features: 提取的特征（如有更新）
    - tokens_used: 消耗的token数
    
    :param request: 对话请求数据
    :param db: 数据库会话
    :return: 对话响应和画像更新结果
    """
    student_id = request.student_id
    question = request.question
    
    extracted_features = ProfileService.extract_features_from_text(question)
    
    has_updates = any([
        extracted_features.major,
        extracted_features.knowledge_level,
        extracted_features.learning_pace,
        extracted_features.strengths,
        extracted_features.weaknesses,
        extracted_features.learning_goals,
        extracted_features.interests,
        extracted_features.learning_preferences
    ])
    
    profile_updated = False
    if has_updates:
        ProfileService.update_profile_from_features(db, student_id, extracted_features)
        profile_updated = True
    
    mock_responses = [
        "好的，我已了解您的情况。根据您的描述，我来为您分析一下学习方向...",
        "很高兴了解您的学习需求！我已经记录了您的学习偏好和目标。",
        "收到！我会根据您的情况为您推荐最合适的学习资源。",
        "明白了，您的学习画像已经更新，我会据此为您提供个性化的学习建议。"
    ]
    
    answer = mock_responses[student_id % len(mock_responses)]
    
    conversation = ConversationHistory(
        student_id=student_id,
        agent_type="profile_chat",
        question=question,
        answer=answer,
        extracted_features=extracted_features.dict() if has_updates else None
    )
    db.add(conversation)
    db.commit()
    
    return ResponseModel(
        code=200,
        msg="对话成功",
        data=ChatWithProfileResponse(
            answer=answer,
            profile_updated=profile_updated,
            extracted_features=extracted_features if has_updates else None,
            tokens_used=len(answer) // 4
        )
    )

@router.post("/extract", response_model=ResponseModel, summary="从文本提取特征")
async def extract_features(
    text: str,
    db: Session = Depends(get_db)
):
    """
    从文本中提取学习画像特征（单独调用）
    
    **接口说明：**
    - 仅提取特征，不更新数据库
    - 用于前端预览提取结果
    
    **入参：**
    - text: 需要分析的文本
    
    **出参：**
    - extracted_features: 提取的特征对象
    
    :param text: 输入文本
    :param db: 数据库会话
    :return: 提取的特征
    """
    features = ProfileService.extract_features_from_text(text)
    
    return ResponseModel(
        code=200,
        msg="提取成功",
        data=features
    )

@router.post("/{student_id}/analyze", response_model=ResponseModel, summary="分析学习画像")
async def analyze_profile(
    student_id: int,
    request: ProfileAnalysisRequest = None,
    db: Session = Depends(get_db)
):
    """
    分析学生学习画像并生成建议
    
    **接口说明：**
    - 根据学生画像生成学习建议
    - 包含画像摘要、推荐课程、改进建议
    
    **入参：**
    - student_id: 学生ID
    - analysis_type: 分析类型（可选，默认full）
    
    **出参：**
    - profile_summary: 画像摘要
    - recommendations: 学习推荐列表
    - improvement_suggestions: 改进建议列表
    
    :param student_id: 学生ID
    :param request: 分析请求参数
    :param db: 数据库会话
    :return: 分析结果
    """
    result = ProfileService.analyze_profile(db, student_id)
    
    return ResponseModel(
        code=200,
        msg="分析成功",
        data=ProfileAnalysisResponse(
            student_id=student_id,
            profile_summary=result["profile_summary"],
            recommendations=result["recommendations"],
            improvement_suggestions=result["improvement_suggestions"]
        )
    )

@router.get("/{student_id}/history", response_model=ResponseModel, summary="获取画像更新历史")
async def get_profile_history(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    获取学生的画像更新历史（通过对话记录）
    
    **接口说明：**
    - 查询与画像更新相关的对话历史
    - 包含提取的特征信息
    
    **入参：**
    - student_id: 学生ID
    
    **出参：**
    - history: 对话历史列表
    
    :param student_id: 学生ID
    :param db: 数据库会话
    :return: 历史记录列表
    """
    history = db.query(ConversationHistory).filter(
        ConversationHistory.student_id == student_id,
        ConversationHistory.agent_type == "profile_chat"
    ).order_by(ConversationHistory.created_at.desc()).all()
    
    history_list = []
    for record in history:
        history_list.append({
            "id": record.id,
            "question": record.question,
            "answer": record.answer,
            "extracted_features": record.extracted_features,
            "created_at": record.created_at
        })
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data=history_list
    )