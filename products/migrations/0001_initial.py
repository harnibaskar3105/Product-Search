# Generated manually for the Rivyou assignment.
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("product_name", models.CharField(max_length=255)),
                ("product_description", models.TextField()),
                ("category", models.CharField(max_length=100)),
                ("tags", models.JSONField(default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["product_name"],
                "indexes": [
                    models.Index(fields=["category"], name="product_category_idx"),
                    models.Index(fields=["product_name"], name="product_name_idx"),
                ],
                "constraints": [
                    models.UniqueConstraint(fields=("product_name", "category"), name="unique_product_name_category"),
                ],
            },
        ),
    ]
