# allow import of common modules from the parent directory
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ast
import contextlib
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

# ---- functions ----

@test(10)
def test_playlists_per_artist (test):
    """1. playlists_per_artist werkt correct"""
    func = get_defined_function("playlists_per_artist", "playlist_per_artist", "playlists_per_artists")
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
    name = fname("playlists_per_artist", "playlist_per_artist", "playlists_per_artists")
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
    func = get_defined_function("cheapest_shops", "cheapest_shop")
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

@test(10)
def test_agenda (test):
    """3. Agenda werkt correct"""
    agenda = get_class("Agenda")()
    check("Agenda()", agenda.appointments, {})
    agenda.add('maandag', 'tandarts')
    agenda.add('vrijdag', 'kapper')
    agenda.add('maandag', 'zwemmen')
    added = "add('maandag', 'tandarts'), add('vrijdag', 'kapper') en add('maandag', 'zwemmen')"
    appointments = {'maandag': ['tandarts', 'zwemmen'], 'vrijdag': ['kapper']}
    check(added, agenda.appointments, appointments)
    check(f"{added}, count('maandag')", agenda.count('maandag'), 2)
    check(f"{added}, count('vrijdag')", agenda.count('vrijdag'), 1)
    check(f"{added}, count('dinsdag')", agenda.count('dinsdag'), 0)
    check(f"{added}, print_day('maandag')", printed_lines(agenda.print_day, 'maandag'), ['tandarts', 'zwemmen'])
    check(f"{added}, print_day('dinsdag')", printed_lines(agenda.print_day, 'dinsdag'), [])
    check("count() en print_day()", agenda.appointments, appointments)
    check("add() op een ander object, Agenda()", get_class("Agenda")().appointments, {})

@test(10)
def test_movie (test):
    """4a. Movie werkt correct"""
    Movie = get_class("Movie")
    movie = Movie('Jaws', 124)
    check("Movie('Jaws', 124), title", movie.title, 'Jaws')
    check("Movie('Jaws', 124), minutes", movie.minutes, 124)
    for minutes, expected in [(124, True), (96, False), (120, False), (121, True)]:
        check(f"Movie('Jaws', {minutes}), is_long()", Movie('Jaws', minutes).is_long(), expected)

@test(10)
def test_watchlist (test):
    """4b. Watchlist werkt correct"""
    Movie = get_class("Movie")
    watchlist = get_class("Watchlist")()
    check("Watchlist()", watchlist.movies, [])
    check("Watchlist(), total_minutes()", watchlist.total_minutes(), 0)
    for title, minutes in [('Up', 96), ('Jaws', 124), ('Cars', 117), ('Heat', 124)]:
        watchlist.add(Movie(title, minutes))
    added = "toevoegen van Up (96), Jaws (124), Cars (117) en Heat (124)"
    titles = ['Up', 'Jaws', 'Cars', 'Heat']
    check(f"{added}, titels in movies", [m.title for m in watchlist.movies], titles)
    check(f"{added}, total_minutes()", watchlist.total_minutes(), 461)
    check(f"{added}, longest().title", watchlist.longest().title, 'Jaws')
    check("longest(), titels in movies", [m.title for m in watchlist.movies], titles)

    watchlist = get_class("Watchlist")()
    watchlist.add(Movie('Up', 96))
    check("toevoegen van alleen Up (96), longest().title", watchlist.longest().title, 'Up')

@test(10)
def test_bus (test):
    """5. Bus werkt correct"""
    Bus = get_class("Bus")
    bus = Bus(10)
    check("Bus(10), capacity", bus.capacity, 10)
    check("Bus(10), passengers", bus.passengers, 0)
    check("Bus(10), str()", str(bus), '0/10 passagiers')

    # runs several trips with the same bus, so the passengers stay in the bus
    trips = [
        ([(0, 6), (2, 8), (5, 1)], 2, 6),
        ([], 0, 6),
        ([(6, 10)], 0, 10),
        ([(0, 3), (1, 4)], 6, 10),
        ([(10, 0)], 0, 0),
    ]
    for stops, left_behind, passengers in trips:
        before = bus.passengers
        call = f"drive({stops}) met {before} passagiers in Bus(10)"
        check(f"{call}, resultaat", bus.drive(stops), left_behind)
        check(f"{call}, passengers", bus.passengers, passengers)
        check(f"{call}, str()", str(bus), f'{passengers}/10 passagiers')

@test(11)
def show_overview (test):
    """doctest-overzicht"""
    # always fails, because checkpy only shows the table for a failed test
    raise AssertionError(overview_of_file(
        test.fileName, "tentamen_deel_2", ["Agenda", "Movie", "Watchlist", "Bus"]
    ))
