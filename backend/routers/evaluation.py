"""
评估路由 - 学习效果评估模块

提供以下功能：
1. 答题记录管理
2. 知识点掌握度跟踪
3. 多维度评估报告生成
4. 学习效率分析
5. 评估驱动的路径优化
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import (
    AssessmentRecord,
    KnowledgeMastery,
    EvaluationReport,
    LearningEfficiency,
    LearningProgress,
    LearningPath,
    LearningPathNode,
    LearningProfile,
    ResourceRecommendation
)
from schemas import (
    ResponseModel,
    AssessmentRecordCreate,
    AssessmentRecordResponse,
    KnowledgeMasteryResponse,
    EvaluationReportCreate,
    EvaluationReportResponse,
    EvaluationSummaryResponse,
    LearningEfficiencyCreate,
    LearningEfficiencyResponse
)
from datetime import datetime, timedelta
from typing import List
import json

router = APIRouter()


def calculate_mastery_level(
    total_attempts: int,
    correct_attempts: int,
    recent_scores: List[int]
) -> float:
    """计算知识点掌握度"""
    if total_attempts == 0:
        return 0.0
    
    # 正确率权重
    accuracy = (correct_attempts / total_attempts) * 100
    
    # 最近成绩权重（更重视最近表现）
    if recent_scores:
        recent_avg = sum(recent_scores) / len(recent_scores)
        recent_weight = min(1.0, len(recent_scores) / 5)  # 最多5次记录
        score_component = recent_avg * recent_weight
    else:
        score_component = 0
    
    # 综合计算
    mastery = accuracy * 0.6 + score_component * 0.4
    return min(100.0, max(0.0, mastery))


def update_knowledge_mastery(
    db: Session,
    student_id: int,
    knowledge_points: List[str],
    is_correct: bool,
    score: int
):
    """更新知识点掌握度"""
    for point in knowledge_points:
        mastery = db.query(KnowledgeMastery).filter(
            KnowledgeMastery.student_id == student_id,
            KnowledgeMastery.knowledge_point == point
        ).first()
        
        if mastery:
            mastery.total_attempts += 1
            if is_correct:
                mastery.correct_attempts += 1
            
            # 更新平均分
            total_score = mastery.average_score * (mastery.total_attempts - 1) + (score or 0)
            mastery.average_score = total_score / mastery.total_attempts
            
            # 重新计算掌握度
            mastery.mastery_level = calculate_mastery_level(
                mastery.total_attempts,
                mastery.correct_attempts,
                [score]  # 简化处理
            )
            mastery.last_practiced_at = datetime.now()
        else:
            mastery = KnowledgeMastery(
                student_id=student_id,
                knowledge_point=point,
                mastery_level=100.0 if is_correct else 50.0,
                total_attempts=1,
                correct_attempts=1 if is_correct else 0,
                average_score=float(score or 0),
                last_practiced_at=datetime.now()
            )
            db.add(mastery)
    
    db.commit()


def calculate_learning_efficiency(
    db: Session,
    student_id: int
) -> dict:
    """计算学习效率"""
    # 获取最近的学习效率记录
    efficiency_records = db.query(LearningEfficiency).filter(
        LearningEfficiency.student_id == student_id
    ).order_by(LearningEfficiency.created_at.desc()).limit(10).all()
    
    if not efficiency_records:
        return {
            "time_efficiency": 0.0,
            "quality_score": 0.0,
            "overall_efficiency": 0.0
        }
    
    total_time_eff = sum(r.time_efficiency for r in efficiency_records) / len(efficiency_records)
    total_quality = sum(r.quality_score for r in efficiency_records) / len(efficiency_records)
    
    return {
        "time_efficiency": round(total_time_eff, 2),
        "quality_score": round(total_quality, 2),
        "overall_efficiency": round((total_time_eff * 0.4 + total_quality * 0.6), 2)
    }


def get_strength_weakness_areas(db: Session, student_id: int) -> tuple:
    """获取擅长和薄弱领域"""
    masteries = db.query(KnowledgeMastery).filter(
        KnowledgeMastery.student_id == student_id
    ).all()
    
    strengths = []
    weaknesses = []
    
    for m in masteries:
        if m.mastery_level >= 80:
            strengths.append({
                "point": m.knowledge_point,
                "level": m.mastery_level
            })
        elif m.mastery_level < 50:
            weaknesses.append({
                "point": m.knowledge_point,
                "level": m.mastery_level
            })
    
    # 按掌握度排序
    strengths.sort(key=lambda x: x["level"], reverse=True)
    weaknesses.sort(key=lambda x: x["level"])
    
    return (
        [s["point"] for s in strengths[:5]],
        [w["point"] for w in weaknesses[:5]]
    )


def generate_improvement_suggestions(
    accuracy_rate: float,
    efficiency: float,
    strengths: List[str],
    weaknesses: List[str]
) -> List[str]:
    """生成改进建议"""
    suggestions = []
    
    if accuracy_rate < 60:
        suggestions.append("建议复习基础知识，加强概念理解")
    elif accuracy_rate < 80:
        suggestions.append("需要更多练习，提高解题速度和准确率")
    
    if efficiency < 0.7:
        suggestions.append("建议调整学习节奏，合理规划学习时间")
    elif efficiency > 0.9:
        suggestions.append("学习效率较高，可以挑战更高难度内容")
    
    if weaknesses:
        suggestions.append(f"重点加强：{', '.join(weaknesses[:3])}")
    
    if len(suggestions) < 3:
        suggestions.append("继续保持当前学习状态，定期复习已学内容")
    
    return suggestions[:5]


# ========== 答题记录接口 ==========

@router.post("/assessment", response_model=ResponseModel)
async def submit_assessment(
    student_id: int,
    assessment: AssessmentRecordCreate,
    db: Session = Depends(get_db)
):
    """提交答题记录"""
    record = AssessmentRecord(
        student_id=student_id,
        resource_id=assessment.resource_id,
        question=assessment.question,
        answer=assessment.answer,
        is_correct=1 if assessment.is_correct else 0,
        score=assessment.score,
        time_spent=assessment.time_spent,
        difficulty=assessment.difficulty,
        knowledge_points=assessment.knowledge_points
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    # 更新知识点掌握度
    if assessment.knowledge_points:
        update_knowledge_mastery(
            db,
            student_id,
            assessment.knowledge_points,
            assessment.is_correct,
            assessment.score
        )
    
    return ResponseModel(
        code=200,
        msg="答题记录已保存",
        data={
            "record_id": record.id,
            "is_correct": assessment.is_correct
        }
    )


@router.get("/assessment/{student_id}", response_model=ResponseModel)
async def get_assessment_records(
    student_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取答题记录"""
    records = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student_id
    ).order_by(AssessmentRecord.created_at.desc()).limit(limit).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "records": [
                {
                    "id": r.id,
                    "question": r.question,
                    "answer": r.answer,
                    "is_correct": bool(r.is_correct),
                    "score": r.score,
                    "time_spent": r.time_spent,
                    "difficulty": r.difficulty,
                    "knowledge_points": r.knowledge_points,
                    "created_at": r.created_at.isoformat()
                }
                for r in records
            ]
        }
    )


