"""整场结清：把四家的净分折算成「谁付给谁」。

口径（产品确认，2026-12）——「最大债务抵扣」：

- 债权人（整场净赢）按金额**从大到小**排，先收最大的赢家；
- 债务人（整场净输）按欠分**从小到大**排，欠得少的人先结清；
- 双指针逐个抵扣：一笔最多抵到债权人余额或债务人余额，谁先清零谁前进。

例（柏向平 +159、柏华 +84、柏瑞琴 -145、廉羿 -98）：

    廉羿 → 柏向平 98      # 廉羿欠 98 < 柏向平收 159，一次结清
    柏瑞琴 → 柏向平 61    # 柏向平还差 61
    柏瑞琴 → 柏华 84      # 柏瑞琴剩下的 84 全给柏华，结清

本模块只做纯计算，不碰房态与数据库；`event.game_finished` 与战绩详情共用同一口径。
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping


def settle_up(entries: Iterable[Mapping[str, Any]]) -> list[dict]:
    """把整场净分折算成付款清单。

    `entries` 每项至少含 `seat` / `name` / `total`（`total` 为整场净分，可正可负）。
    返回 `[{from_seat, from_name, to_seat, to_name, amount}]`，金额恒为正整数。

    净分合计为 0 时必然全部抵清；若上游数据异常（合并不为 0）只返回已匹配的部分，
    不抛异常——结清面板宁可少几笔，也不能让整场结算广播失败。
    """
    debtors: list[dict] = []
    creditors: list[dict] = []
    for entry in entries:
        try:
            total = int(entry.get("total") or 0)
            seat = int(entry.get("seat") or 0)
        except (TypeError, ValueError):
            continue
        name = str(entry.get("name") or "")
        if total < 0:
            debtors.append({"seat": seat, "name": name, "left": -total})
        elif total > 0:
            creditors.append({"seat": seat, "name": name, "left": total})

    # 债权人：金额从大到小；债务人：欠分从小到大（即 net 从大到小）。同额按座位升序，保证幂等。
    debtors.sort(key=lambda item: (item["left"], item["seat"]))
    creditors.sort(key=lambda item: (-item["left"], item["seat"]))

    transfers: list[dict] = []
    index = 0
    for creditor in creditors:
        while creditor["left"] > 0 and index < len(debtors):
            debtor = debtors[index]
            amount = min(debtor["left"], creditor["left"])
            if amount > 0:
                transfers.append(
                    {
                        "from_seat": debtor["seat"],
                        "from_name": debtor["name"],
                        "to_seat": creditor["seat"],
                        "to_name": creditor["name"],
                        "amount": amount,
                    }
                )
            debtor["left"] -= amount
            creditor["left"] -= amount
            if debtor["left"] <= 0:
                index += 1
    return transfers
