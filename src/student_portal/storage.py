"""Збереження групи у файлі JSON."""

import json
from datetime import date
from pathlib import Path
from typing import Any

from student_portal.exceptions import StorageError
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student


def group_to_dict(group: Group) -> dict[str, Any]:
    return {
        "name": group.name,
        "students": [
            {
                "id": s.id,
                "first_name": s.first_name,
                "last_name": s.last_name,
                "grades": [
                    {
                        "course": g.course,
                        "score": g.score,
                        "graded_on": g.graded_on.isoformat(),
                    }
                    for g in s.grades
                ],
            }
            for s in group
        ],
    }


def save_group(group: Group, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(group_to_dict(group), file, ensure_ascii=False, indent=2)


def group_from_dict(data: dict[str, Any]) -> Group:
    group = Group(data["name"])

    for item in data["students"]:
        grades = [
            Grade(
                course=grade["course"],
                score=grade["score"],
                graded_on=date.fromisoformat(grade["graded_on"]),
            )
            for grade in item.get("grades", [])
        ]

        student = Student(
            id=item["id"],
            first_name=item["first_name"],
            last_name=item["last_name"],
            grades=grades,
        )

        group.add(student)

    return group


def load_group(path: Path) -> Group:
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return group_from_dict(data)

    except FileNotFoundError as error:
        raise StorageError(f"файл даних не знайдено: {path}") from error

    except (KeyError, TypeError, ValueError) as error:
        raise StorageError(f"файл {path} має неправильний формат: {error}") from error

    except OSError as error:
        raise StorageError(f"не вдалося прочитати файл {path}: {error}") from error
