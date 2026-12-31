from argparse import ArgumentParser
from datetime import timedelta
from itertools import cycle
from typing import Any

from decouple import config
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from task_manager.models import Comment, Position, Tag, Task, TaskType

type TaskData = tuple[
    str,  # name
    str,  # task type
    Task.Priority,
    Task.Status,
    int,  # deadline offset
    bool,  # is_completed
    bool,  # is_archived
    list[str],  # assignees
    list[str],  # tags
]


class Command(BaseCommand):
    help = "Create demo positions, workers, task types, tags, tasks, and comments."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete all users, tasks and comments before loading demo data.",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        if not settings.DEBUG:
            raise CommandError("Demo data can only be created in debug mode.")

        if not options["reset"]:
            raise CommandError(
                "No data changed. Use --reset to replace ALL users, tasks and comments."
            )

        demo_password = config("DEMO_PASSWORD", default="")
        if not demo_password.strip():
            raise CommandError("Set DEMO_PASSWORD in .env.")

        verbose = options["verbosity"] > 0
        if verbose:
            self.stdout.write(self.style.MIGRATE_HEADING("TASK MANAGER  /  Demo data"))
            self.stdout.write(f"Database: {connection.settings_dict['NAME']}")
            self.stdout.write(self.style.WARNING("Replacing all users, tasks and comments."))

        counts = self._populate(demo_password)

        if verbose:
            self.stdout.write()
            self.stdout.write(self.style.MIGRATE_HEADING("Demo records"))
            for label, count in counts.items():
                self.stdout.write(f"  {label:<22} {self.style.SUCCESS(f'{count:>4}')}")
            self.stdout.write()
            self.stdout.write(self.style.SUCCESS("Demo data created successfully."))

    @transaction.atomic
    def _populate(self, demo_password: str) -> dict[str, int]:
        positions_data = [
            (
                "Backend Developer",
                "Develops server-side application logic, APIs, databases, and integrations.",
            ),
            (
                "Frontend Developer",
                "Builds user interfaces, implements layouts, and improves user experience.",
            ),
            (
                "Project Manager",
                "Plans project execution, coordinates the team, and monitors deadlines.",
            ),
            (
                "QA Engineer",
                "Tests application functionality, finds bugs, and verifies requirements.",
            ),
            (
                "UI/UX Designer",
                "Designs user interfaces, prototypes, and improves product usability.",
            ),
            (
                "DevOps Engineer",
                (
                    "Maintains deployment pipelines, cloud infrastructure, and monitoring "
                    "systems."
                ),
            ),
        ]

        positions = {
            name: Position.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )[0]
            for name, description in positions_data
        }

        user_model = get_user_model()
        Comment.objects.all().delete()
        Task.objects.all().delete()
        user_model.objects.all().delete()

        workers_data = [
            (
                "andrii_backend",
                "Andrii",
                "Koval",
                "andrii.backend@example.com",
                "Backend Developer",
                False,
            ),
            (
                "olena_backend",
                "Olena",
                "Shevchenko",
                "olena.backend@example.com",
                "Backend Developer",
                False,
            ),
            (
                "bohdan_backend",
                "Bohdan",
                "Mazur",
                "bohdan.backend@example.com",
                "Backend Developer",
                False,
            ),
            (
                "yaroslav_backend",
                "Yaroslav",
                "Tkachenko",
                "yaroslav.backend@example.com",
                "Backend Developer",
                True,
            ),
            (
                "max_frontend",
                "Max",
                "Bondarenko",
                "max.frontend@example.com",
                "Frontend Developer",
                False,
            ),
            (
                "sofia_frontend",
                "Sofia",
                "Melnyk",
                "sofia.frontend@example.com",
                "Frontend Developer",
                False,
            ),
            (
                "marta_frontend",
                "Marta",
                "Polishchuk",
                "marta.frontend@example.com",
                "Frontend Developer",
                False,
            ),
            (
                "ihor_frontend",
                "Ihor",
                "Lysenko",
                "ihor.frontend@example.com",
                "Frontend Developer",
                False,
            ),
            ("anna_pm", "Anna", "Kravchenko", "anna.pm@example.com", "Project Manager", True),
            (
                "dmytro_pm",
                "Dmytro",
                "Petrenko",
                "dmytro.pm@example.com",
                "Project Manager",
                False,
            ),
            (
                "oleksii_pm",
                "Oleksii",
                "Marchenko",
                "oleksii.pm@example.com",
                "Project Manager",
                False,
            ),
            ("ihor_qa", "Ihor", "Moroz", "ihor.qa@example.com", "QA Engineer", False),
            (
                "natalia_qa",
                "Natalia",
                "Savchenko",
                "natalia.qa@example.com",
                "QA Engineer",
                False,
            ),
            ("oleh_qa", "Oleh", "Fedorenko", "oleh.qa@example.com", "QA Engineer", False),
            (
                "vlad_designer",
                "Vlad",
                "Rudenko",
                "vlad.designer@example.com",
                "UI/UX Designer",
                False,
            ),
            (
                "ira_designer",
                "Ira",
                "Hrytsenko",
                "ira.designer@example.com",
                "UI/UX Designer",
                False,
            ),
            (
                "victoria_designer",
                "Victoria",
                "Kushnir",
                "victoria.designer@example.com",
                "UI/UX Designer",
                False,
            ),
            (
                "roman_devops",
                "Roman",
                "Stepanenko",
                "roman.devops@example.com",
                "DevOps Engineer",
                True,
            ),
            (
                "kateryna_devops",
                "Kateryna",
                "Pavlenko",
                "kateryna.devops@example.com",
                "DevOps Engineer",
                False,
            ),
            (
                "mykola_devops",
                "Mykola",
                "Kozak",
                "mykola.devops@example.com",
                "DevOps Engineer",
                False,
            ),
        ]

        workers = {}

        for (
            username,
            first_name,
            last_name,
            email,
            position_name,
            is_superuser,
        ) in workers_data:
            create_user = (
                user_model.objects.create_superuser
                if is_superuser
                else user_model.objects.create_user
            )
            workers[username] = create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                position=positions[position_name],
                is_active=True,
                password=demo_password,
            )

        task_types_data = [
            ("Bug", "A defect or incorrect behavior that must be fixed."),
            ("Feature", "A new functionality or capability requested for the product."),
            (
                "Breaking Change",
                "A modification that may affect existing functionality or compatibility.",
            ),
            (
                "Refactoring",
                "Improvement of code structure without changing business behavior.",
            ),
            (
                "Testing",
                "Verification of application functionality, quality, and reliability.",
            ),
            ("Documentation", "Creation or update of technical, API, or user documentation."),
            ("Unspecified", "A task that has not yet been assigned a specific type."),
        ]

        task_types = {
            name: TaskType.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )[0]
            for name, description in task_types_data
        }

        tag_names = [
            "backend",
            "frontend",
            "api",
            "database",
            "bugfix",
            "ui",
            "ux",
            "testing",
            "documentation",
            "devops",
            "security",
            "performance",
            "urgent",
            "refactoring",
            "authentication",
            "dashboard",
            "kanban",
            "export",
            "forms",
            "deployment",
            "permissions",
            "profile",
            "comments",
            "statistics",
            "i18n",
            "responsive",
            "cleanup",
        ]

        tags = {name: Tag.objects.get_or_create(name=name)[0] for name in tag_names}

        today = timezone.localdate()

        tasks_data: list[TaskData] = [
            (
                "Improve dashboard statistics cards",
                "Feature",
                Task.Priority.HIGH,
                Task.Status.IN_PROGRESS,
                5,
                False,
                False,
                ["anna_pm", "andrii_backend", "sofia_frontend", "ihor_qa"],
                ["dashboard", "statistics", "backend", "frontend"],
            ),
            (
                "Fix task status update endpoint",
                "Bug",
                Task.Priority.CRITICAL,
                Task.Status.TODO,
                2,
                False,
                False,
                ["yaroslav_backend", "max_frontend", "natalia_qa", "anna_pm"],
                ["api", "bugfix", "kanban", "urgent"],
            ),
            (
                "Add archive visibility for done tasks",
                "Feature",
                Task.Priority.HIGH,
                Task.Status.DONE,
                -2,
                True,
                False,
                ["bohdan_backend", "marta_frontend", "oleh_qa"],
                ["kanban", "backend", "frontend"],
            ),
            (
                "Refactor task filtering mixin",
                "Refactoring",
                Task.Priority.MEDIUM,
                Task.Status.IN_PROGRESS,
                7,
                False,
                False,
                ["olena_backend", "dmytro_pm", "ihor_qa"],
                ["refactoring", "forms", "backend"],
            ),
            (
                "Write tests for export views",
                "Testing",
                Task.Priority.MEDIUM,
                Task.Status.DONE,
                -1,
                True,
                True,
                ["natalia_qa", "kateryna_devops", "andrii_backend"],
                ["testing", "export", "backend"],
            ),
            (
                "Improve profile avatar upload flow",
                "Feature",
                Task.Priority.MEDIUM,
                Task.Status.TODO,
                6,
                False,
                False,
                ["ira_designer", "sofia_frontend", "bohdan_backend", "oleh_qa"],
                ["profile", "ui", "ux", "forms"],
            ),
        ]

        base_titles = [
            "Fix login page spacing",
            "Add worker search filters",
            "Improve task detail comments",
            "Create responsive kanban layout",
            "Optimize worker list queryset",
            "Add Ukrainian translations",
            "Update deployment documentation",
            "Fix permissions for task update",
            "Improve tag statistics page",
            "Add task print page",
            "Clean duplicated CSS rules",
            "Add tests for dashboard view",
            "Improve form validation messages",
            "Fix mobile sidebar behavior",
            "Add project release notes",
            "Improve task type charts",
            "Add account restore flow",
            "Fix comment edit behavior",
            "Improve database query performance",
            "Add deadline range filters",
            "Prepare production settings",
            "Improve accessibility labels",
            "Add CSV export formatting",
            "Add JSON export formatting",
            "Fix inactive worker badge",
            "Improve worker detail page",
            "Add empty state for task list",
            "Improve pagination with filters",
            "Fix task delete confirmation",
            "Add security checks for comments",
            "Improve frontend card layout",
            "Update admin search fields",
            "Add smoke tests for reference pages",
            "Improve error pages design",
        ]

        worker_groups = cycle(
            [
                ["andrii_backend", "max_frontend", "ihor_qa"],
                ["olena_backend", "sofia_frontend", "anna_pm", "natalia_qa"],
                ["bohdan_backend", "marta_frontend", "vlad_designer", "oleh_qa"],
                ["yaroslav_backend", "dmytro_pm", "roman_devops"],
                ["max_frontend", "ira_designer", "kateryna_devops", "ihor_qa"],
                ["sofia_frontend", "victoria_designer", "olena_backend", "anna_pm"],
                ["bohdan_backend", "mykola_devops", "natalia_qa"],
                ["andrii_backend", "dmytro_pm", "marta_frontend", "oleh_qa"],
                ["roman_devops", "kateryna_devops", "yaroslav_backend"],
                ["oleksii_pm", "vlad_designer", "max_frontend", "ihor_qa"],
            ]
        )

        task_type_cycle = cycle(
            [
                "Bug",
                "Feature",
                "Refactoring",
                "Testing",
                "Documentation",
                "Breaking Change",
                "Unspecified",
            ]
        )

        priority_cycle = cycle(
            [
                Task.Priority.LOW,
                Task.Priority.MEDIUM,
                Task.Priority.HIGH,
                Task.Priority.URGENT,
                Task.Priority.CRITICAL,
            ]
        )

        status_cycle = cycle(
            [
                Task.Status.BACKLOG,
                Task.Status.TODO,
                Task.Status.IN_PROGRESS,
                Task.Status.DONE,
            ]
        )

        tag_groups = cycle(
            [
                ["backend", "api", "database"],
                ["frontend", "ui", "responsive"],
                ["testing", "bugfix", "urgent"],
                ["documentation", "deployment"],
                ["kanban", "dashboard", "statistics"],
                ["security", "permissions", "authentication"],
                ["profile", "forms", "ux"],
                ["export", "api", "backend"],
                ["refactoring", "cleanup", "performance"],
                ["comments", "frontend", "backend"],
            ]
        )

        for index, title in enumerate(base_titles, start=1):
            status = next(status_cycle)
            is_completed = status == Task.Status.DONE
            is_archived = is_completed and index % 3 == 0

            tasks_data.append(
                (
                    title,
                    next(task_type_cycle),
                    next(priority_cycle),
                    status,
                    (index - 1) % 18 + 1,
                    is_completed,
                    is_archived,
                    next(worker_groups),
                    next(tag_groups),
                )
            )

        comment_texts = [
            (
                "I reviewed this task and the current direction looks good. The main logic "
                "is clear, but we should still check the edge cases before merging. I will "
                "continue watching the related changes."
            ),
            (
                "The implementation looks stable from my side. I suggest checking how this "
                "behaves with real data and several assigned workers. After that, we can "
                "move it closer to completion."
            ),
            (
                "I found one small area that may need extra attention. It is not blocking, "
                "but it could affect the user experience. I will add more notes after "
                "another review."
            ),
            (
                "This part is ready for testing. Please verify the main flow, the empty "
                "state, and the behavior with invalid input. If everything passes, we can "
                "mark it as done."
            ),
            (
                "I updated the related section and checked the current behavior locally. The "
                "task still needs a final review from another team member. Overall, it looks "
                "consistent with the project style."
            ),
        ]

        comment_cycle = cycle(comment_texts)

        for (
            title,
            task_type_name,
            priority,
            status,
            deadline_shift,
            is_completed,
            is_archived,
            assignee_usernames,
            task_tag_names,
        ) in tasks_data:
            task, _ = Task.objects.get_or_create(
                name=title,
                defaults={
                    "description": (
                        f"{title} is part of the demo project workflow. "
                        "The goal of this task is to improve the application in a realistic "
                        "way. "
                        "The assigned team should discuss the requirements, implement the "
                        "needed changes, and review the final result. "
                        "This task is also useful for testing filters, statuses, priorities, "
                        "assignees, tags, and comments. "
                        "It should look like a real task that could appear in a production "
                        "task manager."
                    ),
                    "deadline": today + timedelta(days=deadline_shift),
                    "priority": priority,
                    "status": status,
                    "is_completed": is_completed,
                    "is_archived": is_archived,
                    "task_type": task_types[task_type_name],
                },
            )

            task.assignees.set(workers[username] for username in assignee_usernames)
            task.tags.set(tags[name] for name in task_tag_names)

            for user in task.assignees.all()[:3]:
                Comment.objects.get_or_create(
                    task=task,
                    user=user,
                    content=next(comment_cycle),
                )

        return {
            "Positions": len(positions),
            "Workers": len(workers),
            "  Superusers": sum(user.is_superuser for user in workers.values()),
            "Task types": len(task_types),
            "Tags": len(tags),
            "Tasks": Task.objects.count(),
            "  Completed": Task.objects.filter(is_completed=True).count(),
            "  Archived": Task.objects.filter(is_archived=True).count(),
            "Comments": Comment.objects.count(),
        }
