"""
智能答疑路由 - 结合知识库与大模型的智能问答系统

提供以下功能：
1. 智能问答 - 结合知识库检索与大模型生成
2. 会话管理 - 支持多轮对话和上下文理解
3. 图文答疑 - 支持图片问答
4. 答案反馈 - 用户对答案进行评分
5. 学习画像更新 - 从问答中提取学习特征
"""

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models import (
    QARecord,
    KnowledgeBase,
    LearningProfile,
    ConversationHistory,
    LearningResource
)
from schemas import (
    ResponseModel,
    QAQuestionRequest,
    QAAnswerResponse,
    QARecordResponse,
    QASessionResponse,
    QAFeedbackRequest
)
from services.profile_service import ProfileService
from datetime import datetime
from typing import List, Optional
import json
import uuid
import re

router = APIRouter()


def generate_session_id() -> str:
    """生成会话ID"""
    return f"qa_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}"


def extract_keywords(text: str) -> List[str]:
    """从文本中提取关键词"""
    # 移除标点符号
    text = re.sub(r'[^\w\s]', ' ', text)
    # 分词
    words = text.split()
    # 过滤停用词和短词
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '什么', '怎么', '为什么', '如何', '怎样', '哪个'}
    keywords = [w for w in words if len(w) >= 2 and w not in stop_words]
    return keywords


def search_knowledge_base(
    db: Session,
    keywords: List[str],
    limit: int = 5
) -> List[dict]:
    """搜索知识库"""
    results = []
    
    for keyword in keywords:
        # 搜索标题
        knowledge_items = db.query(KnowledgeBase).filter(
            KnowledgeBase.is_active == 1,
            KnowledgeBase.title.like(f'%{keyword}%')
        ).limit(limit).all()
        
        for item in knowledge_items:
            if item not in [r["item"] for r in results]:
                results.append({
                    "item": item,
                    "relevance": 1.0,
                    "matched_keyword": keyword
                })
        
        # 搜索内容
        knowledge_items = db.query(KnowledgeBase).filter(
            KnowledgeBase.is_active == 1,
            KnowledgeBase.content.like(f'%{keyword}%')
        ).limit(limit).all()
        
        for item in knowledge_items:
            if item not in [r["item"] for r in results]:
                results.append({
                    "item": item,
                    "relevance": 0.8,
                    "matched_keyword": keyword
                })
    
    # 按相关性排序
    results.sort(key=lambda x: x["relevance"], reverse=True)
    return results[:limit]


def search_learning_resources(
    db: Session,
    keywords: List[str],
    limit: int = 3
) -> List[dict]:
    """搜索学习资源"""
    results = []
    
    for keyword in keywords:
        resources = db.query(LearningResource).filter(
            LearningResource.is_active == 1,
            LearningResource.title.like(f'%{keyword}%')
        ).limit(limit).all()
        
        for resource in resources:
            if resource not in [r["resource"] for r in results]:
                results.append({
                    "resource": resource,
                    "relevance": 1.0
                })
    
    return results[:limit]


def format_knowledge_sources(knowledge_results: List[dict]) -> List[dict]:
    """格式化知识源信息"""
    sources = []
    for result in knowledge_results:
        item = result["item"]
        sources.append({
            "id": item.id,
            "title": item.title,
            "summary": item.summary or item.content[:200],
            "category": item.category,
            "relevance": result["relevance"]
        })
    return sources


async def generate_answer_with_context(
    question: str,
    knowledge_context: str,
    conversation_history: List[dict],
    student_profile: dict = None
) -> tuple:
    """
    使用知识库上下文生成答案
    
    返回: (answer, answer_type, tokens_used)
    """
    # 构建提示词
    prompt_parts = []
    
    # 学生画像上下文（如果有）
    if student_profile:
        profile_context = f"""
学生画像信息：
- 知识水平：{student_profile.get('knowledge_level', '未知')}
- 学习目标：{', '.join(student_profile.get('learning_goals', [])) or '未设置'}
- 薄弱点：{', '.join(student_profile.get('weaknesses', [])) or '未记录'}
"""
        prompt_parts.append(profile_context)
    
    # 对话历史
    if conversation_history:
        history_text = "对话历史：\n"
        for h in conversation_history[-3:]:  # 最近3轮
            history_text += f"问：{h.get('question', '')}\n"
            history_text += f"答：{h.get('answer', '')}\n"
        prompt_parts.append(history_text)
    
    # 知识库上下文
    if knowledge_context:
        prompt_parts.append(f"\n相关知识：\n{knowledge_context}\n")
    
    # 当前问题
    prompt_parts.append(f"\n请根据以上信息回答问题：{question}")
    
    full_prompt = "\n".join(prompt_parts)
    
    # 模拟LLM调用（实际项目中应调用真实的LLM API）
    # 这里使用规则生成答案作为演示
    answer = generate_rule_based_answer(question, knowledge_context, student_profile)
    
    return answer, "text", 500  # 模拟的tokens


