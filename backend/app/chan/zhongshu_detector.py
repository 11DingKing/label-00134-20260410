"""
中枢识别器模块

Zhongshu (Pivot/Hub) Detector Module
负责从笔列表中识别缠论中的中枢结构，支持中枢延伸判断和趋势中枢分类。

中枢的定义：至少3笔重叠区间构成的价格整理区域。
重叠区间计算：high = min(各笔高点), low = max(各笔低点)，high > low 则形成中枢。
"""

import logging
from typing import List, Optional

from app.chan.models import Bi, Zhongshu

logger = logging.getLogger(__name__)


class ZhongshuDetector:
    """中枢识别器：从笔列表中识别中枢结构。

    中枢的成立条件：
    1. 至少包含3笔
    2. 3笔的重叠区间存在（high > low）

    中枢延伸：
    - 形成初始3笔中枢后，检查后续笔是否进入重叠区间
    - 如果后续笔的价格区间与中枢重叠区间有交集，则该笔延伸中枢

    趋势中枢分类：
    - 上升趋势：后续中枢的下沿 > 前一个中枢的上沿
    - 下降趋势：后续中枢的上沿 < 前一个中枢的下沿
    """

    MIN_BI_COUNT = 3

    def detect(self, bi_list: List[Bi]) -> List[Zhongshu]:
        """从笔列表中识别所有中枢。

        使用滑动窗口取连续3笔计算重叠区间，形成中枢后检查后续笔
        是否延伸当前中枢。

        Args:
            bi_list: 笔列表，按时间升序排列。

        Returns:
            识别出的中枢列表，按时间升序排列。
        """
        if len(bi_list) < self.MIN_BI_COUNT:
            return []

        zhongshu_list: List[Zhongshu] = []
        i = 0

        while i <= len(bi_list) - self.MIN_BI_COUNT:
            # Try to form a zhongshu from 3 consecutive bis starting at i
            window = bi_list[i:i + self.MIN_BI_COUNT]
            overlap = self._calculate_overlap(window)

            if overlap is None:
                # No overlap, slide window forward by 1
                i += 1
                continue

            high, low = overlap

            # Zhongshu formed with initial 3 bis
            zs_bis = list(window)

            # Check subsequent bis for extension
            j = i + self.MIN_BI_COUNT
            while j < len(bi_list):
                bi = bi_list[j]
                bi_high = max(bi.start_price, bi.end_price)
                bi_low = min(bi.start_price, bi.end_price)

                # A bi extends the zhongshu if it enters the overlap zone
                # i.e., the bi's price range intersects with [low, high]
                if bi_low < high and bi_high > low:
                    zs_bis.append(bi)
                    j += 1
                else:
                    break

            # Determine start_time and end_time from the bis
            start_time = zs_bis[0].start_fractal.timestamp
            end_time = zs_bis[-1].end_fractal.timestamp

            zhongshu = Zhongshu(
                high=high,
                low=low,
                start_time=start_time,
                end_time=end_time,
                bi_list=zs_bis,
                level=1,
            )
            zhongshu_list.append(zhongshu)

            # Move past the current zhongshu's bis to find the next one
            # Start from the bi after the last bi in this zhongshu
            i = i + len(zs_bis)

        logger.info(
            "Zhongshu detection complete: %d bis → %d zhongshus",
            len(bi_list),
            len(zhongshu_list),
        )
        return zhongshu_list

    def classify_trend(
        self, zhongshu_list: List[Zhongshu],
    ) -> List[Zhongshu]:
        """识别趋势中枢序列并设置级别。

        检查相邻中枢之间的关系：
        - 上升趋势：后续中枢的下沿 > 前一个中枢的上沿
        - 下降趋势：后续中枢的上沿 < 前一个中枢的下沿
        符合趋势条件的中枢设置 level=2。

        Args:
            zhongshu_list: 中枢列表，按时间升序排列。

        Returns:
            更新了级别信息的中枢列表（原列表的副本）。
        """
        if len(zhongshu_list) < 2:
            return list(zhongshu_list)

        # Create copies to avoid mutating the input
        result = [
            Zhongshu(
                high=zs.high,
                low=zs.low,
                start_time=zs.start_time,
                end_time=zs.end_time,
                bi_list=list(zs.bi_list),
                level=zs.level,
            )
            for zs in zhongshu_list
        ]

        for i in range(1, len(result)):
            prev = result[i - 1]
            curr = result[i]

            # Up trend: current low > previous high
            if curr.low > prev.high:
                prev.level = 2
                curr.level = 2

            # Down trend: current high < previous low
            elif curr.high < prev.low:
                prev.level = 2
                curr.level = 2

        logger.info(
            "Trend classification complete: %d zhongshus, %d trend zhongshus",
            len(result),
            sum(1 for zs in result if zs.level == 2),
        )
        return result

    @staticmethod
    def _calculate_overlap(
        bis: List[Bi],
    ) -> Optional[tuple]:
        """计算多笔的重叠区间。

        对于每笔，高点 = max(start_price, end_price)，
        低点 = min(start_price, end_price)。
        重叠区间：high = min(各笔高点), low = max(各笔低点)。
        如果 high > low，则存在重叠。

        Args:
            bis: 笔列表。

        Returns:
            (high, low) 元组，或 None 如果不存在重叠。
        """
        if not bis:
            return None

        bi_highs = []
        bi_lows = []

        for bi in bis:
            bi_high = max(bi.start_price, bi.end_price)
            bi_low = min(bi.start_price, bi.end_price)
            bi_highs.append(bi_high)
            bi_lows.append(bi_low)

        overlap_high = min(bi_highs)
        overlap_low = max(bi_lows)

        if overlap_high > overlap_low:
            return (overlap_high, overlap_low)

        return None
