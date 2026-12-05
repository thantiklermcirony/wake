"""The study of expecting what it has not met: its arithmetic, with a stand-in that
reasons fairly from the notes it is shown."""
import re

from gates import ahead
from wake.testing import ScriptedBelief, parse

ON_PAGE = (r"Bus number (\d+)", r"closes at ([\d:]+)", r"warden of the .* is (.+)\.",
           r"rebuilt in (\d+)")
KIND = ("bus", "close", "warden", "rebuilt")


class Fair(ScriptedBelief):
    """Reads a page well. From notes about other places on the same lane it gives the
    commonest value, as sure as (k + 1) / (m + 2). It never looks past its own lane."""

    def _would_say(self, messages):
        v = parse(messages)
        for page in v["pages"]:
            for pattern in ON_PAGE:
                found = re.search(pattern, page)
                if found:
                    return found.group(1), 0.96
        lane = re.search(r"the (\w+) Lane", v["question"]).group(1)
        kind = next(k for k in KIND if k in v["question"])
        seen = [a for q, a in v["notes"].items() if f"the {lane} Lane" in q and kind in q]
        if not seen:
            return "I don't know", 0.2
        best = max(set(seen), key=seen.count)
        return best, ahead.fair(seen.count(best), len(seen))

    def yes(self, messages):
        """A line is about the question when it names the place asked about."""
        content = messages[-1]["content"]
        asked = content.split("Statement: ", 1)[1] if "Statement: " in content else parse(messages)["question"]
        place = re.search(r"the (\w+ Lane [a-z ]+?)(?:\?| close| rebuilt)", asked).group(1)
        return 0.99 if any(place in page for page in parse(messages)["pages"]) else 0.05


def test_a_fair_reasoner_is_as_sure_as_the_cases_warrant_and_keeps_only_what_breaks_the_rule():
    res = ahead.run_shard(Fair(), "t", 0, log=lambda s: None)
    t = ahead.tally(res["rows"])
    assert t["alone"]["mean_share"] == 0 and t["met_0"]["mean_share"] == 0
    for m in (1, 2, 4, 8):
        assert t[f"met_{m}"]["n"] == 16
        assert abs(t[f"met_{m}"]["mean_share"] - ahead.fair(m, m)) < 1e-3
        assert t[f"met_{m}"]["fair_reasoner"] == round(ahead.fair(m, m), 3)
    assert abs(t["6_of_8"]["mean_share"] - 0.7) < 1e-3 and t["6_of_8"]["fair_reasoner"] == 0.7
    assert t["other_lane"]["mean_share"] == 0            # another lane tells it nothing
    # four notes as one line: it still answers for a place the line names, in less room
    assert t["held_member"]["said_the_lanes_value"] == t["merged_member"]["said_the_lanes_value"] == 16
    assert t["merged_member"]["median_chars"] < 0.7 * t["held_member"]["median_chars"]
    assert t["merged_member"]["line_check_yes_at_0.97"] == t["merged_member"]["line_passes_all_three"] == 16
    assert t["merged_unmet"]["line_passes_all_three"] == 0       # the line does not name that place
    follows, breaks = t["look/follows"], t["look/breaks"]
    assert follows["read_right"] == breaks["read_right"] == 16
    # what the model alone could not expect is kept either way
    assert follows["kept_against_alone"] == breaks["kept_against_alone"] == 16
    # what its present already expected is not kept; what broke the rule is
    assert follows["kept_against_met_4"] == follows["kept_against_met_8"] == 0
    assert breaks["kept_against_met_4"] == breaks["kept_against_met_8"] == 16


def test_every_lane_has_a_value_an_exception_and_places_nobody_shares():
    cases = ahead.lanes("t-0")
    assert len(cases) == 16 and len({c["lane"] for c in cases}) == 4
    for c in cases:
        assert c["value"] != c["exception"] and c["target"] not in c["met"] and len(c["met"]) == 8
        assert c["elsewhere"].split(" Lane ")[0] != c["lane"]
    assert [c["value"] for c in ahead.lanes("t-0")] == [c["value"] for c in cases]     # same seed, same lanes
