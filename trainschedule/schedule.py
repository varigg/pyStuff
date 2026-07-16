"""Reachability in a train timetable, as a search over (station, time) states.

The timetable maps train id -> ordered list of stations; the index in the
list is the time the train calls at that station. A passenger standing at
a station may board any train that departs there at or after the
passenger's current time, and arrives at the next station one tick later.

Because trains run on a schedule, plain station-to-station reachability is
not enough: an edge is usable only if the train has not already passed.
The trick is to run a breadth-first search over (station, arrival time)
states instead of stations — a time-expanded graph.
"""

from collections import deque

Timetable = dict[int, list[str]]
Departures = dict[str, list[tuple[int, str]]]


def build_graph(schedule: Timetable) -> Departures:
    """Map each station to its departures as (departure time, next station)."""
    graph: Departures = {}
    for stops in schedule.values():
        for station in stops:
            graph.setdefault(station, [])
        for time, station in enumerate(stops[:-1]):
            graph[station].append((time, stops[time + 1]))
    return graph


def path_exists(schedule: Timetable, origin: str, destination: str) -> bool:
    """Return True if a passenger at `origin` at time 0 can reach `destination`."""
    if origin == destination:
        return True

    graph = build_graph(schedule)
    queue = deque([(origin, 0)])
    visited = {(origin, 0)}

    while queue:
        station, current_time = queue.popleft()
        for departure_time, next_station in graph.get(station, []):
            if departure_time < current_time:
                continue  # this train has already left
            if next_station == destination:
                return True
            state = (next_station, departure_time + 1)
            if state not in visited:
                visited.add(state)
                queue.append(state)

    return False
