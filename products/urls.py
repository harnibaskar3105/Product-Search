from django.urls import path

from products.views import ProductCategoryView, ProductCreateView, ProductDetailView, ProductSearchView, ProductSuggestionView


urlpatterns = [
    path("suggestions", ProductSuggestionView.as_view(), name="product-suggestions"),
    path("search", ProductSearchView.as_view(), name="product-search"),
    path("category/<str:category>", ProductCategoryView.as_view(), name="product-category"),
    path("<int:id>", ProductDetailView.as_view(), name="product-detail"),
    path("", ProductCreateView.as_view(), name="product-create"),
]
