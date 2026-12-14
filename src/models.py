"""Data models for the Fly-in drone project."""

from enum import Enum
from dataclasses import dataclass


class TypeZone(Enum):
    """This field specifies the type"""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    @property
    def is_passable(self) -> bool:
        """If the type is valid, the drone can enter."""
        return self is not TypeZone.BLOCKED

    @property
    def is_priority(self) -> bool:
        """This function only checks Type Zone.PRIORITY."""
        return self is TypeZone.PRIORITY

    @property
    def move_cost(self) -> int:
        """If TypeZone is not in a RESTRICTED or BLOCKED state,
        it will return 1.
        Because RESTRICTED and BLOCKED is special"""
        if self is TypeZone.BLOCKED:
            raise ValueError(
                f"Zone type '{self.value}' cannot be entered, "
                "so it has no move cost. Check is_passable first.")
        if self is TypeZone.RESTRICTED:
            return 2
        return 1


@dataclass(frozen=True)
class Zone:
    """A zone on the map.

    Attributes:
        name: The name of the zone.
        x: The x position of the zone.
        y: The y position of the zone.
        zone_type: The type of the zone. Default is NORMAL.
        color: The color of the zone, or None.
        max_drones: The number of drones the zone can hold. Default is 1.
    """

    name: str
    x: int
    y: int
    zone_type: TypeZone = TypeZone.NORMAL
    color: str | None = None
    max_drones: int = 1


@dataclass(frozen=True)
class Connection:
    """Which connections lead out from the junction?
        Where does this connection take me?
        How many drones have already passed
        through this connection during this round?"""
    first_zone: str
    second_zone: str
    max_link_capacity: int = 1

    @property
    def name(self) -> str:
        """Return the name of the connection, like "a-b"."""
        return (f"{self.first_zone}-{self.second_zone}")

    @property
    def key(self) -> frozenset[str]:
        """Return the two zone names as a set.
        The order is not important, so "a-b" and "b-a" have the same key.
        """
        return frozenset((self.first_zone, self.second_zone))

    def other_end(self, zone_name: str) -> str:
        """Return the zone at the other end of the connection.
        Args:
            zone_name: The name of one end of the connection.
        Returns:
            The name of the zone at the other end.
        Raises:
            ValueError: If the zone is not an end of this connection.
        """
        if zone_name == self.first_zone:
            return self.second_zone
        if zone_name == self.second_zone:
            return self.first_zone
        raise ValueError(
            f"Zone '{zone_name}' is not an end of cpnnection "
            f"'{self.name}'."
        )


class Graph:
    """Hold all zones and connections of the map."""
    def __init__(self) -> None:
        """Create an empty graph."""
        self._zones: dict[str, Zone] = {}
        self._adjacency: dict[str, list[Connection]] = {}
        self._seen_keys: set[frozenset[str]] = set()
        self._start: str | None = None
        self._end: str | None = None

    def add_zone(self, zone: Zone) -> None:
        if zone.name in self._zones:
            raise ValueError(f"dublicate zone name '{zone.name}'")
        self._zones[zone.name] = zone
        self._adjacency[zone.name] = []

    def get_zone(self, name: str) -> Zone:
        if name not in self._zones:
            raise ValueError(f"unknow zone '{name}'")
        return self._zones[name]

    def add_connection(self, connection: Connection) -> None:
        self.get_zone(connection.first_zone)
        self.get_zone(connection.second_zone)
        if connection.first_zone == connection.second_zone:
            raise ValueError(
                f"connection '{connection.name}' links a zone to itself"
            )
        if connection.key in self._seen_keys:
            raise ValueError(f"dublicate connection '{connection.name}'")
        self._seen_keys.add(connection.key)
        self._adjacency[connection.first_zone].append(connection)
        self._adjacency[connection.second_zone].append(connection)

    def neighbors(self, name: str) -> list[Connection]:
        self.get_zone(name)
        return list(self._adjacency[name])

    def set_start(self, name: str) -> None:
        self.get_zone(name)
        if self._start is not None:
            raise ValueError(f"multiple start hubs")
        self._start = name
        
    def set_end(self, name: str) -> None:
        self.get_zone(name)
        if self._end is not None:
            raise ValueError(f"multiple start hubs")
        self._end = name