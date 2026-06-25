import csv
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from products.models import Product


class Command(BaseCommand):
    help = "Import products from a CSV file."

    def add_arguments(self, parser):
        parser.add_argument(
            "csv_file",
            type=str,
            nargs="?",
            default=str(settings.BASE_DIR / "products_data.csv"),
            help="Path to the products CSV file."
        )

    def handle(self, *args, **options):
        csv_path = Path(options["csv_file"])

        if not csv_path.exists() or not csv_path.is_file():
            raise CommandError(f"CSV file not found: {csv_path}")

        imported = 0
        failed = 0

        products_to_create = []

        with csv_path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            required_fields = {
                "product_name",
                "product_description",
                "category",
                "tags",
            }

            missing_fields = required_fields - set(reader.fieldnames or [])

            if missing_fields:
                raise CommandError(
                    f"Missing required CSV fields: {', '.join(sorted(missing_fields))}"
                )

            for row in reader:
                try:
                    product_name = (
                        row.get("product_name") or ""
                    ).strip()

                    product_description = (
                        row.get("product_description") or ""
                    ).strip()

                    category = (
                        row.get("category") or ""
                    ).strip()

                    tags = self._parse_tags(
                        row.get("tags", "")
                    )

                    if not (
                        product_name
                        and product_description
                        and category
                    ):
                        failed += 1
                        continue

                    products_to_create.append(
                        Product(
                            product_name=product_name,
                            product_description=product_description,
                            category=category,
                            tags=tags,
                        )
                    )

                except (
                    TypeError,
                    ValueError,
                    json.JSONDecodeError,
                ):
                    failed += 1

        try:
            with transaction.atomic():
                Product.objects.bulk_create(
                    products_to_create,
                    batch_size=1000,
                )

            imported = len(products_to_create)

        except IntegrityError as exc:
            raise CommandError(
                f"Import failed due to a database integrity error: {exc}"
            ) from exc

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported: {imported}"
            )
        )

        self.stdout.write(
            self.style.ERROR(
                f"Failed: {failed}"
            )
        )

    def _parse_tags(self, value):
        raw_value = (value or "").strip()

        if not raw_value:
            return []

        if raw_value.startswith("["):
            tags = json.loads(raw_value)

            if not isinstance(tags, list):
                raise ValueError(
                    "Tags JSON must be a list."
                )

            return [
                str(tag).strip()
                for tag in tags
                if str(tag).strip()
            ]

        return [
            tag.strip()
            for tag in raw_value.split(",")
            if tag.strip()
        ]