# ========== 知识点掌握度接口 ==========

@router.get("/mastery/{student_id}", response_model=ResponseModel)
async def get_knowledge_mastery(
    student_id: int,
    db: Session = Depends(get_db)
):
    """获取知识点掌握度"""
    masteries = db.query(KnowledgeMastery).filter(
        KnowledgeMastery.student_id == student_id
    ).all()
    
    mastery_data = {
        m.knowledge_point: {
            "mastery_level": m.mastery_level,
            "total_attempts": m.total_attempts,
            "correct_attempts": m.correct_attempts,
            "accuracy_rate": round((m.correct_attempts / m.total_attempts * 100) if m.total_attempts > 0 else 0, 2),
            "average_score": m.average_score
        }
        for m in masteries
    }
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={"mastery": mastery_data}
    )


# ========== 评估报告接口 ==========

@router.post("/report", response_model=ResponseModel)
async def generate_evaluation_report(
    student_id: int,
    request: EvaluationReportCreate,
    db: Session = Depends(get_db)
):
    """生成评估报告"""
    # 确定时间范围
    end_time = request.period_end or datetime.now()
    start_time = request.period_start
    
    if not start_time:
        if request.report_type == "weekly":
            start_time = end_time - timedelta(days=7)
        elif request.report_type == "monthly":
            start_time = end_time - timedelta(days=30)
        else:
            start_time = end_time - timedelta(days=7)
    
    # 获取答题记录
    assessments = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student_id,
        AssessmentRecord.created_at >= start_time,
        AssessmentRecord.created_at <= end_time
    ).all()
    
    # 获取学习进度
    progress_records = db.query(LearningProgress).filter(
        LearningProgress.student_id == student_id,
        LearningProgress.created_at >= start_time,
        LearningProgress.created_at <= end_time
    ).all()
    
    # 计算正确率
    total_assessments = len(assessments)
    correct_count = sum(1 for a in assessments if a.is_correct)
    accuracy_rate = round((correct_count / total_assessments * 100) if total_assessments > 0 else 0, 2)
    
    # 计算平均学习时长
    total_time = sum(a.time_spent for a in assessments)
    avg_time = round(total_time / total_assessments if total_assessments > 0 else 0, 2)
    
    # 获取知识点掌握度
    masteries = db.query(KnowledgeMastery).filter(
        KnowledgeMastery.student_id == student_id
    ).all()
    knowledge_mastery_scores = {
        m.knowledge_point: m.mastery_level
        for m in masteries
    }
    
    # 计算资源完成率
    completed_resources = sum(1 for p in progress_records if p.status == "completed")
    total_resources = len(progress_records)
    resource_completion_rate = round((completed_resources / total_resources * 100) if total_resources > 0 else 0, 2)
    
    # 计算学习效率
    efficiency_data = calculate_learning_efficiency(db, student_id)
    learning_efficiency = efficiency_data["overall_efficiency"]
    
    # 获取擅长和薄弱领域
    strength_areas, weakness_areas = get_strength_weakness_areas(db, student_id)
    
    # 计算综合评分
    overall_score = round(
        accuracy_rate * 0.3 +
        resource_completion_rate * 0.25 +
        learning_efficiency * 0.25 +
        (sum(knowledge_mastery_scores.values()) / len(knowledge_mastery_scores) if knowledge_mastery_scores else 0) * 0.2,
        2
    )
    
    # 生成建议
    suggestions = generate_improvement_suggestions(
        accuracy_rate,
        learning_efficiency / 100,
        strength_areas,
        weakness_areas
    )
    
    # 生成摘要
    summary = f"本周学习正确率{accuracy_rate}%，完成资源{completed_resources}个，综合评分{overall_score}分"
    
    # 保存报告
    report = EvaluationReport(
        student_id=student_id,
        report_type=request.report_type,
        period_start=start_time,
        period_end=end_time,
        accuracy_rate=accuracy_rate,
        average_time_spent=avg_time,
        knowledge_mastery_scores=knowledge_mastery_scores,
        resource_completion_rate=resource_completion_rate,
        learning_efficiency=learning_efficiency,
        strength_areas=strength_areas,
        weakness_areas=weakness_areas,
        overall_score=overall_score,
        suggestions=suggestions,
        summary=summary
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    
    return ResponseModel(
        code=200,
        msg="评估报告已生成",
        data={
            "report_id": report.id,
            "accuracy_rate": accuracy_rate,
            "overall_score": overall_score,
            "summary": summary
        }
    )


@router.get("/report/{student_id}", response_model=ResponseModel)
async def get_evaluation_reports(
    student_id: int,
    report_type: str = None,
    db: Session = Depends(get_db)
):
    """获取评估报告列表"""
    query = db.query(EvaluationReport).filter(
        EvaluationReport.student_id == student_id
    )
    
    if report_type:
        query = query.filter(EvaluationReport.report_type == report_type)
    
    reports = query.order_by(EvaluationReport.created_at.desc()).limit(10).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "reports": [
                {
                    "id": r.id,
                    "report_type": r.report_type,
                    "period_start": r.period_start.isoformat() if r.period_start else None,
                    "period_end": r.period_end.isoformat() if r.period_end else None,
                    "accuracy_rate": r.accuracy_rate,
                    "overall_score": r.overall_score,
                    "summary": r.summary,
                    "created_at": r.created_at.isoformat()
                }
                for r in reports
            ]
        }
    )


