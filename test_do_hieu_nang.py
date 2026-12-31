import pytest

import do_hieu_nang as dh
from do_hieu_nang import measure, table, load_catalog, scan_catalog, SimClock


def reset():
    dh.CLOCK.t = 0.0
    dh.RUNS[0] = 0


class Sim:
    """Đồng hồ giả lập riêng cho test: func tiêu tốn đúng số giây cho trước."""
    def __init__(self):
        self.clock = SimClock()

    def func(self, durations):
        queue = list(durations)
        return lambda data: self.clock.spend(queue.pop(0))


def test_kich_ban_cua_de():
    reset()
    rows = measure(scan_catalog, load_catalog, [1000, 2000, 4000, 8000], clock=dh.CLOCK.now)
    assert table(rows) == [" 1000 | 2.000 ms", " 2000 | 4.000 ms | x2.0",
                           " 4000 | 8.000 ms | x2.0", " 8000 | 16.000 ms | x2.0"]
    assert [ms for _, ms in rows] == pytest.approx([2, 4, 8, 16])


def test_make_input_goi_dung_mot_lan_moi_kich_thuoc():
    calls = []
    sim = Sim()
    def make_input(n):
        calls.append(n)
        return n
    measure(lambda data: sim.clock.spend(0.001), make_input, [10, 20, 30], repeat=5, clock=sim.clock.now)
    assert calls == [10, 20, 30]


def test_giu_lan_nho_nhat_du_lan_cham_o_dau_hay_cuoi():
    for durations in ([0.009, 0.003, 0.004], [0.003, 0.004, 0.009], [0.004, 0.003, 0.009]):
        sim = Sim()
        rows = measure(sim.func(durations), lambda n: n, [5], repeat=3, clock=sim.clock.now)
        assert rows == [(5, pytest.approx(3.0))]


def test_doi_sang_mili_giay_va_repeat_bang_1():
    sim = Sim()
    rows = measure(sim.func([0.0025]), lambda n: n, [7], repeat=1, clock=sim.clock.now)
    assert rows == [(7, pytest.approx(2.5))]


def test_sizes_rong():
    assert measure(lambda data: None, lambda n: n, []) == []


def test_make_input_rat_cham_khong_tinh_vao_so_do():
    sim = Sim()
    def slow_make(n):
        sim.clock.spend(10.0)                # mười giây tạo dữ liệu
        return n
    rows = measure(sim.func([0.003] * 4), slow_make, [100, 200], repeat=2, clock=sim.clock.now)
    assert [ms for _, ms in rows] == pytest.approx([3.0, 3.0])


def test_dong_ho_mac_dinh_va_repeat_sai():
    rows = measure(lambda data: sum(data), lambda n: list(range(n)), [1000, 2000])
    assert [n for n, _ in rows] == [1000, 2000] and all(ms >= 0 for _, ms in rows)
    with pytest.raises(ValueError):
        measure(lambda data: None, lambda n: n, [1], repeat=0)
