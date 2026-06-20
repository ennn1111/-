from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from database import Base

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(255))
    level = Column(Integer, default=1)
    total_score = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class LearningProfile(Base):
    __tablename__ = "learning_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True, nullable=False)
    
    # 专业方向 - 学生所学专业或研究方向
    major = Column(String(100))
    
    # 知识基础水平 - 整体知识掌握程度
    knowledge_level = Column(String(20), default="beginner")
    
    # 学习目标 - 学生的学习目标列表
    learning_goals = Column(JSON)
    
    # 学习节奏 - 学习速度偏好
    learning_pace = Column(String(20), default="normal")
    
    # 擅长模块 - 学生擅长的知识领域
    strengths = Column(JSON)
    
    # 薄弱知识点 - 需要加强的知识点
    weaknesses = Column(JSON)
    
    # 学习偏好 - 学习方式偏好
    learning_preferences = Column(JSON)
    
    # 兴趣领域 - 感兴趣的话题
    interests = Column(JSON)
    
    # 学习风格 - 视觉/听觉/动觉等
    learning_style = Column(String(50))
    
    # 每日学习时间
    daily_study_time = Column(Integer, default=60)
    
    # 每周学习天数
    weekly_study_days = Column(Integer, default=5)
    
    # 难度偏好
    difficulty_level = Column(String(20), default="medium")
    
    # 画像更新时间（用于追踪最近更新）
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now())
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class LearningResource(Base):
    __tablename__ = "learning_resources"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    type = Column(String(50), nullable=False)
    category = Column(String(50))
    tags = Column(JSON)
    url = Column(String(500))
    file_path = Column(String(500))
    duration = Column(Integer)
    difficulty = Column(String(20))
    author = Column(String(100))
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class LearningRecord(Base):
    __tablename__ = "learning_records"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("learning_resources.id"))
    resource_title = Column(String(200))
    record_type = Column(String(50), nullable=False)
    duration = Column(Integer)
    progress = Column(Float, default=0.0)
    score = Column(Integer)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    tags = Column(JSON)
    category = Column(String(50))
    source = Column(String(200))
    embedding = Column(JSON)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ConversationHistory(Base):
    __tablename__ = "conversation_history"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    agent_type = Column(String(50))
    question = Column(Text, nullable=False)
    answer = Column(Text)
    tokens_used = Column(Integer)
    extracted_features = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class LearningPath(Base):
    __tablename__ = "learning_paths"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class LearningPathNode(Base):
    __tablename__ = "learning_path_nodes"
    
    id = Column(Integer, primary_key=True, index=True)
    path_id = Column(Integer, ForeignKey("learning_paths.id"), nullable=False)
    node_order = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    resource_id = Column(Integer, ForeignKey("learning_resources.id"))
    resource_type = Column(String(50))
    difficulty = Column(String(20), default="medium")
    estimated_time = Column(Integer)
    status = Column(String(20), default="pending")
    prerequisites = Column(JSON)
    learning_objectives = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class LearningProgress(Base):
    __tablename__ = "learning_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    path_id = Column(Integer, ForeignKey("learning_paths.id"))
    node_id = Column(Integer, ForeignKey("learning_path_nodes.id"))
    resource_id = Column(Integer, ForeignKey("learning_resources.id"))
    progress = Column(Float, default=0.0)
    status = Column(String(20), default="not_started")
    completed_at = Column(DateTime(timezone=True))
    score = Column(Integer)
    time_spent = Column(Integer, default=0)
    last_accessed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ResourceRecommendation(Base):
    __tablename__ = "resource_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("learning_resources.id"), nullable=False)
    recommendation_type = Column(String(50))
    match_score = Column(Float, default=0.0)
    reason = Column(Text)
    status = Column(String(20), default="pending")
    viewed = Column(Integer, default=0)
    clicked = Column(Integer, default=0)
    feedback_score = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# ========== 评估相关模型 ==========

class AssessmentRecord(Base):
    """答题记录表 - 记录学生的答题情况"""
    __tablename__ = "assessment_records"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("learning_resources.id"))
    question = Column(Text, nullable=False)
    answer = Column(Text)
    is_correct = Column(Integer, default=0)  # 0: 错误, 1: 正确
    score = Column(Integer)  # 得分
    time_spent = Column(Integer, default=0)  # 答题用时（秒）
    difficulty = Column(String(20))
    knowledge_points = Column(JSON)  # 涉及的知识点列表
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class KnowledgeMastery(Base):
    """知识点掌握度表 - 记录学生对各知识点的掌握程度"""
    __tablename__ = "knowledge_mastery"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    knowledge_point = Column(String(100), nullable=False)
    mastery_level = Column(Float, default=0.0)  # 掌握度 0-100
    total_attempts = Column(Integer, default=0)  # 总尝试次数
    correct_attempts = Column(Integer, default=0)  # 正确次数
    average_score = Column(Float, default=0.0)  # 平均得分
    last_practiced_at = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class EvaluationReport(Base):
    """评估报告表 - 存储生成的多维度评估报告"""
    __tablename__ = "evaluation_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    report_type = Column(String(50))  # weekly, monthly, topic, overall
    period_start = Column(DateTime(timezone=True))
    period_end = Column(DateTime(timezone=True))
    
    # 多维度评估数据
    accuracy_rate = Column(Float, default=0.0)  # 正确率
    average_time_spent = Column(Float, default=0.0)  # 平均学习时长
    knowledge_mastery_scores = Column(JSON)  # 知识点掌握度详情
    resource_completion_rate = Column(Float, default=0.0)  # 资源完成率
    learning_efficiency = Column(Float, default=0.0)  # 学习效率
    strength_areas = Column(JSON)  # 擅长领域
    weakness_areas = Column(JSON)  # 薄弱领域
    
    # 总体评分和建议
    overall_score = Column(Float, default=0.0)  # 综合评分
    suggestions = Column(JSON)  # 改进建议
    summary = Column(Text)  # 报告摘要
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class QARecord(Base):
    """答疑记录表 - 存储智能答疑对话记录"""
    __tablename__ = "qa_records"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    session_id = Column(String(100))  # 对话会话ID
    question_type = Column(String(50))  # question, follow_up, feedback
    question = Column(Text, nullable=False)
    question_images = Column(JSON)  # 问题中的图片
    answer = Column(Text)
    answer_type = Column(String(50))  # text, image, mixed
    answer_images = Column(JSON)  # 回答中的图片
    knowledge_sources = Column(JSON)  # 引用的知识库条目
    helpfulness_score = Column(Integer)  # 用户评分 1-5
    tokens_used = Column(Integer)
    model_used = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class LearningEfficiency(Base):
    """学习效率统计表 - 记录学习效率数据"""
    __tablename__ = "learning_efficiency"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("learning_resources.id"))
    node_id = Column(Integer, ForeignKey("learning_path_nodes.id"))
    
    time_spent = Column(Integer, default=0)  # 实际学习时长（分钟）
    estimated_time = Column(Integer)  # 预估学习时长
    content_completed = Column(Float, default=0.0)  # 内容完成度
    score_obtained = Column(Integer)  # 获得的分数
    
    # 效率指标
    time_efficiency = Column(Float, default=0.0)  # 时间效率 = 预估时长/实际时长
    quality_score = Column(Float, default=0.0)  # 质量得分
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())