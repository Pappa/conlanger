import pytest

from conlanger.utils.flatten_nested_sets import (
    _consume_segment_tail,
    _try_distribute,
    flatten_nested_sets,
)


@pytest.mark.parametrize(
    "input,expected",
    [
        pytest.param("{a,{b,c}}", "{a,b,c}", id="unions_inner_member"),
        pytest.param(
            "{{h,k,ŋ}n,w,v,l,r}_",
            "{hn,kn,ŋn,w,v,l,r}_",
            id="distributes_suffix_over_inner_set",
        ),
        pytest.param(
            "_{s,({m,j,w})V}",
            "_{s,mV,jV,wV}",
            id="expands_parenthetical_1",
        ),
        pytest.param(
            "_ə{(C){p,kʷ},m,w}",
            "_ə{(C)p,(C)kʷ,m,w}",
            id="expands_parenthetical_2",
        ),
        pytest.param(
            "{x,({a,b})V}",
            "{x,aV,bV}",
            id="expands_parenthetical_3",
        ),
        pytest.param(
            "{x,({a,b})[+voice]}",
            "{x,a[+voice],b[+voice]}",
            id="expands_parenthetical_4",
        ),
        pytest.param(
            "e o u æ ø y → {a,e} {o,u} {a,o,u a {a,o,u} {o,u,i}",
            "e o u æ ø y → {a,e} {o,u} {a,o,u a {a,o,u} {o,u,i}",
            id="leaves_unbalanced_1",
        ),
        pytest.param(
            "}{a,b}",
            "}{a,b}",
            id="leaves_unbalanced_2",
        ),
        pytest.param(
            "(h)ə{p,b}",
            "(h)ə{p,b}",
            id="leaves_parallel_columns",
        ),
        pytest.param(
            "V[+nas]({ʔ,s})w_",
            "V[+nas]({ʔ,s})w_",
            id="leaves_paren_wrapped_flat_set_1",
        ),
        pytest.param(
            "({p,t,k})n",
            "({p,t,k})n",
            id="leaves_paren_wrapped_flat_set_2",
        ),
        pytest.param(
            "{{C[-fr,+bk,-hi,-lo],K}ʷ,w}_",
            "{C[-fr,+bk,-hi,-lo]ʷ,Kʷ,w}_",
            id="flattens_with_diacritic_marks_applied_to_sets",
        ),
        pytest.param(
            "#_, _#",
            "#_, _#",
            id="leaves_flat_env_sets",
        ),
        pytest.param(
            "{a, b, c}",
            "{a, b, c}",
            id="leaves_flat_sets",
        ),
        pytest.param(
            "{({a,b})}",
            "{a,b}",
            id="flattens_paren_only_set_member",
        ),
    ],
)
def test_flatten_nested_sets(input, expected):
    assert flatten_nested_sets(input) == expected


@pytest.mark.parametrize(
    ("member", "expected"),
    [
        ("({a,b})V", ["aV", "bV"]),
        ("{a,b}", None),
        ("x{}y", None),
    ],
)
def test_try_distribute_paren_wrapped_and_guard_paths(member, expected):
    assert _try_distribute(member) == expected


@pytest.mark.parametrize(
    ("text", "start", "expected_end"),
    [
        ("a[+voice", 1, 1),
        ("a(C)", 1, 1),
    ],
)
def test_consume_segment_tail_stops_on_unclosed_or_nested_groupers(
    text, start, expected_end
):
    assert _consume_segment_tail(text, start) == expected_end


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "{{h,k,ŋ}n,w,v,l,r}_, _{u,o,i}",
            "{hn,kn,ŋn,w,v,l,r}_, _{u,o,i}",
            id="old_norse_exception",
        ),
        pytest.param("#_{xʲ,w{i,a},qʷa}", "#_{xʲ,wi,wa,qʷa}", id="nooksack_env"),
        pytest.param(
            "{{h₁,h₃}s,s{h₁,h₃}}",
            "{h₁s,h₃s,sh₁,sh₃}",
            id="common_anatolian_stage",
        ),
        pytest.param(
            "a(i) {e,w{æ,i}} {we,ei} (w)ɪ",
            "a(i) {e,wæ,wi} {we,ei} (w)ɪ",
            id="old_norse_stage",
        ),
        pytest.param("{{s,z}(ˤ),ʒ}ʃ", "{s(ˤ),z(ˤ),ʒ}ʃ", id="egyptian_arabic_stage"),
        pytest.param("when _{C{C,ː},#}", "when _{CC,Cː,#}", id="prose_exception"),
        pytest.param("{x₁,x₂}", "{x₁,x₂}", id="flat_set_unchanged"),
    ],
)
def test_flatten_nested_sets_corpus_fields(text, expected):
    assert flatten_nested_sets(text) == expected
