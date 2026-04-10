"""
K线处理器模块

KLine Processor Module
负责K线数据的清洗（过滤停牌、标记涨跌停、移除价格异常）和包含合并处理。
"""

import logging
from typing import List, Tuple

from app.chan.models import RawCandle, MergedCandle, Direction

logger = logging.getLogger(__name__)


class KLineProcessor:
    """K线处理器：清洗原始K线数据并执行包含合并处理。

    清洗规则：
    - 过滤停牌数据（volume == 0）
    - 移除价格异常值（high < low）
    - 标记涨跌停（涨停：close == high 且涨幅 > 9.5%；跌停：close == low 且跌幅 < -9.5%）

    Attributes:
        limit_up_threshold: 涨停判定阈值（默认 9.5%）
        limit_down_threshold: 跌停判定阈值（默认 -9.5%）
    """

    def __init__(
        self,
        limit_up_threshold: float = 0.095,
        limit_down_threshold: float = -0.095,
    ) -> None:
        self.limit_up_threshold = limit_up_threshold
        self.limit_down_threshold = limit_down_threshold

    def clean(
        self, candles: List[RawCandle]
    ) -> Tuple[List[RawCandle], dict]:
        """清洗K线数据：过滤停牌、移除价格异常、标记涨跌停。

        Args:
            candles: 原始K线列表，按时间升序排列。

        Returns:
            Tuple of:
                - 清洗后的K线列表（已移除停牌和价格异常的K线）
                - 清洗报告字典，包含以下键：
                    - removed_count: 总共移除的K线数量
                    - suspended_count: 停牌（volume==0）移除数量
                    - anomaly_count: 价格异常（high<low）移除数量
                    - limit_up_count: 涨停标记数量
                    - limit_down_count: 跌停标记数量
        """
        if not candles:
            return [], {
                "removed_count": 0,
                "suspended_count": 0,
                "anomaly_count": 0,
                "limit_up_count": 0,
                "limit_down_count": 0,
            }

        suspended_count = 0
        anomaly_count = 0
        limit_up_count = 0
        limit_down_count = 0
        cleaned: List[RawCandle] = []

        for i, candle in enumerate(candles):
            # 1. 过滤停牌数据（volume == 0）
            if candle.volume == 0:
                suspended_count += 1
                logger.debug(
                    "Filtered suspended candle at index %d, timestamp=%s",
                    i,
                    candle.timestamp,
                )
                continue

            # 2. 移除价格异常值（high < low）
            if candle.high < candle.low:
                anomaly_count += 1
                logger.debug(
                    "Filtered anomaly candle at index %d, timestamp=%s "
                    "(high=%.4f < low=%.4f)",
                    i,
                    candle.timestamp,
                    candle.high,
                    candle.low,
                )
                continue

            # 3. 标记涨跌停（不移除，仅计数）
            if i > 0:
                prev_close = candles[i - 1].close
                if prev_close > 0:
                    price_change = (candle.close - prev_close) / prev_close

                    if (
                        candle.close == candle.high
                        and price_change > self.limit_up_threshold
                    ):
                        limit_up_count += 1
                        logger.debug(
                            "Limit-up candle at index %d, timestamp=%s, "
                            "change=%.2f%%",
                            i,
                            candle.timestamp,
                            price_change * 100,
                        )

                    if (
                        candle.close == candle.low
                        and price_change < self.limit_down_threshold
                    ):
                        limit_down_count += 1
                        logger.debug(
                            "Limit-down candle at index %d, timestamp=%s, "
                            "change=%.2f%%",
                            i,
                            candle.timestamp,
                            price_change * 100,
                        )

            cleaned.append(candle)

        removed_count = suspended_count + anomaly_count

        report = {
            "removed_count": removed_count,
            "suspended_count": suspended_count,
            "anomaly_count": anomaly_count,
            "limit_up_count": limit_up_count,
            "limit_down_count": limit_down_count,
        }

        logger.info(
            "K-line cleaning complete: %d input, %d output, "
            "%d removed (suspended=%d, anomaly=%d), "
            "limit_up=%d, limit_down=%d",
            len(candles),
            len(cleaned),
            removed_count,
            suspended_count,
            anomaly_count,
            limit_up_count,
            limit_down_count,
        )

        return cleaned, report

    def merge(self, candles: List[RawCandle]) -> List[MergedCandle]:
        """包含处理：合并存在包含关系的K线。

        按照缠论规则对清洗后的K线进行包含合并处理：
        - 包含关系：candle_a 包含 candle_b 当 a.high >= b.high 且 a.low <= b.low（或反之）
        - 上升趋势合并：取 max(high), max(low)
        - 下降趋势合并：取 min(high), min(low)
        - 自动跟踪趋势方向变化

        Args:
            candles: 清洗后的K线列表，按时间升序排列。

        Returns:
            合并后的 MergedCandle 列表，相邻元素之间不存在包含关系。
        """
        if not candles:
            return []

        if len(candles) == 1:
            c = candles[0]
            return [
                MergedCandle(
                    timestamp=c.timestamp,
                    high=c.high,
                    low=c.low,
                    start_index=0,
                    end_index=0,
                    direction=Direction.UP,
                )
            ]

        # Determine initial direction from first two candles
        if candles[1].high >= candles[0].high:
            direction = Direction.UP
        else:
            direction = Direction.DOWN

        # Initialize merged list with the first candle
        first = candles[0]
        merged: List[MergedCandle] = [
            MergedCandle(
                timestamp=first.timestamp,
                high=first.high,
                low=first.low,
                start_index=0,
                end_index=0,
                direction=direction,
            )
        ]

        for i in range(1, len(candles)):
            c = candles[i]
            last = merged[-1]

            # Check inclusion relationship (either direction)
            if self._has_inclusion(last, c):
                # Merge based on current trend direction
                if direction == Direction.UP:
                    new_high = max(last.high, c.high)
                    new_low = max(last.low, c.low)
                else:
                    new_high = min(last.high, c.high)
                    new_low = min(last.low, c.low)

                # Update the last merged candle in-place
                last.high = new_high
                last.low = new_low
                last.end_index = i
            else:
                # Update direction based on the relationship between c and last
                if c.high > last.high and c.low > last.low:
                    direction = Direction.UP
                elif c.high < last.high and c.low < last.low:
                    direction = Direction.DOWN
                # If neither condition is met, keep current direction

                merged.append(
                    MergedCandle(
                        timestamp=c.timestamp,
                        high=c.high,
                        low=c.low,
                        start_index=i,
                        end_index=i,
                        direction=direction,
                    )
                )

        logger.info(
            "K-line merge complete: %d input, %d output",
            len(candles),
            len(merged),
        )

        return merged

    @staticmethod
    def _has_inclusion(last: MergedCandle, candle: RawCandle) -> bool:
        """判断两根K线是否存在包含关系。

        包含关系：一根K线的高低点完全包含另一根的高低点。
        即 a.high >= b.high 且 a.low <= b.low，或反之。

        Args:
            last: 最后一根合并K线。
            candle: 当前待处理的原始K线。

        Returns:
            True 如果存在包含关系，否则 False。
        """
        # last includes candle
        if last.high >= candle.high and last.low <= candle.low:
            return True
        # candle includes last
        if candle.high >= last.high and candle.low <= last.low:
            return True
        return False


