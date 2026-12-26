"""Parser for the Fly-in map files."""


class ParseError(Exception):
    """Error raised when a map file cannot be parsed.

    Attributes:
        line_number: The number of tje wrong line in the file.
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

    def parse(self, path: str) -> str:
        """Read the map file and print its useful lines.

        Comments and empty lines are skipped.

        Args:
            path: The path of the map file.
        """

        with open(path, encoding="utf-8") as map_file:
            for line_number, raw_line in enumerate(map_file, start=1):
                line = raw_line.partition("#")[0].strip()
                if not line:
                    continue
                print(line_number, line)
