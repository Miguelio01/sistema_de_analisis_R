from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class MetricValue:
    week: str  # L0W, L1W, etc.
    value: float

@dataclass
class OperationalMetric:
    name: str
    values: List[MetricValue]

@dataclass
class OperationalZone:
    country: str
    city: str
    name: str
    zone_type: str
    prioritization: str
    metrics: Dict[str, OperationalMetric]
