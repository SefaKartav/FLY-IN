"""Parser for the Fly-in map files."""

from models import Graph, TypeZone, Zone

class ParseError(Exception):
    """Error raised when a map file cannot be parsed.

    Attributes:
        line_number: The number of the wrong line in the file.
        reason: Why the line is wrong
    """

    def __init__(self, line_number: int, reason: str) -> None:
        """Create the error message like "Line 12: reason".

        Args:
            line_ number: The number of the wrong line in the file.
            reason: Why the line is wrong
        """
        self.line_number = line_number
        self.reason = reason
        super().__init__(f"Line {line_number}: {reason}")


class MapParser:
    """Read the map file line by line"""

    _LINE_TYPES = {"start_hub", "hub", "end_hub", "connection"}
    _ZONE_KEYS = {"zone", "color", "max_drones"}

    def parse(self, path: str) -> None:
        """Read the map file and print its useful lines.

        Comments and empty lines are skipped.

        Args:
            path: The path of the map file.
        """
        nb_drones: int | None = None
        graph = Graph()
        with open(path, encoding="utf-8") as map_file:
            for line_number, raw_line in enumerate(map_file, start=1):
                line = raw_line.partition("#")[0].strip()
                if not line:
                    continue
                if nb_drones is None:
                    nb_drones = self._parse_nb_drones(line_number, line)
                    print("drones:", nb_drones)
                    continue
                self._parse_line(line_number, line)
        if nb_drones is None:
            raise ParseError(1, "the map is empty, expected 'nb_drones:'")
        print("zones:", len(graph.all_zone))

    def _parse_nb_drones(self, line_number: int, line: str) -> int:
        """Read the number of drones from the first useful line.

        Args:
            line_number: The number of the line in the file.
            line: The cleaned line.

        Returns:
            The number of drones.

        Raises:
            ParseError: If the line is not 'nb_drones: <positive integer>'.
        """
        keyword, _, value = line.partition(":")
        if keyword.strip() != "nb_drones":
            raise ParseError(
                line_number, "first line must be 'nb_drones: <number>'"
            )
        try:
            nb_drones = int(value)
        except ValueError:
            raise ParseError(
                line_number, f"inval,d number of drones '{value.strip()}'"
            ) from None
        if nb_drones <= 0:
            raise ParseError(line_number, "nb_drones must be positive")
        return nb_drones

    def _parse_line(self, line_number: int, line: str, graph: Graph) -> None:
        """Check the type of a line that comes after nb_drones.

        Args:
            line_number: The number of the line in the file.
            line: The cleaned line.

        Raises:
            ParseError: If the ':' is missing, nb_drones is repeated,
                or the line type is unknown.
        """
        keyword, separator, text = line.partition(":")
        keyword = keyword.strip()
        if not separator:
            raise ParseError(line_number, "missing ':'")
        if keyword == "nb_drones":
            raise ParseError(line_number, "duplicate nb_drones")
        if keyword not in self._LINE_TYPES:
            raise ParseError(line_number, f"unknown line type '{keyword}'")
        if keyword != "connection":
            zone = self._parse_zone(line_number, keyword, text)
            if keyword != "hub" and not zone.zone_type.is_passable:
                raise ParseError(line_number, f"{keyword} cannot be blocked")
            try:
                graph.add_zone(zone)
                if keyword == "start_hub":
                    graph.set_start(zone.name)
                elif keyword == "end_hub":
                    graph.set_end(zone.name)
            except ValueError as err:
                raise ParseError(line_number, str(err)) from None


    def _split_metadata(self, line_number: int, text: str) -> tuple[str, str]:
        """Split a text into its main part and its metadata.

        Args:
            line_number: The number of the line in the file.
            text: The text after the ':' of the line.

        Returns:
            The main part and the text inside the brackets. The second
            one is empty if there is no metadata.

        Raises:
            ParseError: If the brackets are not correct.
        """
        main, bracket, rest = text.partition("[")
        main = main.strip()
        if not bracket:
            return main, ""
        rest = rest.strip()
        if not rest.endswith("]"):
            raise ParseError(line_number, "metadata must end with ']'")
        inside = rest[:-1]
        if "[" in inside or "]" in inside:
            raise ParseError(line_number, "too many brackets in metadata")
        return main, inside.strip()

    def _parse_metadata(
            self, line_number: int, text: str, allowed: set[str]
    ) -> dict[str, str]:
        """Convert the text inside the brackets to a dictionary.

        Args:
            line_number: The number of the line in the file.
            text: The text inside the brackets.
            allowed: The keys that can be used on this line.

        Returns:
            The metadata keys and their values, all as strings.

        Raises:
            ParseError: If a tag is wrong, unknown or repeated.
        """
        metadata: dict[str, str] = {}
        for tag in text.split():
            key, seperator, value = tag.partition("=")
            if not seperator:
                raise ParseError(line_number, f"missing '=' in '{tag}'")
            if key not in allowed:
                raise ParseError(line_number, f"unknown metadata '{key}'")
            if key in metadata:
                raise ParseError(line_number, f"dublicate metadata '{key}'")
            if not value:
                raise ParseError(line_number, f"empty value for '{key}'")
            metadata[key] = value
        return metadata
