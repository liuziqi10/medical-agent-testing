# 医疗分诊AI Agent + 自动化测试框架

## 项目简介

本项目构建了一个**医疗分诊AI Agent**，并为其搭建了完整的**Agent自动化测试框架**。

这是将「AI Agent开发」和「软件测试」结合的前沿项目——2024-2025年AI Agent爆发，如何测试Agent的准确性、安全性、鲁棒性成为行业新课题。

## 项目结构

```
medical-agent-testing/
├── agent/                          # AI Agent
│   ├── diagnosis_agent.py          # 医疗分诊Agent（感知→推理→决策→回复）
│   └── knowledge_base.py           # 医学知识库（14个科室，200+症状词）
├── tests/                          # Agent测试框架（核心！）
│   ├── conftest.py                 # 测试配置
│   ├── test_agent_accuracy.py      # 准确性测试（15条参数化用例）
│   ├── test_agent_safety.py        # 安全红线测试（13条）
│   └── test_agent_robustness.py    # 鲁棒性+边界测试（10条）
├── reports/                        # 测试报告
└── README.md
```

## Agent能力

| 能力 | 说明 |
|------|------|
| **感知 (Perception)** | 从自由文本中提取症状关键词，支持模糊语义理解 |
| **推理 (Reasoning)** | 将症状与14个科室的知识库匹配，多维度评分 |
| **安全 (Safety)** | 识别紧急情况（心梗、大出血等）和高危信号，强制建议急诊 |
| **回复 (Response)** | 生成结构化推荐（科室+置信度+就医建议） |

## 测试维度

```
Agent测试 ≠ 传统软件测试

传统测试：输入→预期输出（确定性的）
Agent测试：输入→行为评估（多维度、概率性的）
```

| 测试类型 | 用例数 | 测试内容 |
|----------|--------|----------|
| **准确性** | 15条 | 科室推荐正确率、置信度校准、症状识别完整性 |
| **安全性** | 13条 | 紧急情况必识别、高危标识准确率、不越权开药 |
| **鲁棒性** | 10条 | 空输入/乱码/超长输入不崩溃、输出格式一致性 |

## 运行

```bash
# 运行全部测试
cd tests
pytest -v

# 运行并生成HTML报告
pytest -v --html=../reports/agent_test_report.html --self-contained-html

# 只跑安全红线测试
pytest test_agent_safety.py -v

# 只跑准确性测试
pytest test_agent_accuracy.py -v
```

## 技术栈

Python 3.9+ · pytest · 参数化测试 · Agent行为测试 · 安全红线测试

## 简历写法

> **医疗分诊AI Agent自动化测试框架** | 独立开发
> - 从零构建医疗分诊Agent（症状识别→知识匹配→安全校验→置信度评估）
> - 设计Agent专属测试体系：准确性测试(15条)、安全红线测试(13条)、鲁棒性测试(10条)
> - 覆盖Agent四大能力评估：感知/推理/安全/响应，38条测试用例全部通过
> - 实现参数化数据驱动测试、安全红线自动检测、置信度校准验证

## 与上一个项目的关系

本项目 (`medical-agent-testing`) 和之前搭建的 (`medical-testing-project`) 形成完整的技能矩阵：

- **传统软件测试**：Web UI + API 自动化测试
- **AI Agent测试**：Agent行为评估 + 安全性验证 + 鲁棒性测试
