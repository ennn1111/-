from .base_agent import BaseAgent
from typing import Dict, Any
import json

class AuditValidationAgent(BaseAgent):
    """
    审核校验智能体 - 内容纠错、防大模型幻觉、内容合规过滤
    负责对生成的学习资源进行质量审核和合规校验
    """
    
    def __init__(self):
        super().__init__(agent_name="审核校验智能体", agent_type="audit_validation")
        self.prompt_template = """
你是一位专业的教育内容审核专家。请对以下生成的学习资源进行全面审核。

待审核内容：
{content}

内容类型：{content_type}

请从以下几个维度进行审核：

1. 内容质量检查：
   - 准确性（accuracy）：信息是否正确无误
   - 完整性（completeness）：内容是否完整覆盖主题
   - 清晰性（clarity）：表达是否清晰易懂

2. 幻觉检测：检查是否存在虚构的信息、未经验证的断言、不合理的推断

3. 合规性检查：
   - 是否包含敏感内容
   - 是否涉及版权问题
   - 是否符合内容安全规范

请以JSON格式输出审核结果：
{
  "audit_result": "passed" 或 "rejected" 或 "needs_revision",
  "content_quality": {
    "accuracy": 0-100的分数,
    "completeness": 0-100的分数,
    "clarity": 0-100的分数
  },
  "hallucination_check": {
    "detected": true或false,
    "suspicious_points": ["可疑点1", "可疑点2", "..."]
  },
  "compliance_check": {
    "safe_content": true或false,
    "copyright_compliant": true或false,
    "sensitive_content": true或false
  },
  "suggestions": ["改进建议1", "改进建议2", "..."]
}

确保JSON格式正确。
"""
    
    def build_prompt(self, **kwargs) -> str:
        content = kwargs.get("content", "")
        content_type = kwargs.get("content_type", "document")
        return self.prompt_template.format(
            content=json.dumps(content, ensure_ascii=False) if isinstance(content, dict) else content,
            content_type=content_type
        )
    
    def parse_response(self, raw_response: str) -> Dict[str, Any]:
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            return {
                "audit_result": "needs_revision",
                "content_quality": {"accuracy": 0, "completeness": 0, "clarity": 0},
                "hallucination_check": {"detected": False, "suspicious_points": []},
                "compliance_check": {"safe_content": True, "copyright_compliant": True, "sensitive_content": False},
                "suggestions": ["解析失败，需要人工审核"]
            }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        prompt = self.build_prompt(**kwargs)
        raw_response = self.call_llm(prompt, temperature=0.2, max_tokens=1500)
        return self.parse_response(raw_response)