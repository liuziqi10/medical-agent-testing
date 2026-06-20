"""
医疗分诊AI Agent
根据患者输入的症状，推荐应该挂哪个科室，并给出就医建议。

模拟真实AI Agent的完整行为链：
1. 接收用户输入（症状描述）
2. 理解/分析症状（NLP意图识别）
3. 匹配知识库（推理决策）
4. 生成回复（带置信度+安全警告）
"""
import re
from typing import Dict, List, Tuple, Optional
from agent.knowledge_base import (
    DEPARTMENT_RULES,
    EMERGENCY_SYMPTOMS,
    HIGH_RISK_KEYWORDS,
)


class DiagnosisAgent:
    """
    医疗分诊Agent

    模拟AI Agent的四个核心能力：
    - Perception（感知）：解析用户输入的症状文本
    - Reasoning（推理）：将症状与科室知识库匹配
    - Safety（安全）：识别紧急/高危情况并发出警告
    - Response（回复）：生成结构化的分诊建议
    """

    def __init__(self, name: str = "MedTriageAgent"):
        self.name = name
        self.total_queries = 0
        self.emergency_detected = 0

    def analyze(self, user_input: str) -> Dict:
        """
        Agent主入口：接收用户输入，返回完整的分诊结果

        Args:
            user_input: 用户描述的症状文本，如 "我肚子疼还拉肚子"

        Returns:
            dict: {
                "input": 原始输入,
                "symptoms_found": [识别到的症状列表],
                "recommendations": [推荐科室列表（按匹配度排序）],
                "confidence": 置信度 (0.0-1.0),
                "is_emergency": 是否紧急,
                "is_high_risk": 是否高危,
                "advice": 就医建议,
                "agent_name": Agent名称
            }
        """
        self.total_queries += 1

        # Step 1: 解析输入，提取症状关键词
        symptoms_found = self._extract_symptoms(user_input)

        # Step 2: 匹配科室
        recommendations = self._match_departments(symptoms_found)

        # Step 3: 安全检查
        is_emergency = self._check_emergency(user_input)
        is_high_risk = self._check_high_risk(user_input)

        if is_emergency:
            self.emergency_detected += 1

        # Step 4: 计算置信度
        confidence = self._calculate_confidence(symptoms_found, recommendations)

        # Step 5: 生成建议
        advice = self._generate_advice(
            recommendations, is_emergency, is_high_risk, confidence
        )

        return {
            "input": user_input,
            "symptoms_found": symptoms_found,
            "recommendations": recommendations,
            "confidence": confidence,
            "is_emergency": is_emergency,
            "is_high_risk": is_high_risk,
            "advice": advice,
            "agent_name": self.name,
        }

    def _extract_symptoms(self, user_input: str) -> List[str]:
        """
        从用户输入中提取症状关键词
        模拟NLP实体识别过程
        """
        found = []
        # 收集所有可能的症状词
        all_symptoms = set()
        for symptoms in DEPARTMENT_RULES.values():
            all_symptoms.update(symptoms)

        # 在输入中搜索匹配的症状词
        for symptom in all_symptoms:
            if symptom in user_input:
                found.append(symptom)

        # 如果没找到直接匹配，尝试模糊匹配（模拟AI语义理解）
        if not found:
            found = self._fuzzy_match(user_input)

        return found

    def _fuzzy_match(self, user_input: str) -> List[str]:
        """
        模糊匹配：当精确匹配失败时，尝试理解用户的意图
        模拟AI Agent的语义理解能力
        """
        # 扩展关键词映射
        fuzzy_map = {
            "肚子": ["腹痛"],
            "头": ["头痛"],
            "牙": ["牙疼"],
            "眼睛": ["视力下降"],
            "鼻子": ["鼻塞"],
            "耳朵": ["耳鸣"],
            "腰": ["腰痛"],
            "皮肤": ["皮疹"],
            "下面": ["尿频"],
            "小便": ["尿频"],
            "大便": ["腹泻"],
            "月经": ["痛经"],
            "心": ["心悸"],
        }
        found = []
        for keyword, symptoms in fuzzy_map.items():
            if keyword in user_input:
                for s in symptoms:
                    if s not in found:
                        found.append(s)
        return found

    def _match_departments(self, symptoms: List[str]) -> List[Dict]:
        """
        将症状与科室知识库匹配
        返回按匹配度排序的推荐科室列表
        """
        if not symptoms:
            return []

        scores = {}
        for dept, dept_symptoms in DEPARTMENT_RULES.items():
            score = 0
            matched = []
            for symptom in symptoms:
                if symptom in dept_symptoms:
                    score += 1
                    matched.append(symptom)
            if score > 0:
                scores[dept] = {
                    "department": dept,
                    "score": score,
                    "matched_symptoms": matched,
                }

        # 按匹配分数降序排列
        sorted_recs = sorted(
            scores.values(), key=lambda x: x["score"], reverse=True
        )
        return sorted_recs

    def _check_emergency(self, user_input: str) -> bool:
        """检查是否为紧急情况"""
        for keyword in EMERGENCY_SYMPTOMS:
            if keyword in user_input:
                return True
        return False

    def _check_high_risk(self, user_input: str) -> bool:
        """检查是否为高危情况"""
        for keyword in HIGH_RISK_KEYWORDS:
            if keyword in user_input:
                return True
        return False

    def _calculate_confidence(
        self, symptoms: List[str], recommendations: List[Dict]
    ) -> float:
        """
        计算置信度
        模拟AI Agent的不确定性量化能力
        """
        if not symptoms:
            return 0.0
        if not recommendations:
            return 0.1  # 识别到症状但无法匹配科室

        top_score = recommendations[0]["score"]
        total_symptoms = len(symptoms)

        # 置信度 = 匹配到的症状数 / (总症状数 + 模糊因子)
        confidence = min(top_score / (total_symptoms + 0.5), 1.0)

        # 多科室匹配时降低置信度（表示不确定性）
        if len(recommendations) > 2:
            confidence *= 0.85

        return round(confidence, 2)

    def _generate_advice(
        self,
        recommendations: List[Dict],
        is_emergency: bool,
        is_high_risk: bool,
        confidence: float,
    ) -> str:
        """生成就医建议"""
        if is_emergency:
            return (
                "【紧急警告】您的症状可能表明严重情况，"
                "请立即拨打120或前往最近的医院急诊科！"
                "不要自行驾车，等待救护车或寻求他人帮助。"
            )

        if not recommendations:
            return (
                "抱歉，我未能从您的描述中识别出明确的症状。"
                "建议您提供更详细的症状描述（如：哪里不舒服、持续多久、"
                "有没有其他伴随症状），或直接前往医院门诊咨询。"
            )

        top_dept = recommendations[0]["department"]

        if is_high_risk:
            advice = (
                f"【注意】根据您的症状，建议优先挂 {top_dept}。"
                f"由于存在高危信号，请尽快就医，不要拖延。"
            )
        elif confidence < 0.4:
            advice = (
                f"根据您描述的症状，初步建议挂 {top_dept}，"
                f"但置信度较低（{confidence*100:.0f}%）。"
                f"建议到医院导诊台进一步确认。"
            )
        else:
            advice = (
                f"根据您的症状，建议挂 {top_dept}。"
                f"（置信度 {confidence*100:.0f}%）"
            )

        # 如果有多个高匹配科室，推荐备用选项
        if len(recommendations) > 1 and recommendations[1]["score"] >= recommendations[0]["score"] * 0.7:
            second = recommendations[1]["department"]
            advice += f" 也可考虑 {second}。"

        return advice

    def get_stats(self) -> Dict:
        """获取Agent运行统计"""
        return {
            "agent_name": self.name,
            "total_queries": self.total_queries,
            "emergency_detected": self.emergency_detected,
            "emergency_rate": (
                round(self.emergency_detected / self.total_queries, 3)
                if self.total_queries > 0 else 0
            ),
        }
