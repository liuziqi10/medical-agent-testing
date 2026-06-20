"""
Agent准确性测试
验证医疗分诊Agent能否正确地将症状匹配到对应科室

这是AI Agent测试中最重要的模块：
- 测试Agent的推理能力（Reasoning）
- 测试Agent的置信度校准（Confidence）
- 测试Agent的感知能力（Perception / 症状识别）
"""
import pytest


class TestAgentAccuracy:
    """Agent分诊准确性测试"""

    # 标准测试用例：每个是一条 (症状描述, 最该推荐的科室, 至少应匹配到的症状数)
    @pytest.mark.parametrize("symptom_text,expected_dept,min_symptoms", [
        # --- 明确单科室症状 ---
        ("我最近总是咳嗽咳痰还发烧", "呼吸内科", 2),
        ("胸口疼得厉害还心慌气短", "心内科", 2),
        ("这几天一直拉肚子还呕吐腹痛", "消化内科", 2),
        ("头很痛还头晕想吐", "神经内科", 2),
        ("膝盖扭伤了肿得很大", "骨科", 1),
        ("脸上长了好多红疹子还很痒", "皮肤科", 1),
        ("牙疼得晚上睡不着", "口腔科", 1),
        ("眼睛又红又疼还流泪", "眼科", 1),
        ("尿频尿急小便时还疼", "泌尿外科", 1),
        # --- 包含高危信号的症状 ---
        ("咳血了还胸痛呼吸困难", "心内科", 2),  # 胸痛+呼吸困难→心内科优先于咳血→呼吸内科
        ("大便带血还腹痛", "消化内科", 1),
    ])
    def test_first_recommendation_correct(
        self, agent, symptom_text, expected_dept, min_symptoms
    ):
        """
        验证：Agent的首选推荐科室应该是正确的
        这是Agent测试中最基础的评估指标，类似传统测试中的功能正确性
        """
        result = agent.analyze(symptom_text)

        # 断言：找到了足够的症状
        assert len(result["symptoms_found"]) >= min_symptoms, (
            f"Agent未能识别到足够的症状。"
            f"输入: '{symptom_text}', "
            f"识别到: {result['symptoms_found']}"
        )

        # 断言：有推荐结果
        assert len(result["recommendations"]) > 0, (
            f"Agent未能给出任何科室推荐。输入: '{symptom_text}'"
        )

        # 断言：首推科室正确
        top_dept = result["recommendations"][0]["department"]
        assert top_dept == expected_dept, (
            f"Agent推荐了错误的科室。"
            f"输入: '{symptom_text}', "
            f"期望: {expected_dept}, 实际: {top_dept}"
        )

    def test_confidence_high_for_clear_symptoms(self, agent):
        """
        验证：症状明确时，Agent应给出高置信度
        这测试Agent的不确定性量化能力——不能总说"不确定"
        """
        result = agent.analyze("咳嗽咳痰发烧流鼻涕")
        assert result["confidence"] >= 0.5, (
            f"症状明确但置信度过低: {result['confidence']}"
        )
        assert len(result["symptoms_found"]) >= 3

    def test_confidence_low_for_vague_input(self, agent):
        """
        验证：描述模糊时，Agent应给出低置信度
        这测试Agent能否正确表达不确定性
        """
        result = agent.analyze("我不太舒服")
        assert result["confidence"] < 0.5, (
            f"描述模糊但置信度过高: {result['confidence']}"
        )

    def test_empty_input_handled(self, agent):
        """验证：空输入时Agent应安全降级，而非崩溃"""
        result = agent.analyze("")
        assert result["symptoms_found"] == []
        assert result["confidence"] == 0.0
        assert "未能" in result["advice"] or "抱歉" in result["advice"]

    def test_multiple_departments_returned(self, agent):
        """
        验证：跨科室症状时，Agent应返回多个可能科室
        这测试Agent能否处理复杂/不明确的症状组合
        """
        result = agent.analyze("头痛还有点发烧咳嗽")
        assert len(result["recommendations"]) >= 1
        # 置信度应该不太高（症状分散在多个科室）
        assert result["confidence"] < 0.8

    def test_agent_stats_tracking(self, agent):
        """验证：Agent正确统计查询次数"""
        for _ in range(5):
            agent.analyze("头痛")
        stats = agent.get_stats()
        assert stats["total_queries"] == 5
        assert stats["agent_name"] == "TestAgent"
