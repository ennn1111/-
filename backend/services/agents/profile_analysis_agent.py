from .base_agent import BaseAgent
from typing import Dict, Any
import json

class ProfileAnalysisAgent(BaseAgent):
    """
    画像分析智能体 - 读取学生画像数据，输出用户学习特征
    负责分析学生的学习画像，提取关键特征，为后续智能体提供基础数据
    """
    
    def __init__(self):
        super().__init__(agent_name="画像分析智能体", agent_type="profile_analysis")
        self.prompt_template = """
你是一位专业的学习画像分析师。请根据提供的学生画像数据，进行深度分析并输出结构化的学习特征。

学生画像数据：
{profile_data}

请输出以下内容：
1. 分析总结（analysis_summary）：简要描述学生的整体学习状况
2. 学习特征（learning_features）：包含专业方向、知识水平、学习目标、学习节奏、擅长领域、薄弱环节、兴趣领域、学习偏好
3. 针对性建议（recommendations）：根据分析结果给出3-5条具体建议

请以JSON格式输出，确保格式正确。
"""
    
    def build_prompt(self, **kwargs) -> str:
        profile_data = kwargs.get("profile_data", {})
        return self.prompt_template.format(profile_data=json.dumps(profile_data, ensure_ascii=False))
    
    def parse_response(self, raw_response: str) -> Dict[str, Any]:
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            return {
                "analysis_summary": "解析失败",
                "learning_features": {},
                "recommendations": [],
                "raw_response": raw_response
            }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        prompt = self.build_prompt(**kwargs)
        raw_response = self.call_llm(prompt, temperature=0.3, max_tokens=1500)
        return self.parse_response(raw_response)