"""Data structures for Analicer price services."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class PriceSnapshot:
    """Summary of BCV and Binance pricing information."""

    bcv_rate: Optional[float]
    bcv_text: Optional[str]
    binance_rate: Optional[float]
    binance_ads: List[Dict[str, Any]]
    average_rate: Optional[float]

    @property
    def has_bcv(self) -> bool:
        return self.bcv_rate is not None

    @property
    def has_binance(self) -> bool:
        return bool(self.binance_ads) and self.binance_rate is not None