@router.get("/summary/{student_id}", response_model=ResponseModel)
async def get_evaluation_summary(student_id: int, db: Session = Depends(get_db)):
    """获取评估摘要（实时计算）"""
    # 最近30天的数据
    end_time = datetime.now()
    start_time = end_time - timedelta(days=30)
    
    # 答题统计
    assessments = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student_id,
        AssessmentRecord.created_at >= start_time
    ).all()
    
    total = len(assessments)
    correct = sum(1 for a in assessments if a.is_correct)
    accuracy_rate = round((correct / total * 100) if total > 0 else 0, 2)
    avg_time = round(sum(a.time_spent for a in assessments) / total if total > 0 else 0, 2)
    
    # 知识点掌握度
    masteries = db.query(KnowledgeMastery).filter(
        KnowledgeMastery.student_id == student_id
    ).all()
    knowledge_mastery = {m.knowledge_point: m.mastery_level for m in masteries}
    
    # 资源完成率
    progress = db.query(LearningProgress).filter(
        LearningProgress.student_id == student_id,
        LearningProgress.created_at >= start_time
    ).all()
    completed = sum(1 for p in progress if p.status == "completed")
    resource_completion_rate = round((completed / len(progress) * 100) if progress else 0, 2)
    
    # 学习效率
    efficiency_data = calculate_learning_efficiency(db, student_id)
    
    # 擅长/薄弱领域
    strength_areas, weakness_areas = get_strength_weakness_areas(db, student_id)
    
    # 计算综合评分
    overall_score = round(
        accuracy_rate * 0.3 +
        resource_completion_rate * 0.25 +
        efficiency_data["overall_efficiency"] * 0.25 +
        (sum(knowledge_mastery.values()) / len(knowledge_mastery) if knowledge_mastery else 0) * 0.2,
        2
    )
    
    # 计算近期提升（与上周相比）
    last_week_start = end_time - timedelta(days=14)
    last_week_data = [a for a in assessments if a.created_at >= last_week_start and a.created_at < start_time]
    this_week_data = [a for a in assessments if a.created_at >= start_time]
    
    last_week_accuracy = (sum(1 for a in last_week_data if a.is_correct) / len(last_week_data) * 100) if last_week_data else 0
    this_week_accuracy = (sum(1 for a in this_week_data if a.is_correct) / len(this_week_data) * 100) if this_week_data else 0
    improvement = round(this_week_accuracy - last_week_accuracy, 2)
    
    # 生成建议
    suggestions = generate_improvement_suggestions(
        accuracy_rate,
        efficiency_data["overall_efficiency"] / 100,
        strength_areas,
        weakness_areas
    )
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "accuracy_rate": accuracy_rate,
            "average_time_spent": avg_time,
            "knowledge_mastery": knowledge_mastery,
            "resource_completion_rate": resource_completion_rate,
            "learning_efficiency": efficiency_data["overall_efficiency"],
            "overall_score": overall_score,
            "strength_areas": strength_areas,
            "weakness_areas": weakness_areas,
            "recent_improvement": improvement,
            "suggestions": suggestions
        }
    )


