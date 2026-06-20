from .base_agent import BaseAgent
from typing import Dict, Any
import json

class PracticeGenerationAgent(BaseAgent):
    """
    资源生成智能体2 - 生成练习题、代码实操案例
    负责生成练习题和代码实操案例类学习资源
    """
    
    def __init__(self):
        super().__init__(agent_name="练习生成智能体", agent_type="practice_generation")
        self.prompt_template = """
你是一位专业的教育内容创作者。请根据学习主题和学生画像，生成高质量的练习题或代码实操案例。

学习主题：{topic}

学生画像（用于调整题目难度）：
{profile_data}

输出类型：{output_type}

请以JSON格式输出：

如果是练习题（exercises）：
{
  "exercise_type": "practice_questions",
  "topic": "主题名称",
  "questions": [
    {"type": "选择题", "question": "题目内容", "options": ["A. 选项", "B. 选项", "..."], "answer": "正确答案"},
    {"type": "填空题", "question": "题目内容", "answer": "答案"},
    {"type": "判断题", "question": "题目内容", "answer": "正确/错误"},
    {"type": "计算题", "question": "题目内容", "answer": "答案"}
  ],
  "difficulty": "难度等级",
  "solution_provided": true
}

如果是代码实操案例（code_case）：
{
  "code_type": "hands_on_case",
  "title": "案例标题",
  "language": "编程语言",
  "content": "完整的代码内容",
  "description": "案例描述",
  "output": "预期输出",
  "explained": true
}

确保JSON格式正确。
"""
    
    def build_prompt(self, **kwargs) -> str:
        topic = kwargs.get("topic", "")
        profile_data = kwargs.get("profile_data", {})
        output_type = kwargs.get("output_type", "exercises")
        return self.prompt_template.format(
            topic=topic,
            profile_data=json.dumps(profile_data, ensure_ascii=False),
            output_type=output_type
        )
    
    def parse_response(self, raw_response: str) -> Dict[str, Any]:
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            return {
                "exercise_type": "practice_questions",
                "topic": "解析失败",
                "questions": [],
                "difficulty": "medium",
                "solution_provided": true
            }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        prompt = self.build_prompt(**kwargs)
        raw_response = self.call_llm(prompt, temperature=0.6, max_tokens=3000)
        return self.parse_response(raw_response)