"""换圈重抽座（v1.3.0）：每满 4 圈换一次座位，分数与胡牌次数必须跟着人走。

这里只测内存态（不触库）：
- `shouldRotateSeats` 判定第 5、9 圈前换座（`test_game_length.py` 已覆盖）；
- `_rotate_seats_for_circle` 重排座位后，`total_score` / `win_counts` 按 loginID 迁移，
  新座位与 `slots` 完全一致，且不会把累计分留在老座位。
"""

import asyncio
from types import SimpleNamespace

from game.engine import SeatState
from realtime.room import PlayerSlot, RoomActor

NAMES = ["阿东", "阿南", "阿西", "阿北"]


def _actor() -> RoomActor:
    """最小可用的房间演员：只保留换座路径用到的属性，跳过 __init__ 与落库。"""
    actor = object.__new__(RoomActor)
    actor.code = "TEST01"
    actor.conns = {}
    actor.spectators = {}
    actor.game_id = None
    actor.win_counts = {0: 3, 1: 1, 2: 0, 3: 2}
    actor.slots = [
        PlayerSlot(seat=seat, login_id=f"u{seat}", display_name=NAMES[seat], color="#fff")
        for seat in range(4)
    ]
    actor.engine = SimpleNamespace(
        seats={
            seat: SeatState(
                seat=seat,
                login_id=f"u{seat}",
                display_name=NAMES[seat],
                color="#fff",
                total_score=seat * 10,
            )
            for seat in range(4)
        }
    )

    async def _noop(_content: str) -> None:
        return None

    actor.system_chat = _noop
    return actor


def test_rotate_seats_keeps_score_and_wins_with_player():
    actor = _actor()

    seats = asyncio.run(RoomActor._rotate_seats_for_circle(actor, round_no=17, circle_no=5))

    assert len(seats) == 4
    assert sorted(state.login_id for state in seats) == ["u0", "u1", "u2", "u3"]
    # 座位号连续、与 slots 完全一致（观战绑定与快照都按座位下标取人）
    assert [(state.seat, state.login_id) for state in seats] == [
        (slot.seat, slot.login_id) for slot in actor.slots
    ]

    by_login = {state.login_id: state for state in seats}
    # 累计分跟人走：u0 的 0 分、u3 的 30 分不能留在老座位
    assert by_login["u0"].total_score == 0
    assert by_login["u1"].total_score == 10
    assert by_login["u2"].total_score == 20
    assert by_login["u3"].total_score == 30

    # 胡牌次数同样按人迁移
    assert actor.win_counts == {
        by_login["u0"].seat: 3,
        by_login["u1"].seat: 1,
        by_login["u2"].seat: 0,
        by_login["u3"].seat: 2,
    }
