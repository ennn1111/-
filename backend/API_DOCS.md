# 对话式学生学习画像 API 文档

## 概述

本接口文档描述了【对话式学生学习画像】功能的所有API接口，用于支持学生学习画像的动态生成、更新和分析。

## 画像维度定义

| 维度 | 字段名 | 类型 | 说明 |
|------|--------|------|------|
| 专业方向 | major | String | 学生所学专业或研究方向 |
| 知识基础水平 | knowledge_level | String | 整体知识掌握程度（beginner/intermediate/advanced） |
| 学习目标 | learning_goals | List | 学生的学习目标列表 |
| 学习节奏 | learning_pace | String | 学习速度偏好（slow/normal/fast） |
| 擅长模块 | strengths | List | 学生擅长的知识领域 |
| 薄弱知识点 | weaknesses | List | 需要加强的知识点 |
| 学习偏好 | learning_preferences | List | 学习方式偏好 |
| 兴趣领域 | interests | List | 感兴趣的话题 |

## 接口列表

### 1. 对话式画像更新

**接口路径**: `POST /api/profile/chat`

**功能描述**: 接收用户对话，分析内容并更新学习画像

**请求体**:
```json
{
    "student_id": 1,
    "question": "我是计算机专业的学生，喜欢人工智能，想学习机器学习，我的数学基础比较薄弱",
    "conversation_context": []
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| student_id | int | 是 | 学生ID |
| question | string | 是 | 用户问题/对话文本 |
| conversation_context | list | 否 | 对话历史上下文 |

**响应体**:
```json
{
    "code": 200,
    "msg": "对话成功",
    "data": {
        "answer": "好的，我已了解您的情况...",
        "profile_updated": true,
        "extracted_features": {
            "major": "计算机科学",
            "knowledge_level": null,
            "learning_goals": ["掌握机器学习"],
            "learning_pace": null,
            "strengths": null,
            "weaknesses": ["数学基础"],
            "learning_preferences": null,
            "interests": ["人工智能"]
        },
        "tokens_used": 15
    }
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| answer | string | 智能助手回答 |
| profile_updated | bool | 画像是否更新 |
| extracted_features | object | 提取的特征 |
| tokens_used | int | 消耗的token数 |

---

### 2. 获取学生学习画像

**接口路径**: `GET /api/profile/{student_id}`

**功能描述**: 获取指定学生的学习画像信息

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| student_id | int | 是 | 学生ID |

**响应体**:
```json
{
    "code": 200,
    "msg": "查询成功",
    "data": {
        "id": 1,
        "student_id": 1,
        "major": "计算机科学",
        "knowledge_level": "beginner",
        "learning_goals": ["掌握机器学习"],
        "learning_pace": "normal",
        "strengths": ["编程"],
        "weaknesses": ["数学基础"],
        "learning_preferences": ["视频学习"],
        "interests": ["人工智能"],
        "learning_style": "visual",
        "daily_study_time": 60,
        "weekly_study_days": 5,
        "difficulty_level": "medium",
        "last_updated_at": "2024-01-15T10:30:00",
        "created_at": "2024-01-01T08:00:00",
        "updated_at": "2024-01-15T10:30:00"
    }
}
```

---

### 3. 更新学生学习画像

**接口路径**: `PUT /api/profile/{student_id}`

**功能描述**: 更新学生学习画像信息

**请求体**:
```json
{
    "major": "人工智能",
    "knowledge_level": "intermediate",
    "learning_goals": ["掌握深度学习", "找到工作"],
    "learning_pace": "normal",
    "strengths": ["编程", "算法"],
    "weaknesses": ["英语阅读"],
    "learning_preferences": ["视频学习", "实践项目"],
    "interests": ["计算机视觉"],
    "learning_style": "visual",
    "daily_study_time": 90,
    "weekly_study_days": 6,
    "difficulty_level": "medium"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| major | string | 否 | 专业方向 |
| knowledge_level | string | 否 | 知识水平 |
| learning_goals | list | 否 | 学习目标 |
| learning_pace | string | 否 | 学习节奏 |
| strengths | list | 否 | 擅长领域 |
| weaknesses | list | 否 | 薄弱环节 |
| learning_preferences | list | 否 | 学习偏好 |
| interests | list | 否 | 兴趣领域 |
| learning_style | string | 否 | 学习风格 |
| daily_study_time | int | 否 | 每日学习时间(分钟) |
| weekly_study_days | int | 否 | 每周学习天数 |
| difficulty_level | string | 否 | 难度偏好 |

---

### 4. 从文本提取特征

**接口路径**: `POST /api/profile/extract`

**功能描述**: 从文本中提取学习画像特征（单独调用，不更新数据库）

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| text | string | 是 | 需要分析的文本 |

**响应体**:
```json
{
    "code": 200,
    "msg": "提取成功",
    "data": {
        "major": "人工智能",
        "knowledge_level": "beginner",
        "learning_goals": null,
        "learning_pace": null,
        "strengths": null,
        "weaknesses": null,
        "learning_preferences": null,
        "interests": null
    }
}
```

---

### 5. 分析学习画像

**接口路径**: `POST /api/profile/{student_id}/analyze`

**功能描述**: 分析学生学习画像并生成建议

**请求体**:
```json
{
    "analysis_type": "full"
}
```

**响应体**:
```json
{
    "code": 200,
    "msg": "分析成功",
    "data": {
        "student_id": 1,
        "profile_summary": "专业方向：计算机科学；知识水平：中级；学习目标：掌握机器学习；擅长领域：编程；薄弱环节：数学基础",
        "recommendations": [
            "推荐学习机器学习和深度学习课程",
            "推荐关注人工智能相关课程"
        ],
        "improvement_suggestions": [
            "加强数学基础的学习"
        ]
    }
}
```

---

### 6. 获取画像更新历史

**接口路径**: `GET /api/profile/{student_id}/history`

**功能描述**: 获取学生的画像更新历史（通过对话记录）

**响应体**:
```json
{
    "code": 200,
    "msg": "查询成功",
    "data": [
        {
            "id": 1,
            "question": "我想学习人工智能",
            "answer": "好的，我已了解您的情况...",
            "extracted_features": {...},
            "created_at": "2024-01-15T10:30:00"
        }
    ]
}
```

---

### 7. 创建学习记录（自动更新画像）

**接口路径**: `POST /api/record/`

**功能描述**: 创建学习记录，并自动更新学生画像

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| student_id | int | 是 | 学生ID |

**请求体**:
```json
{
    "resource_id": 1,
    "resource_title": "机器学习入门",
    "record_type": "study",
    "duration": 3600,
    "progress": 80,
    "score": 85,
    "notes": "学习了监督学习部分"
}
```

**响应体**:
```json
{
    "code": 200,
    "msg": "创建成功",
    "data": {
        "record": {...},
        "profile_updated": true
    }
}
```

---

## 统一响应格式

所有接口返回统一格式：

```json
{
    "code": 200,
    "msg": "操作成功",
    "data": {...}
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| code | int | 状态码，200表示成功 |
| msg | string | 提示信息 |
| data | any | 返回的数据 |

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 404 | 资源不存在 |
| 400 | 请求参数错误 |
| 500 | 服务器内部错误 |

## 启动方式

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 访问API文档
# http://localhost:8000/docs
# http://localhost:8000/redoc
```