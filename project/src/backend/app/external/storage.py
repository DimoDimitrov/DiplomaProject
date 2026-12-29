from pathlib import Path


class FileStorage:
    """One local folder (STORAGE_DIR). Each file is named by its ID from the database."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def save(self, name: str, data: bytes) -> None:
        """Raises FileExistsError: a stored file is never overwritten."""
        with (self.folder / name).open("xb") as file:
            file.write(data)

    def open(self, name: str) -> bytes:
        """Raises FileNotFoundError if the file is missing."""
        return (self.folder / name).read_bytes()

    def delete(self, name: str) -> None:
        """Deleting a missing file is not an error."""
        (self.folder / name).unlink(missing_ok=True)

    def is_up(self) -> bool:
        return self.folder.is_dir()
