from typing import Dict
from .models import AnalysisMetrics
from .config import SCORE_WEIGHTS

class Scorer:
    def __init__(self, weights: Dict[str, float] = SCORE_WEIGHTS):
        self.weights = weights

    def calculate_final_score(self, metrics: AnalysisMetrics) -> float:
        score = (
            metrics.usability * self.weights.get("usability", 0) +
            metrics.style * self.weights.get("style", 0) +
            metrics.code_quality * self.weights.get("code_quality", 0) +
            metrics.color_harmony * self.weights.get("color_harmony", 0) +
            metrics.overall_look * self.weights.get("overall_look", 0)
        )
        return round(score, 2)
