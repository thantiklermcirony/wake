"""Exact controls for regrouping, evidence binding, and bounded memory."""

import json
from fractions import Fraction
from itertools import combinations, product


def join(left, right):
    """Natural join. Each row is a frozen set of (column, value) pairs."""
    result = set()
    for first, second in product(left, right):
        merged = first | second
        if len(dict(merged)) == len(merged):
            result.add(merged)
    return frozenset(result)


def table(*rows):
    return frozenset(frozenset(row.items()) for row in rows)


def dates(rows):
    return sorted({dict(row)["date"] for row in rows})


def shell_reitan_case():
    parties = {
        "agreement": ("Shell", "Reitan"),
        "sale": ("Shell", "St1"),
    }
    calendar = {"agreement": "2007-08-27", "sale": "2010-10"}

    def for_party(party, keep_event):
        keys = [{"source": "Shell#12", "event": event} for event, names in parties.items() if party in names]
        return table(*(row if keep_event else {"source": row["source"]} for row in keys))

    def read_date(first, second, keep_event):
        a, b = for_party(first, keep_event), for_party(second, keep_event)
        record = {"source": "Shell#12", "date": calendar["agreement"]}
        if keep_event:
            record["event"] = "agreement"
        c = table(record)
        left, right = join(join(a, b), c), join(a, join(b, c))
        assert left == right
        return dates(left)

    good = read_date("Shell", "Reitan", True)
    absent = read_date("St1", "Reitan", True)
    false_witness = read_date("St1", "Reitan", False)
    assert good == false_witness == ["2007-08-27"] and absent == []
    return {"typed_shell_reitan": good, "typed_st1_reitan": absent,
            "source_only_st1_reitan": false_witness, "both_joins_associative": True}


def pairwise_case():
    # Each pair of the proposed triple is witnessed, but in a different event.
    rows = (('A', 'X', 0), ('A', 'Y', 1), ('B', 'X', 1))
    claim = ('A', 'X', 1)
    pairs = tuple(combinations(range(3), 2))
    all_pairs = all(any(tuple(row[i] for i in pair) == tuple(claim[i] for i in pair)
                        for row in rows) for pair in pairs)
    assert all_pairs and claim not in rows
    return {"every_pair_has_a_witness": all_pairs, "a_single_event_has_all_three": claim in rows}


def after(first, second):
    """Run first, then second, for every possible incoming bit."""
    return tuple(second[first[bit]] for bit in (0, 1))


def bit_blocks():
    transitions = tuple(product((0, 1), repeat=2))
    triples = tuple(product(transitions, repeat=3))
    assert all(after(after(a, b), c) == after(a, after(b, c)) for a, b, c in triples)

    # Each signature probes a block between all possible prefixes and suffixes.
    def signature(block):
        return tuple(after(after(prefix, block), suffix)[0]
                     for prefix, suffix in product(transitions, repeat=2))

    prefix_states = {block[0] for block in transitions}
    block_states = {signature(block) for block in transitions}
    identity, reset_zero, set_one = (0, 1), (0, 0), (1, 1)
    assert identity[0] == reset_zero[0] == 0
    assert len(prefix_states) == 2 and len(block_states) == 4
    assert after(set_one, identity)[0] == 1 and after(set_one, reset_zero)[0] == 0
    return {"function_triples_checked": len(triples), "prefix_state_classes": len(prefix_states),
            "reusable_block_classes": len(block_states),
            "identity_after_set_one": after(set_one, identity)[0],
            "reset_after_set_one": after(set_one, reset_zero)[0]}


def revision_case():
    def read(s):
        revision, _ = s
        return revision, revision

    def revise(s):
        revision, receipt = s
        return revision + 1, receipt

    before, after_revision = revise(read((1, None))), read(revise((1, None)))
    current = [version == receipt for version, receipt in (before, after_revision)]
    assert before[0] == after_revision[0] and current == [False, True]
    return {"final_source_version": before[0], "read_then_revise_current": current[0],
            "revise_then_read_current": current[1]}


def bounded_pruning():
    """Candidates have fixed scores ordered by their integer ID."""
    widths = (1, 2, 4, 8, 16, 32)
    for width in widths:
        def merge(left, right):
            return set(sorted(left & right)[:width])

        a = b = set(range(width + 1))
        c = {width}
        assert (a & b) & c == a & (b & c) == c
        assert merge(merge(a, b), c) == set()
        assert merge(a, merge(b, c)) == c
    return {"tested_top_k": list(widths), "exact_merge_survives_all": True,
            "pruned_left_grouping_loses_witness_in_all": True}


def information_cases():
    weights = {(a, b): Fraction(1, 4) for a, b in product((0, 1), repeat=2)}
    for index, observed in product((0, 1), repeat=2):
        probability = sum(w for pair, w in weights.items() if pair[index] == observed and pair[0] ^ pair[1])
        assert probability / Fraction(1, 2) == Fraction(1, 2)
    # Fair prior. A positive reading has likelihood ratio 9. An exact copy
    # conditional on that reading has likelihood ratio 1.
    likelihood_ratio = Fraction(9, 10) / Fraction(1, 10)

    def posterior(odds):
        return odds / (1 + odds)

    reading = posterior(likelihood_ratio)
    with_copy = posterior(likelihood_ratio * 1)
    independent_pair = posterior(likelihood_ratio**2)
    assert reading == with_copy == Fraction(9, 10) and independent_pair == Fraction(81, 82)
    return {"positive_reading_posterior": str(reading), "reading_and_exact_copy_posterior": str(with_copy),
            "two_independent_positive_readings_posterior": str(independent_pair),
            "xor_information_bits": {"either_reading": 0, "both_readings": 1}}


def main():
    print(json.dumps({
        "event_binding": shell_reitan_case(),
        "pairwise_evidence": pairwise_case(),
        "prefix_and_reusable_blocks": bit_blocks(),
        "revision_order": revision_case(),
        "early_pruning": bounded_pruning(),
        "information": information_cases(),
    }, indent=2))


if __name__ == "__main__":
    main()
