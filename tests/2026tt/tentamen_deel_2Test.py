# allow import of common modules from the parent directory
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ast
import contextlib
import inspect
import io

from checkpy import *
from _pyprog_tools import *

from _catch_syntax_error import remove_syntax_errors
from _catch_infinite_loops import remove_infinite_loops

from _test_type_overview import overview_of_file

# standard checks but without pycodestyle!
from _python_checks import forbidden_constructs, mypy_strict, doctest
forbidden_constructs.disallow_all()

# ---- helpers for this exam ----

def get_class(name):
    """Returns the student's class, or fails the test if it is not there."""
    cls = getattr(getModule(), name, None)
    if cls is None:
        raise AssertionError(f"class `{name}` is niet aanwezig")
    return cls

def check(call, actual, expected):
    """Fails the test if the result of a call is not what we expect."""
    if actual != expected:
        raise AssertionError(
            f"na {call}:\n"
            f"  verwachtte {expected!r}\n"
            f"  maar kreeg {actual!r}"
        )

def printed_lines(method, *args):
    """Calls a method and returns the lines that it prints."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        method(*args)
    return [line.rstrip() for line in output.getvalue().splitlines()]

def required_params(cls):
    """Returns the parameters that __init__ needs, or None if it cannot tell."""
    try:
        # checkpy wraps the class in a Function, which hides the signature
        cls = getattr(cls, "_function", cls)
        params = list(inspect.signature(cls).parameters.values())
    except (TypeError, ValueError):
        return None
    return [p for p in params
            if p.default is p.empty
            and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]

def make_empty(name, empty):
    """Makes an empty object, also when __init__ asks for the (empty) container to store."""
    cls = get_class(name)
    required = required_params(cls)
    if required is not None and len(required) == 1:
        return cls(empty())
    return cls()

# ---- functions ----

@test(10)
def test_playlists_per_artist (test):
    """1. playlists_per_artist werkt correct"""
    func = get_defined_function("playlists_per_artist", "playlist_per_artist", "playlists_per_artists", "playlist_by_artist", "playlists_by_artist")
    assert no_input_output_in_function(func)
    assert func({'feest': ['ABBA', 'Adele'], 'rustig': ['Adele']}) == {'ABBA': ['feest'], 'Adele': ['feest', 'rustig']}
    assert func({'a': ['Bo'], 'b': ['Cas', 'Bo']}) == {'Bo': ['a', 'b'], 'Cas': ['b']}
    assert func({'z': ['Bo'], 'a': ['Bo'], 'm': ['Bo']}) == {'Bo': ['z', 'a', 'm']}
    assert func({'leeg': [], 'vol': ['Bo']}) == {'Bo': ['vol']}
    assert func({'leeg': []}) == {}
    assert func({}) == {}

@test(10)
def no_items_values_or_sets_in_playlists_per_artist (test):
    """1. playlists_per_artist gebruikt geen .items(), .values() of sets"""
    name = fname("playlists_per_artist", "playlist_per_artist", "playlists_per_artists", "playlist_by_artist", "playlists_by_artist")
    for function in ast.walk(ast.parse(static.getSource())):
        if not isinstance(function, ast.FunctionDef) or function.name != name:
            continue
        for n in ast.walk(function):
            if isinstance(n, ast.Attribute) and n.attr in ('items', 'values'):
                raise AssertionError(f"de method {n.attr}() mocht niet gebruikt worden!")
            if isinstance(n, ast.Set) or isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'set':
                raise AssertionError("sets mochten niet gebruikt worden!")

@test(10)
def test_cheapest_shops (test):
    """2. cheapest_shops werkt correct"""
    func = get_defined_function("cheapest_shops", "cheapest_shop", "cheapest_stores")
    assert no_input_output_in_function(func)
    offers = [('bakker', 'brood', 3.0), ('markt', 'kaas', 2.0), ('super', 'brood', 2.5), ('kiosk', 'brood', 2.5)]
    assert func(offers, 'brood') == ['super', 'kiosk']
    assert func(offers, 'kaas') == ['markt']
    assert func(offers, 'vis') == []
    assert func([('super', 'kaas', 5.0), ('markt', 'kaas', 4.5)], 'kaas') == ['markt']
    assert func([('z', 'kaas', 4.5), ('a', 'kaas', 5.0), ('b', 'kaas', 4.5)], 'kaas') == ['z', 'b']
    assert func([('a', 'vis', 2500.0), ('b', 'vis', 3000.0)], 'vis') == ['a']
    assert func([], 'brood') == []

# ---- classes ----
# These tests only call methods and never read attributes, because students
# may name the attributes differently, for example with an underscore.
# Each method has its own test, so that one wrong method does not hide the
# result of the others.

AGENDA_ADDED = "add('maandag', 'tandarts'), add('vrijdag', 'kapper') en add('maandag', 'zwemmen')"

def filled_agenda():
    """Creates an Agenda with three appointments on two days."""
    agenda = make_empty("Agenda", dict)
    agenda.add('maandag', 'tandarts')
    agenda.add('vrijdag', 'kapper')
    agenda.add('maandag', 'zwemmen')
    return agenda

@test(10)
def test_agenda_count (test):
    """3. Agenda: add en count werken correct"""
    check("Agenda(), count('maandag')", make_empty("Agenda", dict).count('maandag'), 0)
    agenda = filled_agenda()
    check(f"{AGENDA_ADDED}, count('maandag')", agenda.count('maandag'), 2)
    check(f"{AGENDA_ADDED}, count('vrijdag')", agenda.count('vrijdag'), 1)
    check(f"{AGENDA_ADDED}, count('dinsdag')", agenda.count('dinsdag'), 0)
    check("add() op een ander object, Agenda() en count('maandag')", make_empty("Agenda", dict).count('maandag'), 0)

@test(10)
def test_agenda_print_day (test):
    """3. Agenda: add en print_day werken correct"""
    agenda = filled_agenda()
    check(f"{AGENDA_ADDED}, print_day('maandag')", printed_lines(agenda.print_day, 'maandag'), ['tandarts', 'zwemmen'])
    check(f"{AGENDA_ADDED}, print_day('vrijdag')", printed_lines(agenda.print_day, 'vrijdag'), ['kapper'])

@test(10)
def test_agenda_print_missing_day (test):
    """3. Agenda: print_day print niets voor een dag zonder afspraken"""
    agenda = make_empty("Agenda", dict)
    check("Agenda(), print_day('maandag')", printed_lines(agenda.print_day, 'maandag'), [])
    agenda = filled_agenda()
    check(f"{AGENDA_ADDED}, print_day('dinsdag')", printed_lines(agenda.print_day, 'dinsdag'), [])

@test(10)
def test_movie (test):
    """4. Movie: is_long werkt correct"""
    Movie = get_class("Movie")
    for minutes, expected in [(124, True), (96, False), (120, False), (121, True)]:
        check(f"Movie('Jaws', {minutes}), is_long()", Movie('Jaws', minutes).is_long(), expected)

WATCHLIST_ADDED = "toevoegen van Up (96), Jaws (124), Cars (117) en Heat (124)"

def filled_watchlist():
    """Creates a Watchlist with four movies and returns it with the movies."""
    Movie = get_class("Movie")
    watchlist = make_empty("Watchlist", list)
    movies = [Movie('Up', 96), Movie('Jaws', 124), Movie('Cars', 117), Movie('Heat', 124)]
    for movie in movies:
        watchlist.add(movie)
    return watchlist, movies

def describe_movie(movie, movies, titles):
    """Names the movie by its title in the test, or shows what it is instead."""
    for known, title in zip(movies, titles):
        if movie is known:
            return f"de film {title}"
    return repr(movie)

@test(10)
def test_watchlist_total_minutes (test):
    """4. Watchlist: add en total_minutes werken correct"""
    check("Watchlist(), total_minutes()", make_empty("Watchlist", list).total_minutes(), 0)
    watchlist, movies = filled_watchlist()
    check(f"{WATCHLIST_ADDED}, total_minutes()", watchlist.total_minutes(), 461)

@test(10)
def test_watchlist_longest (test):
    """4. Watchlist: longest geeft het Movie-object van de langste film"""
    watchlist, movies = filled_watchlist()
    titles = ['Up', 'Jaws', 'Cars', 'Heat']
    longest = watchlist.longest()
    check(f"{WATCHLIST_ADDED}, longest()", describe_movie(longest, movies, titles), "de film Jaws")

    up = get_class("Movie")('Up', 96)
    watchlist = make_empty("Watchlist", list)
    watchlist.add(up)
    longest = watchlist.longest()
    check("toevoegen van alleen Up (96), longest()", describe_movie(longest, [up], ['Up']), "de film Up")

BUS_TRIPS = [
    ([(0, 6), (2, 8), (5, 1)], 2, 6),
    ([], 0, 6),
    ([(6, 10)], 0, 10),
    ([(0, 3), (1, 4)], 6, 10),
    ([(10, 0)], 0, 0),
]

def make_bus(capacity):
    """Makes a Bus, also when __init__ asks for the passengers (which start at 0)."""
    Bus = get_class("Bus")
    required = required_params(Bus)
    if required is not None and len(required) == 2:
        # passengers may come first, if only the second name looks like capacity
        if "cap" not in required[0].name and "cap" in required[1].name:
            return Bus(0, capacity)
        return Bus(capacity, 0)
    return Bus(capacity)

@test(10)
def test_bus_str (test):
    """5. Bus: __str__ werkt correct"""
    check("Bus(10), str()", str(make_bus(10)), '0/10 passagiers')
    check("Bus(25), str()", str(make_bus(25)), '0/25 passagiers')

@test(10)
def test_bus_drive (test):
    """5. Bus: drive geeft het aantal achtergebleven mensen"""
    # runs several trips with the same bus, so the passengers stay in the bus
    bus = make_bus(10)
    before = 0
    for stops, left_behind, passengers in BUS_TRIPS:
        call = f"drive({stops}) met {before} passagiers in Bus(10)"
        check(f"{call}, resultaat", bus.drive(stops), left_behind)
        before = passengers

@test(10)
def test_bus_passengers (test):
    """5. Bus: drive past het aantal passagiers aan"""
    # shows the passengers through __str__, because attributes are not read
    bus = make_bus(10)
    before = 0
    for stops, left_behind, passengers in BUS_TRIPS:
        bus.drive(stops)
        call = f"drive({stops}) met {before} passagiers in Bus(10)"
        check(f"{call}, str()", str(bus), f'{passengers}/10 passagiers')
        before = passengers

@test(11)
def show_overview (test):
    """doctest-overzicht"""
    # always fails, because checkpy only shows the table for a failed test
    raise AssertionError(overview_of_file(
        test.fileName, "tentamen_deel_2", ["Agenda", "Movie", "Watchlist", "Bus"]
    ))
