from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional, List, Any, Dict

class ResponseModel(BaseModel):
    code: int
    msg: str
    data: Optional[Any] = None

    model_config = ConfigDict(from_attributes=True)

class StudentCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    nickname: Optional[str] = None

class StudentUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None

class StudentResponse(BaseModel):
    id: int
    username: str
    email: str
    nickname: Optional[str]
    avatar: Optional[str]
    level: int
    total_score: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LearningProfileCreate(BaseModel):
    major: Optional[str] = None
    knowledge_level: Optional[str] = "beginner"
    learning_goals: Optional[List[str]] = None
    learning_pace: Optional[str] = "normal"
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    learning_preferences: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    learning_style: Optional[str] = None
    daily_study_time: Optional[int] = 60
    weekly_study_days: Optional[int] = 5
    difficulty_level: Optional[str] = "medium"

class LearningProfileResponse(BaseModel):
    id: int
    student_id: int
    major: Optional[str]
    knowledge_level: str
    learning_goals: Optional[List[str]]
    learning_pace: str
    strengths: Optional[List[str]]
    weaknesses: Optional[List[str]]
    learning_preferences: Optional[List[str]]
    interests: Optional[List[str]]
    learning_style: Optional[str]
    daily_study_time: int
    weekly_study_days: int
    difficulty_level: str
    last_updated_at: datetime
    created_at: datetime
    updated_at: datetime

class ExtractedFeatures(BaseModel):
    major: Optional[str] = None
    knowledge_level: Optional[str] = None
    learning_goals: Optional[List[str]] = None
    learning_pace: Optional[str] = None
    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    learning_preferences: Optional[List[str]] = None
    interests: Optional[List[str]] = None

class ChatWithProfileRequest(BaseModel):
    student_id: int
    question: str
    conversation_context: Optional[List[Dict[str, str]]] = None

class ChatWithProfileResponse(BaseModel):
    answer: str
    profile_updated: bool
    extracted_features: Optional[ExtractedFeatures] = None
    tokens_used: Optional[int] = None

class LearningResourceCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    url: Optional[str] = None
    file_path: Optional[str] = None
    duration: Optional[int] = None
    difficulty: Optional[str] = None
    author: Optional[str] = None

class LearningResourceResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    type: str
    category: Optional[str]
    tags: Optional[List[str]]
    url: Optional[str]
    duration: Optional[int]
    difficulty: Optional[str]
    author: Optional[str]
    views: int
    likes: int
    rating: float
    created_at: datetime

class LearningRecordCreate(BaseModel):
    resource_id: Optional[int] = None
    resource_title: Optional[str] = None
    record_type: str
    duration: Optional[int] = None
    progress: Optional[float] = 0.0
    score: Optional[int] = None
    notes: Optional[str] = None

class LearningRecordResponse(BaseModel):
    id: int
    student_id: int
    resource_id: Optional[int]
    resource_title: Optional[str]
    record_type: str
    duration: Optional[int]
    progress: float
    score: Optional[int]
    created_at: datetime