# ========== 学习效率接口 ==========

@router.post("/efficiency", response_model=ResponseModel)
async def record_learning_efficiency(
    student_id: int,
    efficiency: LearningEfficiencyCreate,
    db: Session = Depends(get_db)
):
    """记录学习效率数据"""
    # 计算时间效率
    time_efficiency = 1.0
    if efficiency.estimated_time and efficiency.estimated_time > 0:
        time_efficiency = min(1.5, efficiency.estimated_time / max(1, efficiency.time_spent))
    
    # 计算质量得分
    quality_score = 0.0
    if efficiency.score_obtained is not None:
        quality_score = efficiency.score_obtained / 100.0
    elif efficiency.content_completed > 0:
        quality_score = efficiency.content_completed / 100.0
    
    record = LearningEfficiency(
        student_id=student_id,
        resource_id=efficiency.resource_id,
        node_id=efficiency.node_id,
        time_spent=efficiency.time_spent,
        estimated_time=efficiency.estimated_time,
        content_completed=efficiency.content_completed,
        score_obtained=efficiency.score_obtained,
        time_efficiency=time_efficiency,
        quality_score=quality_score
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    return ResponseModel(
        code=200,
        msg="效率数据已记录",
        data={
            "id": record.id,
            "time_efficiency": round(time_efficiency, 2),
            "quality_score": round(quality_score, 2)
        }
    )


@router.get("/efficiency/{student_id}", response_model=ResponseModel)
async def get_learning_efficiency(
    student_id: int,
    db: Session = Depends(get_db)
):
    """获取学习效率统计"""
    records = db.query(LearningEfficiency).filter(
        LearningEfficiency.student_id == student_id
    ).order_by(LearningEfficiency.created_at.desc()).limit(20).all()
    
    efficiency_data = calculate_learning_efficiency(db, student_id)
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "overall_efficiency": efficiency_data["overall_efficiency"],
            "time_efficiency": efficiency_data["time_efficiency"],
            "quality_score": efficiency_data["quality_score"],
            "recent_records": [
                {
                    "id": r.id,
                    "time_spent": r.time_spent,
                    "estimated_time": r.estimated_time,
                    "content_completed": r.content_completed,
                    "score_obtained": r.score_obtained,
                    "time_efficiency": r.time_efficiency,
                    "quality_score": r.quality_score,
                    "created_at": r.created_at.isoformat()
                }
                for r in records
            ]
        }
    )


