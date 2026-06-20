from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from models import LearningProfile, ConversationHistory, LearningRecord
from schemas import ExtractedFeatures

class ProfileService:
    """
    对话式学生学习画像服务
    
    提供以下核心功能：
    1. 从对话中提取学习画像特征
    2. 动态更新学生画像
    3. 分析学习行为并更新画像
    """
    
    # 专业方向关键词映射
    MAJOR_KEYWORDS = {
        "计算机科学": ["计算机", "CS", "编程", "软件", "算法", "数据结构"],
        "人工智能": ["AI", "人工智能", "机器学习", "深度学习", "神经网络"],
        "数据科学": ["数据", "数据分析", "数据挖掘", "统计学", "Python"],
        "软件工程": ["软件工程", "开发", "代码", "项目", "架构"],
        "电子工程": ["电子", "电路", "硬件", "嵌入式", "芯片"],
        "自动化": ["自动化", "控制", "机器人", "系统"],
        "通信工程": ["通信", "网络", "信号", "5G", "物联网"],
        "数学": ["数学", "代数", "微积分", "线性代数", "概率"]
    }
    
    # 知识水平关键词映射
    KNOWLEDGE_LEVEL_KEYWORDS = {
        "beginner": ["初学者", "入门", "新手", "零基础", "刚开始", "不太懂"],
        "intermediate": ["有一定基础", "了解一些", "学过一点", "基础一般", "中等水平"],
        "advanced": ["精通", "熟练", "深入", "专家", "高级", "掌握很好"]
    }
    
    # 学习节奏关键词映射
    LEARNING_PACE_KEYWORDS = {
        "slow": ["慢", "仔细", "细致", "不着急", "循序渐进"],
        "normal": ["正常", "一般", "适中", "按部就班"],
        "fast": ["快", "快速", "高效", "加速", "尽快"]
    }
    
    # 学习风格关键词映射
    LEARNING_STYLE_KEYWORDS = {
        "visual": ["看", "视频", "图表", "图像", "视觉"],
        "auditory": ["听", "音频", "讲解", "听觉"],
        "kinesthetic": ["动手", "实践", "操作", "练习", "动觉"],
        "reading": ["阅读", "文字", "文档", "看书"]
    }
    
    # 难度偏好关键词映射
    DIFFICULTY_KEYWORDS = {
        "easy": ["简单", "入门", "基础"],
        "medium": ["中等", "适中", "一般"],
        "hard": ["难", "挑战", "高级", "深入"]
    }
    
    @staticmethod
    def extract_features_from_text(text: str) -> ExtractedFeatures:
        """
        从对话文本中提取学习画像特征
        
        :param text: 用户对话文本
        :return: 提取的特征对象
        """
        features = ExtractedFeatures()
        
        features.major = ProfileService._extract_major(text)
        features.knowledge_level = ProfileService._extract_knowledge_level(text)
        features.learning_pace = ProfileService._extract_learning_pace(text)
        features.strengths = ProfileService._extract_strengths(text)
        features.weaknesses = ProfileService._extract_weaknesses(text)
        features.learning_goals = ProfileService._extract_goals(text)
        features.interests = ProfileService._extract_interests(text)
        features.learning_preferences = ProfileService._extract_preferences(text)
        
        return features
    
    @staticmethod
    def _extract_major(text: str) -> Optional[str]:
        """从文本中提取专业方向"""
        for major, keywords in ProfileService.MAJOR_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    return major
        return None
    
    @staticmethod
    def _extract_knowledge_level(text: str) -> Optional[str]:
        """从文本中提取知识水平"""
        for level, keywords in ProfileService.KNOWLEDGE_LEVEL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    return level
        return None
    
    @staticmethod
    def _extract_learning_pace(text: str) -> Optional[str]:
        """从文本中提取学习节奏"""
        for pace, keywords in ProfileService.LEARNING_PACE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    return pace
        return None
    
    @staticmethod
    def _extract_strengths(text: str) -> List[str]:
        """从文本中提取擅长模块"""
        strengths = []
        strength_keywords = {
            "编程": ["编程", "代码", "写代码", "编程能力"],
            "数学": ["数学", "计算", "逻辑", "推导"],
            "算法": ["算法", "数据结构", "复杂度"],
            "英语": ["英语", "英文", "阅读英文"],
            "实践": ["实践", "动手", "项目经验"]
        }
        
        for strength, keywords in strength_keywords.items():
            for keyword in keywords:
                if keyword in text and "擅长" in text:
                    strengths.append(strength)
                    break
        
        return strengths if strengths else None
    
    @staticmethod
    def _extract_weaknesses(text: str) -> List[str]:
        """从文本中提取薄弱知识点"""
        weaknesses = []
        weakness_keywords = {
            "数学基础": ["数学", "高数", "微积分", "线性代数"],
            "编程能力": ["编程", "代码", "写代码"],
            "英语阅读": ["英语", "英文", "专业英语"],
            "时间管理": ["时间", "拖延", "计划"],
            "注意力": ["专注", "分心", "注意力"]
        }
        
        for weakness, keywords in weakness_keywords.items():
            for keyword in keywords:
                if keyword in text and ("薄弱" in text or "不好" in text or "不行" in text or "困难" in text):
                    weaknesses.append(weakness)
                    break
        
        return weaknesses if weaknesses else None
    
    @staticmethod
    def _extract_goals(text: str) -> List[str]:
        """从文本中提取学习目标"""
        goals = []
        goal_keywords = {
            "掌握机器学习": ["机器学习", "ML", "深度学习"],
            "找到工作": ["工作", "就业", "找工作"],
            "提升技能": ["提升", "进阶", "技能"],
            "考研": ["考研", "研究生", "升学"],
            "完成项目": ["项目", "实战", "完成"]
        }
        
        for goal, keywords in goal_keywords.items():
            for keyword in keywords:
                if keyword in text and ("想" in text or "目标" in text or "希望" in text):
                    goals.append(goal)
                    break
        
        return goals if goals else None
    
    @staticmethod
    def _extract_interests(text: str) -> List[str]:
        """从文本中提取兴趣领域"""
        interests = []
        interest_keywords = {
            "人工智能": ["AI", "人工智能", "机器人"],
            "数据科学": ["数据", "数据分析", "大数据"],
            "计算机视觉": ["CV", "图像", "视觉"],
            "自然语言处理": ["NLP", "自然语言", "文本"],
            "游戏开发": ["游戏", "Unity", "Unreal"]
        }
        
        for interest, keywords in interest_keywords.items():
            for keyword in keywords:
                if keyword in text and ("喜欢" in text or "兴趣" in text or "感兴趣" in text):
                    interests.append(interest)
                    break
        
        return interests if interests else None
    
    @staticmethod
    def _extract_preferences(text: str) -> List[str]:
        """从文本中提取学习偏好"""
        preferences = []
        preference_keywords = {
            "视频学习": ["视频", "看视频", "教程视频"],
            "阅读文档": ["文档", "阅读", "看书"],
            "实践项目": ["项目", "实践", "动手"],
            "在线课程": ["课程", "MOOC", "Coursera"],
            "小组学习": ["小组", "一起学", "讨论"]
        }
        
        for preference, keywords in preference_keywords.items():
            for keyword in keywords:
                if keyword in text and ("喜欢" in text or "偏好" in text or "倾向" in text):
                    preferences.append(preference)
                    break
        
        return preferences if preferences else None
    
    @staticmethod
    def update_profile_from_features(
        db: Session,
        student_id: int,
        features: ExtractedFeatures
    ) -> LearningProfile:
        """
        根据提取的特征更新学生画像
        
        :param db: 数据库会话
        :param student_id: 学生ID
        :param features: 提取的特征
        :return: 更新后的画像对象
        """
        profile = db.query(LearningProfile).filter(
            LearningProfile.student_id == student_id
        ).first()
        
        if not profile:
            profile = LearningProfile(student_id=student_id)
            db.add(profile)
        
        if features.major:
            profile.major = features.major
        
        if features.knowledge_level:
            profile.knowledge_level = features.knowledge_level
        
        if features.learning_pace:
            profile.learning_pace = features.learning_pace
        
        if features.strengths:
            profile.strengths = ProfileService._merge_lists(
                profile.strengths or [], features.strengths
            )
        
        if features.weaknesses:
            profile.weaknesses = ProfileService._merge_lists(
                profile.weaknesses or [], features.weaknesses
            )
        
        if features.learning_goals:
            profile.learning_goals = ProfileService._merge_lists(
                profile.learning_goals or [], features.learning_goals
            )
        
        if features.interests:
            profile.interests = ProfileService._merge_lists(
                profile.interests or [], features.interests
            )
        
        if features.learning_preferences:
            profile.learning_preferences = ProfileService._merge_lists(
                profile.learning_preferences or [], features.learning_preferences
            )
        
        profile.last_updated_at = datetime.now()
        
        db.commit()
        db.refresh(profile)
        
        return profile
    
    @staticmethod
    def _merge_lists(existing: List[str], new_items: List[str]) -> List[str]:
        """合并列表并去重"""
        combined = existing.copy()
        for item in new_items:
            if item not in combined:
                combined.append(item)
        return combined
    
    @staticmethod
    def update_profile_from_learning(
        db: Session,
        student_id: int,
        record: LearningRecord
    ) -> LearningProfile:
        """
        根据学习记录更新学生画像
        
        :param db: 数据库会话
        :param student_id: 学生ID
        :param record: 学习记录
        :return: 更新后的画像对象
        """
        profile = db.query(LearningProfile).filter(
            LearningProfile.student_id == student_id
        ).first()
        
        if not profile:
            profile = LearningProfile(student_id=student_id)
            db.add(profile)
        
        if record.score is not None:
            profile.knowledge_level = ProfileService._assess_knowledge_level(record.score)
        
        if record.progress >= 100 and record.resource_title:
            if profile.strengths is None:
                profile.strengths = []
            if record.resource_title not in profile.strengths:
                profile.strengths.append(record.resource_title)
        
        profile.last_updated_at = datetime.now()
        
        db.commit()
        db.refresh(profile)
        
        return profile
    
    @staticmethod
    def _assess_knowledge_level(score: int) -> str:
        """根据分数评估知识水平"""
        if score >= 90:
            return "advanced"
        elif score >= 70:
            return "intermediate"
        else:
            return "beginner"
    
    @staticmethod
    def analyze_profile(
        db: Session,
        student_id: int
    ) -> Dict[str, any]:
        """
        分析学生画像并生成建议
        
        :param db: 数据库会话
        :param student_id: 学生ID
        :return: 分析结果字典
        """
        profile = db.query(LearningProfile).filter(
            LearningProfile.student_id == student_id
        ).first()
        
        if not profile:
            return {
                "profile_summary": "该学生尚未建立学习画像",
                "recommendations": [],
                "improvement_suggestions": []
            }
        
        summary = ProfileService._generate_summary(profile)
        recommendations = ProfileService._generate_recommendations(profile)
        suggestions = ProfileService._generate_suggestions(profile)
        
        return {
            "profile_summary": summary,
            "recommendations": recommendations,
            "improvement_suggestions": suggestions
        }
    
    @staticmethod
    def _generate_summary(profile: LearningProfile) -> str:
        """生成画像摘要"""
        parts = []
        
        if profile.major:
            parts.append(f"专业方向：{profile.major}")
        
        level_map = {
            "beginner": "入门",
            "intermediate": "中级",
            "advanced": "高级"
        }
        parts.append(f"知识水平：{level_map.get(profile.knowledge_level, profile.knowledge_level)}")
        
        if profile.learning_goals:
            parts.append(f"学习目标：{', '.join(profile.learning_goals)}")
        
        if profile.strengths:
            parts.append(f"擅长领域：{', '.join(profile.strengths)}")
        
        if profile.weaknesses:
            parts.append(f"薄弱环节：{', '.join(profile.weaknesses)}")
        
        return "；".join(parts) if parts else "画像信息待完善"
    
    @staticmethod
    def _generate_recommendations(profile: LearningProfile) -> List[str]:
        """生成学习推荐"""
        recommendations = []
        
        if profile.knowledge_level == "beginner":
            recommendations.append("建议从基础课程开始学习")
        
        if profile.major == "人工智能":
            recommendations.append("推荐学习机器学习和深度学习课程")
        
        if profile.learning_pace == "slow":
            recommendations.append("建议合理安排学习时间，循序渐进")
        
        if profile.interests:
            recommendations.append(f"推荐关注{', '.join(profile.interests)}相关课程")
        
        return recommendations
    
    @staticmethod
    def _generate_suggestions(profile: LearningProfile) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        if profile.weaknesses:
            for weakness in profile.weaknesses:
                suggestions.append(f"加强{weakness}的学习")
        
        if profile.learning_style:
            suggestions.append(f"建议采用{profile.learning_style}学习方式")
        
        return suggestions