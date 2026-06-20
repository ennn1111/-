"""
大模型内容安全模块

提供以下功能：
1. 内容防幻觉检测
2. 学术内容合规性过滤
3. 敏感词过滤
4. 内容质量评估
"""

import re
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class ContentSafetyChecker:
    """内容安全检查器"""
    
    def __init__(self):
        # 敏感词列表（示例，实际应用中应从配置或数据库加载）
        self.sensitive_words = [
            # 政治敏感词
            # 暴力词汇
            # 色情词汇
            # 其他违规内容
        ]
        
        # 学术规范关键词
        self.academic_keywords = [
            "研究", "实验", "数据", "分析", "结论",
            "理论", "方法", "结果", "讨论", "参考文献"
        ]
        
        # 幻觉检测模式
        self.hallucination_patterns = [
            r"我确信.*",  # 过度自信
            r"百分之百.*",  # 绝对化表述
            r"没有任何.*",  # 绝对否定
            r"所有.*都是.*",  # 过度概括
        ]
    
    def check_content(self, content: str) -> Dict:
        """
        检查内容安全性
        
        返回: {
            "is_safe": bool,
            "issues": List[str],
            "warnings": List[str],
            "score": float
        }
        """
        result = {
            "is_safe": True,
            "issues": [],
            "warnings": [],
            "score": 100.0
        }
        
        # 1. 敏感词检查
        sensitive_result = self._check_sensitive_words(content)
        if sensitive_result["found"]:
            result["is_safe"] = False
            result["issues"].append(f"包含敏感词: {', '.join(sensitive_result['words'])}")
            result["score"] -= 50
        
        # 2. 幻觉检测
        hallucination_result = self._check_hallucination(content)
        if hallucination_result["has_hallucination"]:
            result["warnings"].append("内容可能存在过度自信或不准确表述")
            result["score"] -= 20
        
        # 3. 学术规范检查
        academic_result = self._check_academic_compliance(content)
        if academic_result["compliance_score"] < 0.5:
            result["warnings"].append("内容学术规范性较低，建议补充依据")
            result["score"] -= 10
        
        # 确保分数在0-100之间
        result["score"] = max(0, min(100, result["score"]))
        
        return result
    
    def _check_sensitive_words(self, content: str) -> Dict:
        """检查敏感词"""
        found_words = []
        for word in self.sensitive_words:
            if word in content:
                found_words.append(word)
        
        return {
            "found": len(found_words) > 0,
            "words": found_words
        }
    
    def _check_hallucination(self, content: str) -> Dict:
        """检测幻觉内容"""
        has_hallucination = False
        matched_patterns = []
        
        for pattern in self.hallucination_patterns:
            matches = re.findall(pattern, content)
            if matches:
                has_hallucination = True
                matched_patterns.extend(matches)
        
        return {
            "has_hallucination": has_hallucination,
            "patterns": matched_patterns
        }
    
    def _check_academic_compliance(self, content: str) -> Dict:
        """检查学术规范"""
        # 计算学术关键词密度
        keyword_count = sum(1 for kw in self.academic_keywords if kw in content)
        total_words = len(content)
        
        # 简单的合规性评分
        compliance_score = min(1.0, keyword_count / 5) if total_words > 0 else 0
        
        return {
            "compliance_score": compliance_score,
            "keyword_count": keyword_count
        }
    
    def filter_content(self, content: str) -> str:
        """过滤敏感内容"""
        filtered_content = content
        
        # 替换敏感词
        for word in self.sensitive_words:
            if word in filtered_content:
                filtered_content = filtered_content.replace(word, "***")
        
        return filtered_content


class HallucinationDetector:
    """幻觉检测器"""
    
    def __init__(self):
        # 不确定性表达
        self.uncertainty_phrases = [
            "可能", "也许", "大概", "通常", "一般",
            "据我所知", "根据现有知识", "理论上"
        ]
        
        # 需要验证的表述
        self.needs_verification = [
            r"\d+%",  # 百分比数据
            r"\d+年",  # 年份
            r"第\d+次",  # 次数
            r"全球首个",  # 首创声明
            r"唯一",  # 唯一性声明
        ]
    
    def detect(self, content: str) -> Dict:
        """
        检测幻觉内容
        
        返回: {
            "risk_level": str,  # low, medium, high
            "issues": List[str],
            "suggestions": List[str]
        }
        """
        issues = []
        suggestions = []
        risk_score = 0
        
        # 检查不确定性表达
        has_uncertainty = any(phrase in content for phrase in self.uncertainty_phrases)
        if not has_uncertainty and len(content) > 100:
            issues.append("内容缺乏不确定性表达，可能过于绝对")
            suggestions.append("建议添加'可能'、'通常'等限定词")
            risk_score += 20
        
        # 检查需要验证的数据
        for pattern in self.needs_verification:
            matches = re.findall(pattern, content)
            if matches:
                issues.append(f"包含需要验证的数据: {matches}")
                suggestions.append("建议提供数据来源或参考文献")
                risk_score += 15
        
        # 确定风险等级
        if risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 25:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return {
            "risk_level": risk_level,
            "issues": issues,
            "suggestions": suggestions,
            "risk_score": risk_score
        }
    
    def add_uncertainty_markers(self, content: str) -> str:
        """添加不确定性标记"""
        # 在绝对化表述前添加限定词
        absolute_patterns = [
            (r"是(.+)", r"可能是\1"),
            (r"会(.+)", r"可能会\1"),
            (r"一定(.+)", r"很可能\1"),
        ]
        
        modified_content = content
        for pattern, replacement in absolute_patterns:
            modified_content = re.sub(pattern, replacement, modified_content, count=1)
        
        return modified_content


