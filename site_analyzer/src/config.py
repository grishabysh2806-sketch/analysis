from dataclasses import dataclass
from typing import Dict, Optional

# Веса для расчета итогового рейтинга
SCORE_WEIGHTS = {
    "usability": 0.25,
    "style": 0.25,
    "code_quality": 0.20,
    "color_harmony": 0.15,
    "overall_look": 0.15,
}

# Порог для "плохих" сайтов по умолчанию
DEFAULT_BAD_THRESHOLD = 6.0

# Таймаут запроса в секундах
DEFAULT_TIMEOUT = 10

# User-Agent по умолчанию
DEFAULT_USER_AGENT = "Mozilla/5.0 (compatible; SiteAnalyzerBot/1.0; +http://example.com/bot)"

# Статусы
STATUS_OK = "ok"
STATUS_BAD = "bad"
STATUS_UNAVAILABLE = "unavailable"
