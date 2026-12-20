import ast
from collections import OrderedDict, deque

import pytest

from pure_eval import CannotEval, Evaluator


@pytest.mark.parametrize("wrap", [dict, OrderedDict, lambda d: [d], lambda d: (d,)])
@pytest.mark.parametrize("op", ["==", "!=", "<", "<=", ">", ">="])
def test_comparisons_do_not_call_dictionary_values(wrap, op):
    calls = []

    class Value:
        def __eq__(self, other):
            calls.append(other)
            return True

        def __ne__(self, other):
            calls.append(other)
            return False

    left = wrap({"key": Value()})
    right = wrap({"key": 1})
    node = ast.parse("left " + op + " right", mode="eval").body
    with pytest.raises(CannotEval):
        Evaluator({"left": left, "right": right})[node]
    assert calls == []


@pytest.mark.parametrize("container", [list, tuple, deque])
@pytest.mark.parametrize("op", ["in", "not in"])
def test_membership_checks_nested_dictionary_values(container, op):
    calls = []

    class Value:
        def __eq__(self, other):
            calls.append(other)
            return True

    names = {"needle": {"key": 1}, "haystack": container([{"key": Value()}])}
    node = ast.parse("needle " + op + " haystack", mode="eval").body
    with pytest.raises(CannotEval):
        Evaluator(names)[node]
    assert calls == []


@pytest.mark.parametrize("mapping", [dict, OrderedDict])
@pytest.mark.parametrize("op, expected", [("in", True), ("not in", False)])
def test_dictionary_membership_only_needs_keys(mapping, op, expected):
    names = {"key": 1, "mapping": mapping({1: object()})}
    node = ast.parse("key " + op + " mapping", mode="eval").body
    assert Evaluator(names)[node] is expected


@pytest.mark.parametrize("op, expected", [("is", True), ("is not", False)])
def test_dictionary_identity_does_not_check_values(op, expected):
    value = {"key": object()}
    node = ast.parse("left " + op + " right", mode="eval").body
    assert Evaluator({"left": value, "right": value})[node] is expected


def test_comparisons_with_standard_dictionary_values():
    evaluator = Evaluator({
        "left": [{"key": [1, 2]}],
        "same": [{"key": [1, 2]}],
        "right": [{"key": [1, 3]}],
    })
    assert evaluator[ast.parse("left == same", mode="eval").body] is True
    assert evaluator[ast.parse("left == right", mode="eval").body] is False