class AcademicContentValidator:
    """学术内容验证器"""
    
    def __init__(self):
        # 学科领域关键词
        self.domain_keywords = {
            "计算机科学": ["算法", "数据结构", "编程", "软件", "系统"],
            "数学": ["函数", "方程", "证明", "定理", "公式"],
            "物理": ["力学", "电磁", "量子", "相对论", "能量"],
            "化学": ["分子", "反应", "化学键", "元素", "化合物"],
            "生物": ["细胞", "基因", "进化", "生态", "蛋白质"]
        }
        
        # 常见学术错误模式
        self.error_patterns = [
            r"不可能错误",  # 过于绝对
            r"完全正确",  # 过于绝对
            r"众所周知",  # 缺乏引用
        ]
    
    def validate(self, content: str, domain: str = None) -> Dict:
        """
        验证学术内容
        
        返回: {
            "is_valid": bool,
            "domain": str,
            "issues": List[str],
            "references_needed": List[str]
        }
        """
        result = {
            "is_valid": True,
            "domain": domain,
            "issues": [],
            "references_needed": []
        }
        
        # 检测学科领域
        if not domain:
            result["domain"] = self._detect_domain(content)
        
        # 检查学术错误模式
        for pattern in self.error_patterns:
            if re.search(pattern, content):
                result["issues"].append(f"发现不恰当表述: {pattern}")
                result["is_valid"] = False
        
        # 检查是否需要引用
        if any(kw in content for kw in ["研究显示", "实验证明", "数据表明"]):
            result["references_needed"].append("内容包含研究结论，需要添加参考文献")
        
        return result
    
    def _detect_domain(self, content: str) -> str:
        """检测内容所属学科领域"""
        domain_scores = {}
        
        for domain, keywords in self.domain_keywords.items():
            score = sum(1 for kw in keywords if kw in content)
            domain_scores[domain] = score
        
        if domain_scores:
            max_domain = max(domain_scores, key=domain_scores.get)
            if domain_scores[max_domain] > 0:
                return max_domain
        
        return "通用"


class ContentModerator:
    """内容审核器"""
    
    def __init__(self):
        self.safety_checker = ContentSafetyChecker()
        self.hallucination_detector = HallucinationDetector()
        self.academic_validator = AcademicContentValidator()
    
    def moderate(self, content: str, context: Dict = None) -> Dict:
        """
        综合内容审核
        
        返回: {
            "approved": bool,
            "filtered_content": str,
            "safety_result": Dict,
            "hallucination_result": Dict,
            "academic_result": Dict,
            "overall_score": float
        }
        """
        # 1. 安全检查
        safety_result = self.safety_checker.check_content(content)
        
        # 2. 幻觉检测
        hallucination_result = self.hallucination_detector.detect(content)
        
        # 3. 学术验证
        academic_result = self.academic_validator.validate(content)
        
        # 过滤内容
        filtered_content = self.safety_checker.filter_content(content)
        
        # 如果幻觉风险高，添加不确定性标记
        if hallucination_result["risk_level"] == "high":
            filtered_content = self.hallucination_detector.add_uncertainty_markers(filtered_content)
        
        # 计算综合评分
        overall_score = (
            safety_result["score"] * 0.5 +
            (100 - hallucination_result["risk_score"]) * 0.3 +
            (100 if academic_result["is_valid"] else 50) * 0.2
        )
        
        # 决定是否批准
        approved = (
            safety_result["is_safe"] and
            hallucination_result["risk_level"] != "high" and
            academic_result["is_valid"]
        )
        
        return {
            "approved": approved,
            "filtered_content": filtered_content,
            "safety_result": safety_result,
            "hallucination_result": hallucination_result,
            "academic_result": academic_result,
            "overall_score": overall_score
        }


# 全局内容审核器实例
content_moderator = ContentModerator()


def moderate_llm_response(content: str, context: Dict = None) -> Tuple[bool, str, Dict]:
    """
    审核LLM响应内容
    
    返回: (is_approved, filtered_content, moderation_result)
    """
    result = content_moderator.moderate(content, context)
    
    logger.info(f"Content moderation: approved={result['approved']}, score={result['overall_score']}")
    
    return result["approved"], result["filtered_content"], result


def validate_academic_content(content: str, domain: str = None) -> Dict:
    """验证学术内容"""
    return content_moderator.academic_validator.validate(content, domain)


def check_content_safety(content: str) -> Dict:
    """检查内容安全性"""
    return content_moderator.safety_checker.check_content(content)
