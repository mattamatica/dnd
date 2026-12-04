import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

# Single Responsibility & Dependency Inversion: Abstraction for reading names
class NameReader(ABC):
    @abstractmethod
    def read_names(self) -> List[str]:
        pass

class FileNameReader(NameReader):
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def read_names(self) -> List[str]:
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        with open(self.file_path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]

# Single Responsibility: Represents a parsed person's name
class PersonName:
    def __init__(self, full_name: str):
        parts = full_name.split()
        if len(parts) < 2 or len(parts) > 4:
            raise ValueError(f"Invalid name format (must have 1 last name and 1-3 given names): {full_name}")
        self.last_name = parts[-1]
        self.given_names = parts[:-1]
        self.full_name = full_name

    @property
    def sort_key(self):
        return (self.last_name.lower(), [g.lower() for g in self.given_names])

# Single Responsibility: Sorting logic
class NameSorter:
    def sort(self, names: List[PersonName]) -> List[PersonName]:
        return sorted(names, key=lambda p: p.sort_key)

# Single Responsibility & Dependency Inversion: Abstraction for outputting names
class NameWriter(ABC):
    @abstractmethod
    def write(self, names: List[PersonName]) -> None:
        pass

class ConsoleNameWriter(NameWriter):
    def write(self, names: List[PersonName]) -> None:
        for person in names:
            print(person.full_name)

class FileNameWriter(NameWriter):
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def write(self, names: List[PersonName]) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            for person in names:
                f.write(f"{person.full_name}\n")

class CompositeNameWriter(NameWriter):
    def __init__(self, writers: List[NameWriter]):
        self.writers = writers

    def write(self, names: List[PersonName]) -> None:
        for writer in self.writers:
            writer.write(names)

# Orchestrator
class NameSorterApp:
    def __init__(self, reader: NameReader, sorter: NameSorter, writer: NameWriter):
        self.reader = reader
        self.sorter = sorter
        self.writer = writer

    def run(self) -> None:
        raw_names = self.reader.read_names()
        people = [PersonName(name) for name in raw_names]
        sorted_people = self.sorter.sort(people)
        self.writer.write(sorted_people)

def main():
    if len(sys.argv) < 2:
        print("Usage: name-sorter <file-path>")
        sys.exit(1)

    input_file = sys.argv[1]
    reader = FileNameReader(input_file)
    sorter = NameSorter()
    writer = CompositeNameWriter([
        ConsoleNameWriter(),
        FileNameWriter("sorted-names-list.txt")
    ])

    app = NameSorterApp(reader, sorter, writer)
    app.run()

if __name__ == "__main__":
    main()