# ========== 评估驱动的路径优化 ==========

@router.post("/optimize-path/{student_id}", response_model=ResponseModel)
async def optimize_learning_path(
    student_id: int,
    db: Session = Depends(get_db)
):
    """根据评估结果优化学习路径"""
    # 获取学生的薄弱知识点
    weakness_areas, _ = get_strength_weakness_areas(db, student_id)
    
    if not weakness_areas:
        return ResponseModel(
            code=200,
            msg="当前无薄弱领域需优化",
            data={"optimizations": []}
        )
    
    # 获取学生的学习路径
    active_path = db.query(LearningPath).filter(
        LearningPath.student_id == student_id,
        LearningPath.status == "active"
    ).first()
    
    if not active_path:
        return ResponseModel(
            code=200,
            msg="无活动学习路径",
            data={"optimizations": []}
        )
    
    optimizations = []
    
    # 检查是否有针对薄弱点的资源推荐
    for weakness in weakness_areas[:3]:
        # 增加针对薄弱点的推荐权重
        recs = db.query(ResourceRecommendation).filter(
            ResourceRecommendation.student_id == student_id,
            ResourceRecommendation.status == "pending"
        ).all()
        
        for rec in recs:
            # 标记为薄弱点强化推荐
            if weakness.lower() in (rec.reason or "").lower():
                optimizations.append({
                    "type": "weakness_reinforcement",
                    "knowledge_point": weakness,
                    "resource_id": rec.resource_id,
                    "suggestion": f"建议优先学习{weakness}相关内容"
                })
    
    # 更新学习画像中的薄弱点
    profile = db.query(LearningProfile).filter(
        LearningProfile.student_id == student_id
    ).first()
    
    if profile:
        current_weaknesses = profile.weaknesses or []
        for weakness in weakness_areas[:5]:
            if weakness not in current_weaknesses:
                current_weaknesses.append(weakness)
        profile.weaknesses = current_weaknesses[:10]  # 最多保留10个
        profile.last_updated_at = datetime.now()
        db.commit()
    
    return ResponseModel(
        code=200,
        msg="路径优化建议已生成",
        data={
            "weakness_areas": weakness_areas,
            "optimizations": optimizations
        }
    )


# ========== 统计数据接口 ==========

@router.get("/stats/{student_id}", response_model=ResponseModel)
async def get_learning_stats(
    student_id: int,
    db: Session = Depends(get_db)
):
    """获取学习统计数据"""
    end_time = datetime.now()
    start_time = end_time - timedelta(days=7)
    
    # 本周答题统计
    assessments = db.query(AssessmentRecord).filter(
        AssessmentRecord.student_id == student_id,
        AssessmentRecord.created_at >= start_time
    ).all()
    
    total = len(assessments)
    correct = sum(1 for a in assessments if a.is_correct)
    
    # 本周学习时长
    progress = db.query(LearningProgress).filter(
        LearningProgress.student_id == student_id,
        LearningProgress.created_at >= start_time
    ).all()
    total_time = sum(p.time_spent for p in progress if p.time_spent)
    
    # 知识点覆盖
    masteries = db.query(KnowledgeMastery).filter(
        KnowledgeMastery.student_id == student_id
    ).all()
    
    return ResponseModel(
        code=200,
        msg="查询成功",
        data={
            "weekly": {
                "total_assessments": total,
                "correct_count": correct,
                "accuracy_rate": round((correct / total * 100) if total > 0 else 0, 2),
                "total_time_spent": total_time,
                "knowledge_points_covered": len(masteries)
            }
        }
    )
