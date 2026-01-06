from dataclasses import dataclass, field
from typing import Optional

@dataclass
class AnalysisMetrics:
    usability: float = 0.0
    style: float = 0.0
    code_quality: float = 0.0
    color_harmony: float = 0.0
    overall_look: float = 0.0

@dataclass
class SiteResult:
    url: str
    id: Optional[int] = None
    metrics: AnalysisMetrics = field(default_factory=AnalysisMetrics)
    final_score: float = 0.0
    status: str = "unknown"
    error_message: Optional[str] = None

    def to_dict(self):
        return {
            "URL": self.url,
            "Usability": self.metrics.usability,
            "Style": self.metrics.style,
            "CodeQuality": self.metrics.code_quality,
            "ColorHarmony": self.metrics.color_harmony,
            "OverallLook": self.metrics.overall_look,
            "FinalScore": self.final_score,
            "Status": self.status
        }
