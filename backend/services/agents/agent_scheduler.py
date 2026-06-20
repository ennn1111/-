import asyncio
from typing import Dict, Any, List, Optional
import uuid
import json

class AgentScheduler:
    """
    智能体调度器 - 统一调度多个智能体协同工作
    负责任务分发、结果汇总、执行流程控制
    
    架构设计：
    1. 串行执行：画像分析 -> 路径规划 -> 资源生成 -> 审核校验
    2. 并行执行：多个资源生成智能体可以同时工作
    3. 容错机制：单个智能体失败不影响整体流程
    """
    
    def __init__(self):
        self.agents = {}
        self.task_registry = {}
    
    def register_agent(self, agent):
        """
        注册智能体到调度器
        :param agent: 智能体实例
        """
        self.agents[agent.agent_type] = agent
    
    async def execute_agent(self, agent_type: str, **kwargs) -> Dict[str, Any]:
        """
        执行单个智能体
        :param agent_type: 智能体类型
        :param kwargs: 智能体参数
        :return: 智能体执行结果
        """
        if agent_type not in self.agents:
            return {"error": f"智能体 {agent_type} 未注册"}
        
        try:
            agent = self.agents[agent_type]
            return await asyncio.to_thread(agent.execute, **kwargs)
        except Exception as e:
            return {"error": str(e)}
    
    async def parallel_execute(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        并行执行多个智能体任务
        :param tasks: 任务列表，每个任务包含 agent_type 和 kwargs
        :return: 所有任务的执行结果
        """
        coroutines = []
        for task in tasks:
            agent_type = task.get("agent_type")
            kwargs = task.get("kwargs", {})
            coroutines.append(self.execute_agent(agent_type, **kwargs))
        
        return await asyncio.gather(*coroutines)
    
    async def generate_personalized_resources(self, student_id: int, profile_data: Dict[str, Any], 
                                              topics: List[str]) -> Dict[str, Any]:
        """
        生成个性化学习资源的完整流程
        
        执行流程：
        1. 串行：画像分析智能体 -> 获取学习特征
        2. 串行：路径规划智能体 -> 生成学习路径
        3. 并行：文档生成智能体 xN -> 生成课程文档、思维导图
        4. 并行：练习生成智能体 xN -> 生成练习题、代码案例
        5. 串行：审核校验智能体 -> 审核所有生成内容
        
        :param student_id: 学生ID
        :param profile_data: 学生画像数据
        :param topics: 学习主题列表
        :return: 完整的生成结果
        """
        task_id = str(uuid.uuid4())
        self.task_registry[task_id] = {"status": "running", "progress": 0}
        
        result = {
            "task_id": task_id,
            "student_id": student_id,
            "status": "success",
            "steps": [],
            "resources": {},
            "audit_results": []
        }
        
        try:
            step1_result = await self.execute_agent(
                "profile_analysis",
                profile_data=profile_data
            )
            result["steps"].append({"step": "画像分析", "status": "completed", "data": step1_result})
            self.task_registry[task_id]["progress"] = 15
            
            learning_features = step1_result.get("learning_features", {})
            
            step2_result = await self.execute_agent(
                "path_planning",
                profile_data=profile_data,
                knowledge_topics=topics
            )
            result["steps"].append({"step": "路径规划", "status": "completed", "data": step2_result})
            self.task_registry[task_id]["progress"] = 30
            
            learning_path = step2_result.get("learning_path", [])
            all_topics = topics.copy()
            for stage in learning_path:
                all_topics.extend(stage.get("topics", []))
            all_topics = list(set(all_topics))[:3]
            
            parallel_tasks = []
            for topic in all_topics:
                parallel_tasks.append({
                    "agent_type": "document_generation",
                    "kwargs": {"topic": topic, "profile_data": profile_data, "output_type": "course_document"}
                })
                parallel_tasks.append({
                    "agent_type": "document_generation",
                    "kwargs": {"topic": topic, "profile_data": profile_data, "output_type": "mindmap"}
                })
                parallel_tasks.append({
                    "agent_type": "practice_generation",
                    "kwargs": {"topic": topic, "profile_data": profile_data, "output_type": "exercises"}
                })
                parallel_tasks.append({
                    "agent_type": "practice_generation",
                    "kwargs": {"topic": topic, "profile_data": profile_data, "output_type": "code_case"}
                })
            
            parallel_results = await self.parallel_execute(parallel_tasks)
            self.task_registry[task_id]["progress"] = 70
            
            documents = []
            mindmaps = []
            exercises = []
            code_cases = []
            
            for i, res in enumerate(parallel_results):
                if "document_type" in res and res["document_type"] == "course_document":
                    documents.append(res)
                elif "mindmap_type" in res:
                    mindmaps.append(res)
                elif "exercise_type" in res:
                    exercises.append(res)
                elif "code_type" in res:
                    code_cases.append(res)
            
            result["resources"]["documents"] = documents
            result["resources"]["mindmaps"] = mindmaps
            result["resources"]["exercises"] = exercises
            result["resources"]["code_cases"] = code_cases
            
            result["steps"].append({"step": "资源生成", "status": "completed", "count": len(parallel_results)})
            
            all_content = json.dumps(result["resources"], ensure_ascii=False)
            audit_result = await self.execute_agent(
                "audit_validation",
                content=all_content,
                content_type="learning_resources"
            )
            result["audit_results"] = audit_result
            result["steps"].append({"step": "审核校验", "status": "completed", "data": audit_result})
            self.task_registry[task_id]["progress"] = 100
            
            if audit_result.get("audit_result") != "passed":
                result["status"] = "needs_revision"
            
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
        
        self.task_registry[task_id]["status"] = result["status"]
        return result
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务状态
        :param task_id: 任务ID
        :return: 任务状态信息
        """
        return self.task_registry.get(task_id)
    
    def cancel_task(self, task_id: str) -> bool:
        """
        取消任务
        :param task_id: 任务ID
        :return: 是否取消成功
        """
        if task_id in self.task_registry:
            self.task_registry[task_id]["status"] = "cancelled"
            return True
        return False