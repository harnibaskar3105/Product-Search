from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from products.serializers import ProductCreateSerializer, ProductSerializer, ProductSuggestionSerializer
from products.services import search_products, suggest_products


class ProductSearchPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class ProductSearchView(APIView):
    @extend_schema(
        tags=["Products"],
        summary="Search products",
        parameters=[
            OpenApiParameter("q", str, OpenApiParameter.QUERY, required=True),
            OpenApiParameter("category", str, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("page", int, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("page_size", int, OpenApiParameter.QUERY, required=False),
        ],
        responses={200: ProductSerializer(many=True), 400: OpenApiResponse(description="Bad Request")},
    )
    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response({"error": "Query parameter 'q' is required."}, status=status.HTTP_400_BAD_REQUEST)

        category = request.query_params.get("category")
        _, products = search_products(query=query, category=category)
        paginator = ProductSearchPagination()
        paginated_products = paginator.paginate_queryset(products, request, view=self)
        serializer = ProductSerializer(paginated_products, many=True)
        return paginator.get_paginated_response(serializer.data)


class ProductSuggestionView(APIView):
    @extend_schema(
        tags=["Products"],
        summary="Autocomplete product suggestions",
        parameters=[
            OpenApiParameter("q", str, OpenApiParameter.QUERY, required=True),
        ],
        responses={200: ProductSuggestionSerializer(many=True), 400: OpenApiResponse(description="Bad Request")},
    )
    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response({"error": "Query parameter 'q' is required."}, status=status.HTTP_400_BAD_REQUEST)

        suggestions = suggest_products(query=query, limit=5)
        serializer = ProductSuggestionSerializer(suggestions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_url_kwarg = "id"

    @extend_schema(tags=["Products"], summary="Get product detail")
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProductCategoryView(APIView):
    @extend_schema(
        tags=["Products"],
        summary="List products by category",
        parameters=[
            OpenApiParameter("page", int, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("page_size", int, OpenApiParameter.QUERY, required=False),
        ],
        responses={200: ProductSerializer(many=True), 404: OpenApiResponse(description="Not Found")},
    )
    def get(self, request, category):
        products = Product.objects.filter(category__iexact=category).order_by("product_name")
        paginator = ProductSearchPagination()
        paginated_products = paginator.paginate_queryset(products, request, view=self)
        serializer = ProductSerializer(paginated_products, many=True)
        return paginator.get_paginated_response(serializer.data)


class ProductCreateView(generics.CreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductCreateSerializer

    @extend_schema(tags=["Products"], summary="Create product")
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        response_serializer = ProductSerializer(product)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
