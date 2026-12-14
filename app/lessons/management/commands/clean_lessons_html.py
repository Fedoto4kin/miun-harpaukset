import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from lessons.html_cleanup import (
    clean_fixture_objects,
    clean_grammar_comment_html,
    clean_module_html,
    format_diff,
)
from lessons.models import GrammarComment, Module


class Command(BaseCommand):
    help = (
        "Автоматическая чистка HTML в Module.html_content и GrammarComment.html_content "
        "(по фикстуре lessons.json или напрямую в БД)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--fixture",
            default="lessons/fixtures/lessons.json",
            help="Путь к фикстуре lessons.json (по умолчанию lessons/fixtures/lessons.json)",
        )
        parser.add_argument(
            "--db",
            action="store_true",
            help="Применять чистку к записям в текущей БД вместо файла фикстуры",
        )
        parser.add_argument(
            "--write",
            action="store_true",
            help="Сохранить изменения (без этого флага — dry-run)",
        )
        parser.add_argument(
            "--diff",
            action="store_true",
            help="Вывести unified diff по изменённым записям",
        )
        parser.add_argument(
            "--only",
            help="Фильтр diff по метке (например, 'L6.10' или 'GC L4.4')",
        )

    def handle(self, *args, **options):
        if options["db"]:
            self._handle_db(write=options["write"], show_diff=options["diff"])
        else:
            self._handle_fixture(
                fixture=options["fixture"],
                write=options["write"],
                show_diff=options["diff"],
                only=options["only"],
            )

    def _handle_fixture(
        self, fixture: str, write: bool, show_diff: bool, only: str | None
    ):
        path = Path(fixture)
        if not path.is_file():
            alt = Path("/app") / fixture
            if alt.is_file():
                path = alt
            else:
                raise CommandError(f"Фикстура не найдена: {fixture}")

        with path.open(encoding="utf-8") as fh:
            objects = json.load(fh)

        cleaned, changes, totals = clean_fixture_objects(objects)
        mod_n = sum(1 for c in changes if c.model == "lessons.module")
        gc_n = sum(1 for c in changes if c.model == "lessons.grammarcomment")

        self.stdout.write(
            f"Изменено записей: {len(changes)} (модули: {mod_n}, комментарии: {gc_n})"
        )
        for key, val in totals.most_common():
            self.stdout.write(f"  {key}: {val}")

        if show_diff:
            filtered = [c for c in changes if only in c.label] if only else changes
            self.stdout.write("\n" + format_diff(filtered))

        if write:
            with path.open("w", encoding="utf-8") as fh:
                json.dump(cleaned, fh, ensure_ascii=False, indent=4)
                fh.write("\n")
            self.stdout.write(self.style.SUCCESS(f"Сохранено: {path}"))
        else:
            self.stdout.write(
                self.style.NOTICE("Dry-run: файл не изменён (--write для записи).")
            )

    def _handle_db(self, write: bool, show_diff: bool):
        from collections import Counter

        from lessons.html_cleanup import ChangeRecord

        totals: Counter = Counter()
        changes: list[ChangeRecord] = []

        for mod in Module.objects.select_related("lesson").order_by(
            "lesson__number", "number"
        ):
            if not mod.html_content:
                continue
            after, counts = clean_module_html(mod.html_content)
            if after != mod.html_content:
                label = f"L{mod.lesson.number}.{mod.number}"
                changes.append(
                    ChangeRecord(
                        "lessons.module", mod.pk, label, mod.html_content, after, counts
                    )
                )
                totals.update(counts)
                if write:
                    Module.objects.filter(pk=mod.pk).update(html_content=after)

        for gc in GrammarComment.objects.select_related("module__lesson").order_by(
            "module__lesson__number", "module__number"
        ):
            if not gc.html_content:
                continue
            after, counts = clean_grammar_comment_html(gc.html_content)
            if after != gc.html_content:
                label = f"GC L{gc.module.lesson.number}.{gc.module.number}"
                changes.append(
                    ChangeRecord(
                        "lessons.grammarcomment",
                        gc.pk,
                        label,
                        gc.html_content,
                        after,
                        counts,
                    )
                )
                totals.update(counts)
                if write:
                    GrammarComment.objects.filter(pk=gc.pk).update(html_content=after)

        self.stdout.write(f"Изменено записей в БД: {len(changes)}")
        for key, val in totals.most_common():
            self.stdout.write(f"  {key}: {val}")
        if show_diff:
            self.stdout.write("\n" + format_diff(changes))
        if write:
            self.stdout.write(self.style.SUCCESS("БД обновлена."))
        else:
            self.stdout.write(
                self.style.NOTICE("Dry-run: БД не изменена (--write для записи).")
            )
