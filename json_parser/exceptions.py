class JSONParseError(Exception):
    def __init__(self, message: str, line: int = 0, column: int = 0) -> None:
        self.line = line
        self.column = column
        super().__init__(f"{message} (line {line}, column {column})")


class JSONFileError(Exception):
    def __init__(self, message: str, path: str = "") -> None:
        self.path = path
        super().__init__(f"{message}: {path}" if path else message)