class KnowledgeBaseCreate(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    source: Optional[str] = None
    embedding: Optional[List[float]] = None

class KnowledgeBaseResponse(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str]
    tags: Optional[List[str]]
    category: Optional[str]
    source: Optional[str]
    created_at: datetime

class AgentChatRequest(BaseModel):
    student_id: int
    agent_type: str
    question: str

class AgentChatResponse(BaseModel):
    answer: str
    tokens_used: Optional[int] = None
    sources: Optional[List[str]] = None

class AgentScheduleRequest(BaseModel):
    student_id: int
    task_type: str
    parameters: Optional[dict] = None

class AgentScheduleResponse(BaseModel):
    task_id: str
    status: str
    message: str

class ProfileAnalysisRequest(BaseModel):
    student_id: int
    analysis_type: Optional[str] = "full"

class ProfileAnalysisResponse(BaseModel):
    student_id: int
    profile_summary: str
    recommendations: List[str]
    improvement_suggestions: List[str]

class ResourceGenerationRequest(BaseModel):
    student_id: int
    topics: Optional[List[str]] = None
    resource_types: Optional[List[str]] = None
    custom_prompt: Optional[str] = None

class GeneratedResource(BaseModel):
    resource_id: Optional[int] = None
    title: str
    type: str
    content: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class AuditResult(BaseModel):
    audit_result: str
    content_quality: Dict[str, int]
    hallucination_check: Dict[str, Any]
    compliance_check: Dict[str, bool]
    suggestions: List[str]

class ResourceGenerationResponse(BaseModel):
    task_id: str
    status: str
    resources: Dict[str, Any]
    audit_results: Optional[AuditResult] = None
    steps: Optional[List[Dict[str, Any]]] = None
    saved_resource_ids: Optional[List[int]] = None

class LearningPathCreate(BaseModel):
    name: str
    description: Optional[str] = None
    topics: Optional[List[str]] = None

class LearningPathResponse(BaseModel):
    id: int
    student_id: int
    name: str
    description: Optional[str]
    status: str
    progress: float
    total_nodes: int
    completed_nodes: int
    created_at: datetime
    updated_at: datetime

class LearningPathNodeResponse(BaseModel):
    id: int
    path_id: int
    node_order: int
    title: str
    description: Optional[str]
    resource_id: Optional[int]
    resource_type: Optional[str]
    difficulty: str
    estimated_time: Optional[int]
    status: str
    prerequisites: Optional[List[str]]
    learning_objectives: Optional[List[str]]
    progress_status: Optional[str]
    progress: Optional[float]

class LearningProgressCreate(BaseModel):
    path_id: Optional[int] = None
    node_id: Optional[int] = None
    resource_id: Optional[int] = None
    progress: Optional[float] = 0.0
    status: Optional[str] = "not_started"
    score: Optional[int] = None
    time_spent: Optional[int] = 0

class LearningProgressResponse(BaseModel):
    id: int
    student_id: int
    path_id: Optional[int]
    node_id: Optional[int]
    resource_id: Optional[int]
    progress: float
    status: str
    completed_at: Optional[datetime]
    score: Optional[int]
    time_spent: int
    last_accessed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

class ResourceRecommendationResponse(BaseModel):
    id: int
    student_id: int
    resource_id: int
    resource_title: str
    resource_type: str
    resource_description: Optional[str]
    recommendation_type: str
    match_score: float
    reason: Optional[str]
    status: str
    viewed: int
    clicked: int
    feedback_score: Optional[int]
    created_at: datetime

class RecommendationFeedbackRequest(BaseModel):
    recommendation_id: int
    feedback_score: int
    feedback_text: Optional[str] = None

class LearningBehaviorRequest(BaseModel):
    resource_id: int
    behavior_type: str
    duration: Optional[int] = None
    progress: Optional[float] = None
    score: Optional[int] = None

class PathPlanningRequest(BaseModel):
    student_id: int
    topics: Optional[List[str]] = None
    target_difficulty: Optional[str] = "medium"
    estimated_duration_days: Optional[int] = 7

# ========== 评估相关 Schema ==========

class AssessmentRecordCreate(BaseModel):
    resource_id: Optional[int] = None
    question: str
    answer: Optional[str] = None
    is_correct: bool = False
    score: Optional[int] = None
    time_spent: Optional[int] = 0
    difficulty: Optional[str] = "medium"
    knowledge_points: Optional[List[str]] = None

class AssessmentRecordResponse(BaseModel):
    id: int
    student_id: int
    resource_id: Optional[int]
    question: str
    answer: Optional[str]
    is_correct: bool
    score: Optional[int]
    time_spent: int
    difficulty: str
    knowledge_points: Optional[List[str]]
    created_at: datetime

class KnowledgeMasteryResponse(BaseModel):
    id: int
    student_id: int
    knowledge_point: str
    mastery_level: float
    total_attempts: int
    correct_attempts: int
    average_score: float
    last_practiced_at: Optional[datetime]

class EvaluationReportCreate(BaseModel):
    report_type: str = "weekly"
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None

class EvaluationReportResponse(BaseModel):
    id: int
    student_id: int
    report_type: str
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    accuracy_rate: float
    average_time_spent: float
    knowledge_mastery_scores: Optional[Dict[str, float]]
    resource_completion_rate: float
    learning_efficiency: float
    strength_areas: Optional[List[str]]
    weakness_areas: Optional[List[str]]
    overall_score: float
    suggestions: Optional[List[str]]
    summary: Optional[str]
    created_at: datetime

class EvaluationSummaryResponse(BaseModel):
    accuracy_rate: float
    average_time_spent: float
    knowledge_mastery: Dict[str, float]
    resource_completion_rate: float
    learning_efficiency: float
    overall_score: float
    strength_areas: List[str]
    weakness_areas: List[str]
    recent_improvement: float
    suggestions: List[str]

# ========== 智能答疑相关 Schema ==========

class QAQuestionRequest(BaseModel):
    question: str
    question_images: Optional[List[str]] = None
    session_id: Optional[str] = None
    context: Optional[List[Dict[str, str]]] = None

class QAAnswerResponse(BaseModel):
    answer: str
    answer_type: str
    answer_images: Optional[List[str]] = None
    knowledge_sources: Optional[List[Dict[str, Any]]]
    session_id: str
    tokens_used: Optional[int]

class QARecordResponse(BaseModel):
    id: int
    student_id: int
    session_id: str
    question_type: str
    question: str
    question_images: Optional[List[str]]
    answer: Optional[str]
    answer_type: Optional[str]
    answer_images: Optional[List[str]]
    knowledge_sources: Optional[List[Dict[str, Any]]]
    helpfulness_score: Optional[int]
    created_at: datetime

class QASessionResponse(BaseModel):
    session_id: str
    messages: List[QARecordResponse]
    created_at: datetime

class QAFeedbackRequest(BaseModel):
    record_id: int
    helpfulness_score: int  # 1-5

# ========== 学习效率相关 Schema ==========

class LearningEfficiencyCreate(BaseModel):
    resource_id: Optional[int] = None
    node_id: Optional[int] = None
    time_spent: int
    estimated_time: Optional[int] = None
    content_completed: float = 0.0
    score_obtained: Optional[int] = None

class LearningEfficiencyResponse(BaseModel):
    id: int
    student_id: int
    resource_id: Optional[int]
    node_id: Optional[int]
    time_spent: int
    estimated_time: Optional[int]
    content_completed: float
    score_obtained: Optional[int]
    time_efficiency: float
    quality_score: float
    created_at: datetime