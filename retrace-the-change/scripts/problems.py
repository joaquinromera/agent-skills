"""A finding from checking a tour: errors block the build, warnings don't."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Problem:
    level: str
    where: str
    message: str

    def __str__(self):
        return f"{self.level.upper():7} {self.where}: {self.message}"


def error(where, message):
    return Problem("error", where, message)


def warning(where, message):
    return Problem("warning", where, message)