def generate_rule_based_answer(
    question: str,
    knowledge_context: str,
    student_profile: dict = None
) -> str:
    """基于规则生成答案（演示用）"""
    # 简单的问答匹配
    question_lower = question.lower()
    
    # 如果有知识库内容，优先使用
    if knowledge_context:
        # 提取与问题相关的知识片段
        knowledge_lines = knowledge_context.split('\n')
        relevant_lines = [line for line in knowledge_lines if len(line) > 20][:3]
        
        if relevant_lines:
            answer = "根据学习资料，我为您找到以下内容：\n\n"
            answer += "\n".join(relevant_lines)
            answer += "\n\n希望这个回答对您有帮助！如果还有其他问题，欢迎继续提问。"
            return answer
    
    # 通用回答模板
    responses = [
        {
            "keywords": ["什么是", "概念", "定义"],
            "answer": "这是一个很好的问题！让我为您详细解释。"
        },
        {
            "keywords": ["怎么", "如何", "方法", "步骤"],
            "answer": "关于这个问题，建议您按照以下步骤学习："
        },
        {
            "keywords": ["为什么", "原因"],
            "answer": "这是因为涉及到一些核心原理。"
        },
        {
            "keywords": ["区别", "不同"],
            "answer": "这两者之间有以下主要区别："
        }
    ]
    
    for resp in responses:
        if any(kw in question_lower for kw in resp["keywords"]):
            base_answer = resp["answer"]
            
            # 添加个性化建议
            if student_profile:
                level = student_profile.get('knowledge_level', 'beginner')
                if level == 'beginner':
                    base_answer += "\n\n考虑到您是初学者，建议您先打好基础，从简单的概念开始学习。"
                elif level == 'intermediate':
                    base_answer += "\n\n您已有一定基础，可以深入学习相关原理。"
            
            return base_answer
    
    return "感谢您的提问！这个知识点需要结合实际案例来理解。建议您查看配套的学习资源，或者继续提问具体问题，我会尽力为您解答。"


def extract_learning_features_from_qa(question: str, answer: str) -> dict:
    """从问答中提取学习特征"""
    features = {}
    
    # 提取知识点
    if "机器学习" in question or "机器学习" in answer:
        features["interests"] = ["机器学习"]
    if "深度学习" in question or "深度学习" in answer:
        features["interests"] = features.get("interests", []) + ["深度学习"]
    if "Python" in question or "Python" in answer:
        features["strengths"] = features.get("strengths", []) + ["Python"]
    
    # 提取困难点
    difficulty_keywords = ["困难", "不懂", "不理解", "难", "不会"]
    for kw in difficulty_keywords:
        if kw in question:
            # 提取问题中的主题词作为薄弱点
            words = question.replace(kw, "").split()
            for word in words:
                if len(word) >= 2:
                    features["weaknesses"] = features.get("weaknesses", []) + [word]
                    break
    
    return features


@router.post("/ask", response_model=ResponseModel)
async def ask_question(
    student_id: int,
    request: QAQuestionRequest,
    db: Session = Depends(get_db)
):
    """智能答疑 - 提问接口"""
    # 获取或创建会话ID
    session_id = request.session_id or generate_session_id()
    
    # 提取关键词
    keywords = extract_keywords(request.question)
    
    # 搜索知识库
    knowledge_results = search_knowledge_base(db, keywords)
    knowledge_context = "\n".join([
        f"- {r['item'].title}: {r['item'].content[:300]}..."
        for r in knowledge_results[:3]
    ])
    
    # 搜索学习资源
    resource_results = search_learning_resources(db, keywords)
    
    # 获取学生画像
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == student_id
    ).first()
    
    student_profile = None
    if profile:
        student_profile = {
            "knowledge_level": profile.knowledge_level,
            "learning_goals": profile.learning_goals or [],
            "weaknesses": profile.weaknesses or [],
            "strengths": profile.strengths or [],
            "interests": profile.interests or []
        }
    
    # 获取对话历史
    conversation_history = []
    if request.context:
        conversation_history = request.context
    
    # 生成答案
    answer, answer_type, tokens_used = await generate_answer_with_context(
        request.question,
        knowledge_context,
        conversation_history,
        student_profile
    )
    
    # 格式化知识源
    knowledge_sources = format_knowledge_sources(knowledge_results)
    
    # 添加资源链接
    if resource_results:
        knowledge_sources.extend([
            {
                "id": r["resource"].id,
                "title": r["resource"].title,
                "summary": r["resource"].description,
                "type": "resource"
            }
            for r in resource_results
        ])
    
    # 保存问答记录
    qa_record = QARecord(
        student_id=student_id,
        session_id=session_id,
        question_type="question",
        question=request.question,
        question_images=request.question_images,
        answer=answer,
        answer_type=answer_type,
        knowledge_sources=knowledge_sources,
        tokens_used=tokens_used,
        model_used="rule-based-demo"
    )
    db.add(qa_record)
    db.commit()
    db.refresh(qa_record)
    
    # 更新学习画像（异步）
    features = extract_learning_features_from_qa(request.question, answer)
    if features and profile:
        if features.get("interests"):
            current_interests = profile.interests or []
            for interest in features["interests"]:
                if interest not in current_interests:
                    current_interests.append(interest)
            profile.interests = current_interests
        
        if features.get("weaknesses"):
            current_weaknesses = profile.weaknesses or []
            for weakness in features["weaknesses"]:
                if weakness not in current_weaknesses:
                    current_weaknesses.append(weakness)
            profile.weaknesses = current_weaknesses[:10]
        
        profile.last_updated_at = datetime.now()
        db.commit()
    
    return ResponseModel(
        code=200,
        msg="问题已回答",
        data={
            "answer": answer,
            "answer_type": answer_type,
            "session_id": session_id,
            "knowledge_sources": knowledge_sources,
            "tokens_used": tokens_used
        }
    )


