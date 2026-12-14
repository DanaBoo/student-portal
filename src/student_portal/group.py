"""Академічна група."""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from statistics import fmean

from student_portal.exceptions import DuplicateStudentError, StudentNotFoundError
from student_portal.grades import ECTS_LETTERS
from student_portal.people import Student


@dataclass
class Group:
    """Група студентів, доступних за ідентифікатором."""

    name: str
    students: dict[int, Student] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self.students.values())

    def add(self, student: Student) -> None:
        if student.id in self.students:
            raise DuplicateStudentError(f"студент з id={student.id} уже є в групі")
        self.students[student.id] = student

    def get(self, student_id: int) -> Student:
        try:
            return self.students[student_id]
        except KeyError:
            raise StudentNotFoundError(f"студента з id={student_id} немає") from None

    def remove(self, student_id: int) -> Student:
        student = self.get(student_id)
        del self.students[student_id]
        return student

    def next_id(self) -> int:
        return max(self.students, default=0) + 1

    def find(self, query: str) -> list[Student]:
        return [
            student
            for student in self
            if query.casefold() in student.last_name.casefold()
        ]

    def ranking(self) -> list[Student]:
        return sorted(
            self,
            key=lambda student: (
                student.average() is None,
                -(student.average() or 0),
                student.last_name,
            ),
        )

    def average(self) -> float | None:
        averages = [avg for student in self if (avg := student.average()) is not None]
        return fmean(averages) if averages else None

    def courses(self) -> set[str]:
        return {grade.course for student in self for grade in student.grades}

    def ects_distribution(self) -> dict[str, int]:
        counts = Counter(grade.ects for student in self for grade in student.grades)
        return {letter: counts[letter] for letter in ECTS_LETTERS if counts[letter] > 0}
