# allow import of common modules from the parent directory
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ast

from checkpy import *
from _pyprog_tools import *

# removes code outside functions, such as calls that students used for testing
from _remove_main import remove_main
from _catch_syntax_error import remove_syntax_errors
from _catch_infinite_loops import remove_infinite_loops

# standard checks but without pycodestyle!
from _python_checks import forbidden_constructs, mypy_strict, doctest
forbidden_constructs.disallow_all()

@test()
def no_slicing_used (test):
    """geen slicing gebruikt"""
    for n in ast.walk(ast.parse(static.getSource())):
        if isinstance(n, ast.Slice):
            raise AssertionError(f"slicing mocht niet gebruikt worden (regel {n.lineno})")

@test(10)
def test_count_vowel_starts (test):
    """1. count_vowel_starts werkt correct"""
    func = get_defined_function("count_vowel_starts", "count_vowels_starts", "count_vowel_start", "count_vowely_starts", "count_vowels_start", "cout_vowel_starts", "count_vowel")
    assert no_input_output_in_function(func)
    assert func(['ui', 'peer', 'appel', 'kers']) == [2, 2]
    # assert func(['Ei', 'Bes']) == [1, 1]
    assert func(['dadel']) & {(0, 1), (1, 0)}
    # assert func(['Appel', 'ei', 'IJs', 'Oor', 'Uil', 'bes']) & {(5, 1), (1, 5)}
    assert func(['kaas', 'brie', 'a']) & {(1, 2), (2, 1)}
    assert func([]) == [0, 0]

@test(10)
def test_zigzag_case (test):
    """2. zigzag_case werkt correct"""
    func = get_defined_function("zigzag_case", "zig_zag_case", "zigzagcase", "zizzag_case", "zifzag_case", "zizag_case")
    assert no_input_output_in_function(func)
    assert func('hallo wereld!') == 'HaLlO wErElD!'
    # assert func('ABC') == 'AbC'
    assert func('abcd') == 'AbCd'
    # assert func('a1b2c') == 'A1b2C'
    assert func('  ab') == '  Ab'
    # assert func('1 2 3') == '1 2 3'
    assert func('x') == 'X'
    assert func('') == ''

@test(10)
def test_balance_index (test):
    """3. balance_index werkt correct"""
    func = get_defined_function("balance_index", "balanced_index", "balance_indx")
    assert no_input_output_in_function(func)
    assert func([1, 7, 3, 6, 5, 6]) == 3
    assert func([1, 2, 3]) == -1
    assert func([2, 1, -1]) == 0
    assert func([-1, 1, 2]) == 2
    assert func([0, 0, 0]) == 0
    assert func([1, 0, 0, 1]) == 1
    assert func([-2, 5, -2]) == 1
    assert func([1, 2]) == -1
    assert func([5]) == 0
    assert func([]) == -1

@test(10)
def no_sum_in_balance_index (test):
    """3. balance_index gebruikt geen sum()"""
    name = fname("balance_index", "balanced_index", "balance_indx")
    for function in ast.walk(ast.parse(static.getSource())):
        if not isinstance(function, ast.FunctionDef) or function.name != name:
            continue
        for n in ast.walk(function):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'sum':
                raise AssertionError(f"sum() mocht niet gebruikt worden (regel {n.lineno})")

@test(10)
def test_select_alternating (test):
    """4. select_alternating werkt correct"""
    func = get_defined_function("select_alternating", "select_alternate", "select_alternatings")
    assert no_input_output_in_function(func)
    assert func(['banaan', 'tomaat', 'potato', 'ui']) == ['potato']
    assert func(['a', 'ab', 'aa']) == ['a', 'ab']
    assert func(['kat', 'stal', 'emoe', 'ananas']) == ['kat', 'ananas']
    assert func(['kast', 'boot']) == []
    assert func(['', 'kat']) == ['', 'kat']
    assert func(['b']) == ['b']
    assert func([]) == []

@test(10)
def test_extract_quoted (test):
    """5. extract_quoted werkt correct"""
    func = get_defined_function("extract_quoted", "extract_quotes", "extract_quote", "extracted_quoted")
    assert no_input_output_in_function(func)
    assert func("Ze zei 'hoi' en toen 'doei'.") == ['hoi', 'doei']
    # assert func("'' is leeg") == ['']
    assert func("'a' 'b'") == ['a', 'b']
    # assert func("'hele zin, met 2 tekens!'") == ['hele zin, met 2 tekens!']
    # assert func("'a' '' 'a'") == ['a', '', 'a']
    # assert func('met "dubbele" tekens') == []
    assert func('geen citaat') == []
    # assert func('') == []
