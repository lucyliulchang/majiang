"""整场结清「最大债务抵扣」纯函数用例（不连库）。"""

from game.settle_up import settle_up


def _totals(entries):
    return {item["seat"]: int(item["total"]) for item in entries}


def _assert_conserved(entries, transfers):
    """每人的付出/收入合计必须等于其整场净分。"""
    paid: dict[int, int] = {}
    got: dict[int, int] = {}
    for item in transfers:
        assert item["amount"] > 0
        paid[item["from_seat"]] = paid.get(item["from_seat"], 0) + item["amount"]
        got[item["to_seat"]] = got.get(item["to_seat"], 0) + item["amount"]
    for seat, total in _totals(entries).items():
        assert got.get(seat, 0) - paid.get(seat, 0) == total


def test_max_debt_offset_example():
    """产品给的例子：赢家降序 + 欠分少的先付，逐笔对得上。"""
    entries = [
        {"seat": 0, "name": "柏向平", "total": 159},
        {"seat": 1, "name": "柏华", "total": 84},
        {"seat": 2, "name": "柏瑞琴", "total": -145},
        {"seat": 3, "name": "廉羿", "total": -98},
    ]
    assert settle_up(entries) == [
        {
            "from_seat": 3,
            "from_name": "廉羿",
            "to_seat": 0,
            "to_name": "柏向平",
            "amount": 98,
        },
        {
            "from_seat": 2,
            "from_name": "柏瑞琴",
            "to_seat": 0,
            "to_name": "柏向平",
            "amount": 61,
        },
        {
            "from_seat": 2,
            "from_name": "柏瑞琴",
            "to_seat": 1,
            "to_name": "柏华",
            "amount": 84,
        },
    ]
    _assert_conserved(entries, settle_up(entries))


def test_single_debtor_pays_all_winners_in_desc_order():
    entries = [
        {"seat": 0, "name": "甲", "total": 10},
        {"seat": 1, "name": "乙", "total": 30},
        {"seat": 2, "name": "丙", "total": -40},
        {"seat": 3, "name": "丁", "total": 0},
    ]
    assert settle_up(entries) == [
        {"from_seat": 2, "from_name": "丙", "to_seat": 1, "to_name": "乙", "amount": 30},
        {"from_seat": 2, "from_name": "丙", "to_seat": 0, "to_name": "甲", "amount": 10},
    ]


def test_exact_match_is_single_transfer():
    entries = [
        {"seat": 0, "name": "甲", "total": 98},
        {"seat": 1, "name": "乙", "total": 0},
        {"seat": 2, "name": "丙", "total": 0},
        {"seat": 3, "name": "丁", "total": -98},
    ]
    assert settle_up(entries) == [
        {"from_seat": 3, "from_name": "丁", "to_seat": 0, "to_name": "甲", "amount": 98},
    ]


def test_all_zero_returns_empty():
    entries = [
        {"seat": seat, "name": f"p{seat}", "total": 0} for seat in range(4)
    ]
    assert settle_up(entries) == []


def test_equal_amounts_tie_break_by_seat():
    """同额时按座位升序，结果稳定可复现。"""
    entries = [
        {"seat": 2, "name": "丙", "total": 50},
        {"seat": 0, "name": "甲", "total": 50},
        {"seat": 3, "name": "丁", "total": -50},
        {"seat": 1, "name": "乙", "total": -50},
    ]
    assert settle_up(entries) == [
        {"from_seat": 1, "from_name": "乙", "to_seat": 0, "to_name": "甲", "amount": 50},
        {"from_seat": 3, "from_name": "丁", "to_seat": 2, "to_name": "丙", "amount": 50},
    ]


def test_input_not_mutated():
    entries = [
        {"seat": 0, "name": "甲", "total": 159},
        {"seat": 2, "name": "丙", "total": -145},
        {"seat": 3, "name": "丁", "total": -14},
    ]
    before = [dict(item) for item in entries]
    settle_up(entries)
    assert entries == before


def test_malformed_entries_are_skipped():
    entries = [
        {"seat": 0, "name": "甲", "total": 30},
        {"seat": "x", "name": "坏数据", "total": -30},
        {"seat": 3, "name": "丁", "total": -30},
    ]
    assert settle_up(entries) == [
        {"from_seat": 3, "from_name": "丁", "to_seat": 0, "to_name": "甲", "amount": 30},
    ]


def test_unbalanced_input_returns_matched_part_only():
    """上游数据异常（合计不为 0）时只返回能抵的部分，不抛异常。"""
    entries = [
        {"seat": 0, "name": "甲", "total": 100},
        {"seat": 1, "name": "乙", "total": -40},
    ]
    assert settle_up(entries) == [
        {"from_seat": 1, "from_name": "乙", "to_seat": 0, "to_name": "甲", "amount": 40},
    ]
