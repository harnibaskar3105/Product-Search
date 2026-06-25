from rest_framework import serializers

from products.models import Product


class ProductSerializer(serializers.ModelSerializer):
    relevance_score = serializers.IntegerField(read_only=True)
    rank_reason = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "product_name",
            "product_description",
            "category",
            "tags",
            "created_at",
            "updated_at",
            "relevance_score",
            "rank_reason",
        )
        read_only_fields = ("id", "created_at", "updated_at", "relevance_score", "rank_reason")


class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id", "product_name", "product_description", "category", "tags")
        read_only_fields = ("id",)

    def validate_product_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Product name is required.")
        return value

    def validate_product_description(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Product description is required.")
        return value

    def validate_category(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Category is required.")
        return value

    def validate_tags(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Tags must be a list.")
        cleaned_tags = []
        for tag in value:
            if not isinstance(tag, str) or not tag.strip():
                raise serializers.ValidationError("Each tag must be a non-empty string.")
            cleaned_tags.append(tag.strip())
        return cleaned_tags


class ProductSuggestionSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="product_name", read_only=True)

    class Meta:
        model = Product
        fields = ("id", "name")
