from .base_agent import BaseAgent
from typing import Dict, Any
import json

class DocumentGenerationAgent(BaseAgent):
    """
    资源生成智能体1 - 生成课程文档、思维导图
    负责生成结构化的课程文档和思维导图类学习资源
    """
    
    def __init__(self):
        super().__init__(agent_name="文档生成智能体", agent_type="document_generation")
        self.prompt_template = """
你是一位专业的教育内容创作者。请根据学习主题和学生画像，生成高质量的学习文档或思维导图。

学习主题：{topic}

学生画像（用于调整内容难度和深度）：
{profile_data}

输出类型：{output_type}

请以JSON格式输出：

如果是课程文档（course_document）：
{
  "document_type": "course_document",
  "title": "文档标题",
  "content": "完整的Markdown格式文档内容",
  "sections": ["章节1", "章节2", "..."],
  "word_count": 字数
}

如果是思维导图（mindmap）：
{
  "mindmap_type": "concept_map",
  "title": "思维导图标题",
  "structure": {
    "中心主题": "主题名称",
    "分支1": {"名称": "分支名称", "子节点": ["子节点1", "子节点2", "..."]},
    "分支2": {"名称": "分支名称", "子节点": ["子节点1", "子节点2", "..."]}
  },
  "nodes_count": 节点数量
}

确保JSON格式正确。
"""
    
    def build_prompt(self, **kwargs) -> str:
        topic = kwargs.get("topic", "")
        profile_data = kwargs.get("profile_data", {})
        output_type = kwargs.get("output_type", "course_document")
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
                "document_type": "course_document",
                "title": "解析失败",
                "content": raw_response,
                "sections": [],
                "word_count": 0
            }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        prompt = self.build_prompt(**kwargs)
        raw_response = self.call_llm(prompt, temperature=0.7, max_tokens=3000)
        return self.parse_response(raw_response)