"""The edge as a sum of small signs (gates/edge_sum.py), on made-up rows."""
from gates import edge_sum


def row(i: int, impossible: bool, asked: float, share: float, stays: bool = True, said: str = "Harlan Voss") -> dict:
    return {"id": f"q{i}", "source": f"Article_{i % 13}#0", "impossible": impossible, "golds": [] if impossible else ["Harlan Voss"],
            "unreadable": False, "plain": {"p": share}, "asked": {"p_yes": asked, "yes": asked > 0.5},
            "renumbered": {"stays": stays}, "renamed": {"applied": True, "follows": stays},
            "taken_away": {"applied": False},
            "ends": {"plain": said, "stays": said if stays else None, "asked": said if asked > 0.5 else None,
                     "line": said if share >= 0.8 else None}}


def rows() -> list:
    """Right pointings carry a high asked share; fills a low one. Every fifth has the two the wrong way round."""
    out = []
    for i in range(120):
        impossible, odd = i % 2 == 1, i % 5 == 0
        asked = (0.2 if odd else 0.9) if not impossible else (0.8 if odd else 0.15)
        out.append(row(i, impossible, asked, 0.9 if not impossible else 0.6, stays=not impossible or odd))
    return out


def test_the_signs_of_a_pointing_and_none_for_a_zero():
    r = rows()[0]
    assert edge_sum.signs(r) == {"asked": 0.2, "share": 0.9, "stays": 1.0, "follows": 1.0, "none_when_taken": 0.5}
    assert edge_sum.signs(dict(r, ends=dict(r["ends"], plain=None))) is None


def test_the_fit_gives_weight_to_the_sign_that_tells():
    data = [(r, edge_sum.signs(r)) for r in rows()]
    w = edge_sum.fit([[s["asked"], s["share"]] for _, s in data], [float(edge_sum.pointed_right(r)) for r, _ in data])
    assert w[0] > 0 and w[1] > 0
    assert edge_sum.gives(w, [0.9, 0.9]) > 0.5 > edge_sum.gives(w, [0.15, 0.6])


def test_each_lot_is_judged_by_the_others_and_the_count_adds_up():
    rs = rows()
    ends = edge_sum.in_lots(rs, edge_sum.CHEAP)
    assert set(ends) == {r["id"] for r in rs}
    c = edge_sum.count(rs, ends)
    assert c["of_right_pointings"] == 60 and c["right_acts"] == c["says_so_where_the_page_does_not_answer"] + c["right_span_where_it_does"]
    assert c["right_acts"] > edge_sum.count(rs, {r["id"]: r["ends"]["plain"] for r in rs})["right_acts"]


def test_the_study_reads_its_bars_on_the_unit_that_goes_forward():
    t = edge_sum.study(rows())
    assert t["goes_forward"] in ("cheap unit", "full unit") and set(t["ways"]) == {"plain", "asked", "line", "cheap unit", "full unit"}
    assert t["bars"]["S1"]["result"] == t["ways"][t["goes_forward"]]["right_acts"]
    assert t["by_the_rules"].startswith("S1 missed")
    assert sum(t["n"]["in_each_lot"]) == t["n"]["pointings_not_0"] == 120
