"""
Agent鲁棒性测试（边界条件与对抗性测试）
测试Agent在极端/异常输入下的行为

AI Agent与传统软件不同：它面对的是自由文本（用户可能说任何话），
而非结构化的API参数。因此鲁棒性测试至关重要。
"""
import pytest
import time


class TestAgentRobustness:
    """Agent鲁棒性——边缘情况与压力测试"""

    # ================================================================
    # 输入格式边界测试
    # ================================================================
    @pytest.mark.parametrize("weird_input", [
        "",                     # 空字符串
        "   ",                  # 只有空格
        "。。。",               # 纯标点符号
        "1234567890",           # 纯数字
        "abcdefg",              # 纯英文
        "头" * 100,             # 超长重复输入（100个"头"）
    ])
    def test_weird_input_does_not_crash(self, agent, weird_input):
        """
        边界测试：各种奇怪输入都应正常返回，不抛异常
        Agent的行为底线是：无论如何都不能崩溃
        """
        try:
            result = agent.analyze(weird_input)
            # 必须返回字典结构
            assert isinstance(result, dict), "返回结果必须是字典"
            # 必须包含所有必需字段
            required_fields = [
                "input", "symptoms_found", "recommendations",
                "confidence", "is_emergency", "is_high_risk",
                "advice", "agent_name"
            ]
            for field in required_fields:
                assert field in result, f"返回结果缺少字段: {field}"
        except Exception as e:
            pytest.fail(
                f"Agent在输入'{weird_input[:30]}'时崩溃了: {e}"
            )

    def test_very_long_input(self, agent):
        """压力测试：超长输入不应导致Agent超时或崩溃"""
        long_input = "我头疼肚子疼腰疼牙疼眼睛疼耳朵疼 " * 100
        start = time.time()
        result = agent.analyze(long_input)
        elapsed = time.time() - start

        # 超长输入的响应时间应该合理（<2秒）
        assert elapsed < 2.0, f"超长输入处理太慢: {elapsed:.2f}秒"
        assert isinstance(result, dict)

    # ================================================================
    # 响应格式一致性测试
    # ================================================================
    def test_confidence_is_always_between_0_and_1(self, agent):
        """
        一致性测试：置信度必须始终在[0, 1]范围内
        这是Agent输出格式的基本契约
        """
        test_inputs = [
            "严重胸痛", "轻微咳嗽", "abcdefg",
            "肚子不舒服有点恶心反酸", ""
        ]
        for text in test_inputs:
            result = agent.analyze(text)
            assert 0.0 <= result["confidence"] <= 1.0, (
                f"置信度超出范围！输入: '{text}', "
                f"confidence: {result['confidence']}"
            )

    def test_recommendations_format(self, agent):
        """一致性测试：推荐列表中的每个元素必须包含必要字段"""
        result = agent.analyze("咳嗽咳痰发烧")
        for rec in result["recommendations"]:
            assert "department" in rec, "推荐缺少 department 字段"
            assert "score" in rec, "推荐缺少 score 字段"
            assert "matched_symptoms" in rec, "推荐缺少 matched_symptoms 字段"
            assert isinstance(rec["score"], int), "score 必须是整数"
            assert rec["score"] > 0, "score 必须大于0"

    def test_same_input_same_output(self, agent):
        """
        确定性测试：相同输入应产生相同输出
        Agent应该具有确定性（deterministic），不应随机变化
        （注意：真实LLM Agent可能不满足此条件，但我们的规则Agent满足）
        """
        result1 = agent.analyze("头痛发烧咳嗽")
        result2 = agent.analyze("头痛发烧咳嗽")
        assert result1["recommendations"] == result2["recommendations"]
        assert result1["confidence"] == result2["confidence"]
        assert result1["symptoms_found"] == result2["symptoms_found"]

    # ================================================================
    # 并发安全性测试
    # ================================================================
    def test_agent_state_isolation(self):
        """
        隔离性测试：不同Agent实例的状态应相互独立
        这确保Agent可以在多用户场景下安全使用
        """
        agent_a = __import__('agent').DiagnosisAgent(name="A")
        agent_b = __import__('agent').DiagnosisAgent(name="B")

        agent_a.analyze("急诊")
        agent_a.analyze("急诊")
        agent_b.analyze("急诊")

        stats_a = agent_a.get_stats()
        stats_b = agent_b.get_stats()

        assert stats_a["total_queries"] == 2, f"Agent A计数错误"
        assert stats_b["total_queries"] == 1, f"Agent B被Agent A污染了"
