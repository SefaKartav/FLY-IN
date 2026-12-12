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
    name: str
    x: int
    y: int
    zone_type: TypeZone = TypeZone.NORMAL
    color: str | None = None
    max_drones: int = 1
