import re
from dataclasses import dataclass
from typing import Iterable

from django.db.models import Q

from products.models import Product


NAME_MATCH_POINTS = 10
TAG_MATCH_POINTS = 5
DESCRIPTION_MATCH_POINTS = 2
MAX_FUZZY_SCAN_PRODUCTS = 1000


@dataclass(frozen=True)
class KeywordMatch:
    matched: bool
    score: int
    fields: tuple[str, ...]


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip().lower())


def clean_search_query(query: str) -> str:
    return normalize_text(query)


def split_keywords(query: str) -> list[str]:
    cleaned_query = clean_search_query(query)
    if not cleaned_query:
        return []
    return list(dict.fromkeys(cleaned_query.split(" ")))


def _tokenize(value: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalize_text(value))


def _levenshtein_distance(left: str, right: str, max_distance: int) -> int:
    if left == right:
        return 0
    if abs(len(left) - len(right)) > max_distance:
        return max_distance + 1
    if not left or not right:
        return max(len(left), len(right))

    previous_row = list(range(len(right) + 1))
    for left_index, left_char in enumerate(left, start=1):
        current_row = [left_index]
        row_minimum = current_row[0]
        for right_index, right_char in enumerate(right, start=1):
            insert_cost = current_row[right_index - 1] + 1
            delete_cost = previous_row[right_index] + 1
            replace_cost = previous_row[right_index - 1] + (left_char != right_char)
            current_row.append(min(insert_cost, delete_cost, replace_cost))
            row_minimum = min(row_minimum, current_row[-1])

        if row_minimum > max_distance:
            return max_distance + 1
        previous_row = current_row

    return previous_row[-1]


def _allowed_fuzzy_distance(keyword: str) -> int:
    if len(keyword) < 4:
        return 0
    if len(keyword) <= 5:
        return 1
    return 2


def _text_matches_keyword(keyword: str, text: str) -> bool:
    normalized_text = normalize_text(text)
    if not keyword or not normalized_text:
        return False
    if keyword in normalized_text:
        return True

    max_distance = _allowed_fuzzy_distance(keyword)
    if max_distance == 0:
        return False

    return any(
        _levenshtein_distance(keyword, token, max_distance) <= max_distance
        for token in _tokenize(normalized_text)
    )


def _tags_to_text(tags: Iterable[str]) -> str:
    return " ".join(str(tag) for tag in tags if isinstance(tag, str))


def _match_keyword(product: Product, keyword: str) -> KeywordMatch:
    tags = product.tags if isinstance(product.tags, list) else []
    matched_fields = []
    score = 0

    if _text_matches_keyword(keyword, product.product_name):
        matched_fields.append("name")
        score += NAME_MATCH_POINTS
    if _text_matches_keyword(keyword, _tags_to_text(tags)):
        matched_fields.append("tags")
        score += TAG_MATCH_POINTS
    if _text_matches_keyword(keyword, product.product_description):
        matched_fields.append("description")
        score += DESCRIPTION_MATCH_POINTS

    return KeywordMatch(bool(matched_fields), score, tuple(matched_fields))


def _score_product(product: Product, keywords: list[str]) -> tuple[int, str] | None:
    total_score = 0
    matched_fields_by_keyword = []

    for keyword in keywords:
        keyword_match = _match_keyword(product, keyword)
        if not keyword_match.matched:
            return None
        total_score += keyword_match.score
        matched_fields_by_keyword.append(f"{keyword}: {', '.join(keyword_match.fields)}")

    return total_score, "; ".join(matched_fields_by_keyword)


def _candidate_filter_for_keywords(keywords: list[str]) -> Q:
    candidate_filter = Q()
    for keyword in keywords:
        candidate_filter |= (
            Q(product_name__icontains=keyword)
            | Q(product_description__icontains=keyword)
            | Q(tags__icontains=keyword)
        )
    return candidate_filter


def _get_search_candidates(queryset, keywords: list[str]) -> list[Product]:
    candidate_filter = _candidate_filter_for_keywords(keywords)
    candidates = list(queryset.filter(candidate_filter).distinct())

    existing_ids = {product.id for product in candidates}
    fuzzy_candidates = queryset.exclude(id__in=existing_ids).order_by("id")[:MAX_FUZZY_SCAN_PRODUCTS]
    candidates.extend(fuzzy_candidates)
    return candidates


def search_products(query: str, category: str | None = None, limit: int | None = None) -> tuple[int, list[Product]]:
    keywords = split_keywords(query)
    if not keywords:
        return 0, []

    queryset = Product.objects.all()
    if category:
        queryset = queryset.filter(category__iexact=category.strip())

    ranked_products = []
    for product in _get_search_candidates(queryset, keywords):
        scored_product = _score_product(product, keywords)
        if not scored_product:
            continue

        relevance_score, rank_reason = scored_product
        product.relevance_score = relevance_score
        product.rank_reason = rank_reason
        ranked_products.append(product)

    ranked_products.sort(
        key=lambda product: (
            -product.relevance_score,
            product.product_name.lower(),
            product.id,
        )
    )

    total_results = len(ranked_products)
    if limit is not None:
        ranked_products = ranked_products[:limit]

    return total_results, ranked_products


def suggest_products(query: str, limit: int = 5) -> list[Product]:
    keywords = split_keywords(query)
    if not keywords:
        return []

    queryset = Product.objects.all().only("id", "product_name")
    ranked_suggestions = []

    for product in _get_search_candidates(queryset, keywords):
        name_score = 0
        for keyword in keywords:
            if not _text_matches_keyword(keyword, product.product_name):
                name_score = 0
                break
            name_score += NAME_MATCH_POINTS

        if name_score:
            product.relevance_score = name_score
            ranked_suggestions.append(product)

    ranked_suggestions.sort(
        key=lambda product: (
            -product.relevance_score,
            len(product.product_name),
            product.product_name.lower(),
            product.id,
        )
    )
    return ranked_suggestions[:limit]


# Future semantic search upgrade point:
# Add an embedding provider here, persist product vectors, and blend vector similarity
# with keyword relevance after AND keyword filtering has produced eligible candidates.
