"""
分型识别器模块

Fractal Detector Module
负责在合并K线序列中识别顶分型和底分型，支持全量识别和增量识别。
"""

import logging
from typing import List

from app.chan.models import MergedCandle, Fractal, FractalType

logger = logging.getLogger(__name__)


class FractalDetector:
    """分型识别器：在合并K线序列中识别顶分型和底分型。

    使用滑动窗口（窗口大小3）遍历合并K线序列：
    - 顶分型：中间K线的最高价高于左右两根，且最低价高于左右两根
    - 底分型：中间K线的最低价低于左右两根，且最高价低于左右两根

    支持全量识别和增量识别两种模式。
    """

    def detect(self, merged_candles: List[MergedCandle]) -> List[Fractal]:
        """在合并K线序列中识别所有顶分型和底分型。

        使用大小为3的滑动窗口遍历合并K线序列，检测每个位置是否
        构成顶分型或底分型。

        Args:
            merged_candles: 合并K线列表，按时间升序排列。

        Returns:
            识别出的分型列表，按时间升序排列。每个分型包含类型、
            时间戳、价格、中间K线索引和构成分型的3根K线。
        """
        if len(merged_candles) < 3:
            logger.info(
                "Fractal detection skipped: need at least 3 merged candles, "
                "got %d",
                len(merged_candles),
            )
            return []

        fractals: List[Fractal] = []

        for i in range(1, len(merged_candles) - 1):
            left = merged_candles[i - 1]
            mid = merged_candles[i]
            right = merged_candles[i + 1]

            fractal = self._check_fractal(left, mid, right, i)
            if fractal is not None:
                fractals.append(fractal)

        logger.info(
            "Fractal detection complete: %d merged candles → %d fractals "
            "(top=%d, bottom=%d)",
            len(merged_candles),
            len(fractals),
            sum(1 for f in fractals if f.type == FractalType.TOP),
            sum(1 for f in fractals if f.type == FractalType.BOTTOM),
        )

        return fractals

    def detect_incremental(
        self,
        merged_candles: List[MergedCandle],
        existing_fractals: List[Fractal],
    ) -> List[Fractal]:
        """增量识别新分型。

        基于已有的分型列表，仅扫描新增数据区域以识别新的分型。
        找到最后一个已有分型的candle_index，从该位置前一个位置开始
        重新扫描，以捕获可能因新数据而产生的分型。

        Args:
            merged_candles: 完整的合并K线列表（包含新旧数据）。
            existing_fractals: 已识别的分型列表。

        Returns:
            更新后的完整分型列表（包含已有分型和新识别的分型）。
        """
        if len(merged_candles) < 3:
            logger.info(
                "Incremental fractal detection skipped: need at least 3 "
                "merged candles, got %d",
                len(merged_candles),
            )
            return list(existing_fractals)

        if not existing_fractals:
            return self.detect(merged_candles)

        # Find the candle_index of the last existing fractal
        last_fractal_index = existing_fractals[-1].candle_index

        # Start scanning from 2 positions before the last fractal's index
        # to ensure we don't miss any fractals near the boundary.
        # The sliding window needs index i-1, i, i+1, so we need to start
        # the scan at max(1, last_fractal_index - 1) to re-check the
        # last fractal's neighborhood.
        scan_start = max(1, last_fractal_index - 1)

        # Keep existing fractals that are before the scan region
        # (i.e., their candle_index < scan_start)
        kept_fractals = [
            f for f in existing_fractals if f.candle_index < scan_start
        ]

        # Scan from scan_start to the end
        new_fractals: List[Fractal] = []
        for i in range(scan_start, len(merged_candles) - 1):
            left = merged_candles[i - 1]
            mid = merged_candles[i]
            right = merged_candles[i + 1]

            fractal = self._check_fractal(left, mid, right, i)
            if fractal is not None:
                new_fractals.append(fractal)

        result = kept_fractals + new_fractals

        logger.info(
            "Incremental fractal detection complete: kept %d existing, "
            "found %d new, total %d fractals",
            len(kept_fractals),
            len(new_fractals),
            len(result),
        )

        return result

    @staticmethod
    def _check_fractal(
        left: MergedCandle,
        mid: MergedCandle,
        right: MergedCandle,
        mid_index: int,
    ) -> Fractal | None:
        """检查三根相邻合并K线是否构成分型。

        Args:
            left: 左侧合并K线。
            mid: 中间合并K线。
            right: 右侧合并K线。
            mid_index: 中间K线在合并K线列表中的索引。

        Returns:
            如果构成分型则返回 Fractal 对象，否则返回 None。
        """
        candles = [left, mid, right]

        # Top fractal: mid.high > left.high AND mid.high > right.high
        #              AND mid.low > left.low AND mid.low > right.low
        if (
            mid.high > left.high
            and mid.high > right.high
            and mid.low > left.low
            and mid.low > right.low
        ):
            return Fractal(
                type=FractalType.TOP,
                timestamp=mid.timestamp,
                price=mid.high,
                candle_index=mid_index,
                candles=candles,
            )

        # Bottom fractal: mid.low < left.low AND mid.low < right.low
        #                 AND mid.high < left.high AND mid.high < right.high
        if (
            mid.low < left.low
            and mid.low < right.low
            and mid.high < left.high
            and mid.high < right.high
        ):
            return Fractal(
                type=FractalType.BOTTOM,
                timestamp=mid.timestamp,
                price=mid.low,
                candle_index=mid_index,
                candles=candles,
            )

        return None
