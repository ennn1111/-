from .base_agent import BaseAgent
from typing import Dict, Any
import json

class PathPlanningAgent(BaseAgent):
    """
    路径规划智能体 - 根据画像+知识库，生成专属学习路径
    负责根据学生画像和知识库内容，为学生规划个性化的学习路径
    """
    
    def __init__(self):
        super().__init__(agent_name="路径规划智能体", agent_type="path_planning")
        self.prompt_template = """
你是一位专业的学习路径规划师。请根据学生画像和知识库内容，为学生生成个性化的学习路径。

学生画像：
{profile_data}

知识库主题：
{knowledge_topics}

请输出以下内容：
1. 规划总结（plan_summary）：简要描述学习路径的整体设计思路
2. 学习路径（learning_path）：分阶段的学习计划，每个阶段包含：
   - stage: 阶段名称
   - duration: 预计时长
   - topics: 学习主题列表
   - resources: 推荐资源列表
3. 预计总时长（estimated_time）
4. 难度调整建议（difficulty_adjustment）

请以JSON格式输出，确保格式正确。
"""
    
    def build_prompt(self, **kwargs) -> str:
        profile_data = kwargs.get("profile_data", {})
        knowledge_topics = kwargs.get("knowledge_topics", [])
        return self.prompt_template.format(
            profile_data=json.dumps(profile_data, ensure_ascii=False),
            knowledge_topics=json.dumps(knowledge_topics, ensure_ascii=False)
        )
    
    def parse_response(self, raw_response: str) -> Dict[str, Any]:
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            return {
                "plan_summary": "解析失败",
                "learning_path": [],
                "estimated_time": "未知",
                "difficulty_adjustment": "适中",
                "raw_response": raw_response
            }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        prompt = self.build_prompt(**kwargs)
        raw_response = self.call_llm(prompt, temperature=0.5, max_tokens=2000)
        return self.parse_response(raw_response)