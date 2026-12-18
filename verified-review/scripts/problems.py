"""Collects what is wrong with a review before the page is built."""


class Problems:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, message):
        self.errors.append(f"{where}: {message}")

    def warn(self, where, message):
        self.warnings.append(f"{where}: {message}")

    @property
    def ok(self):
        return not self.errors

    def report(self):
        lines = [f"ERROR {line}" for line in self.errors] + [f"warning {line}" for line in self.warnings]
        verdict = "OK" if self.ok else f"{len(self.errors)} errors. Fix them and run again."
        return "\n".join(lines + [verdict])