@router.get("/session/{student_id}", response_model=ResponseModel)
async def get_qa_session(
    student_id: int,
    session_id: str,
    db: Session = Depends(get_db)
):
    """获取答疑会话历史"""
    records = db.query(QARecord).filter(
        QARecord.student_id == student_id,
        QARecord.session_id == session_id
    ).order_by(QARecord.created_at.asc()).all()
    
    messages = [
        {
            "id": r.id,
            "question_type": r.question_type,
            "question": r.question,
            "question_images": r.question_images,
            "answer": r.answer,
            "answer_type": r.answer_type,
            "knowledge_sources": r.knowledge_sources,
            "helpfulness_score": r.helpfulness_score,
            "created_at": r.created_at.isoformat()
        }
        for r in records
    ]
    
    if not messages:
        return ResponseModel(code=404, msg="会话不存在", data={})
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "session_id": session_id,
            "messages": messages,
            "created_at": messages[0]["created_at"] if messages else None
        }
    )


@router.get("/sessions/{student_id}", response_model=ResponseModel)
async def get_qa_sessions(
    student_id: int,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取答疑会话列表"""
    # 获取所有会话ID（去重）
    records = db.query(QARecord).filter(
        QARecord.student_id == student_id
    ).order_by(QARecord.created_at.desc()).limit(limit).all()
    
    # 按会话分组
    sessions = {}
    for r in records:
        if r.session_id not in sessions:
            sessions[r.session_id] = {
                "session_id": r.session_id,
                "first_question": r.question[:100],
                "message_count": 0,
                "created_at": r.created_at.isoformat()
            }
        sessions[r.session_id]["message_count"] += 1
    
    session_list = list(sessions.values())[:limit]
    session_list.sort(key=lambda x: x["created_at"], reverse=True)
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={"sessions": session_list}
    )


@router.post("/feedback", response_model=ResponseModel)
async def submit_qa_feedback(
    request: QAFeedbackRequest,
    db: Session = Depends(get_db)
):
    """提交答疑反馈"""
    record = db.query(QARecord).filter(
        QARecord.id == request.record_id
    ).first()
    
    if not record:
        return ResponseModel(code=404, msg="记录不存在", data={})
    
    record.helpfulness_score = request.helpfulness_score
    db.commit()
    
    return ResponseModel(
        code=200,
        msg="反馈已提交",
        data={"record_id": request.record_id, "score": request.helpfulness_score}
    )


@router.get("/related/{student_id}", response_model=ResponseModel)
async def get_related_questions(
    student_id: int,
    question: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """获取相关问题"""
    keywords = extract_keywords(question)
    
    # 搜索相似问题
    related = []
    for keyword in keywords:
        records = db.query(QARecord).filter(
            QARecord.student_id == student_id,
            QARecord.question.like(f'%{keyword}%')
        ).limit(limit).all()
        
        for r in records:
            if r.question not in [item["question"] for item in related]:
                related.append({
                    "id": r.id,
                    "question": r.question,
                    "answer_preview": (r.answer or "")[:100],
                    "created_at": r.created_at.isoformat()
                })
    
    related.sort(key=lambda x: x["created_at"], reverse=True)
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={"related_questions": related[:limit]}
    )


@router.delete("/session/{session_id}", response_model=ResponseModel)
async def delete_qa_session(
    session_id: str,
    student_id: int,
    db: Session = Depends(get_db)
):
    """删除答疑会话"""
    records = db.query(QARecord).filter(
        QARecord.student_id == student_id,
        QARecord.session_id == session_id
    ).all()
    
    count = len(records)
    for r in records:
        db.delete(r)
    
    db.commit()
    
    return ResponseModel(
        code=200,
        msg=f"已删除{count}条记录",
        data={"deleted_count": count}
    )
