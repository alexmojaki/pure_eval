import ast

import pytest

from pure_eval import CannotEval, Evaluator, getattr_static


@pytest.mark.parametrize("api", ["direct", "evaluator"])
@pytest.mark.parametrize("target", ["instance", "class", "inherited", "metaclass"])
def test_static_lookup_does_not_call_metaclass_getattribute(api, target):
    calls = []

    if target == "metaclass":
        class MetaMeta(type):
            def __getattribute__(self, name):
                calls.append(name)
                return type.__getattribute__(self, name)

        class Meta(type, metaclass=MetaMeta):
            field = 7
    else:
        class Meta(type):
            def __getattribute__(self, name):
                calls.append(name)
                return type.__getattribute__(self, name)

    class Parent(metaclass=Meta):
        field = 7

    class Child(Parent):
        pass

    obj = Parent() if target == "instance" else Child() if target == "inherited" else Parent
    if target == "metaclass":
        # Reach the metaclass fallback rather than a class namespace entry.
        del Parent.field
    calls.clear()
    if api == "direct":
        value = getattr_static(obj, "field")
    else:
        value = Evaluator({"obj": obj})[ast.parse("obj.field", mode="eval").body]
    assert value == 7
    assert calls == []


def test_shadowed_class_dictionary_is_still_refused():
    calls = []

    class Meta(type):
        @property
        def __dict__(self):
            calls.append("property")
            return {}

    class Example(metaclass=Meta):
        field = 7

    with pytest.raises(CannotEval):
        getattr_static(Example(), "field")
    assert calls == []
