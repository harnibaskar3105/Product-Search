import { ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import LoadingSpinner from "../components/LoadingSpinner";
import ProductCard from "../components/ProductCard";
import { getApiError, productApi } from "../services/api";

export default function CategoryPage() {
  const { category } = useParams();
  const decodedCategory = decodeURIComponent(category || "");
  const [products, setProducts] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadCategory = async () => {
      setIsLoading(true);
      setError("");
      try {
        const { data } = await productApi.byCategory(decodedCategory);
        setProducts(data || []);
      } catch (categoryError) {
        setProducts([]);
        setError(getApiError(categoryError));
      } finally {
        setIsLoading(false);
      }
    };

    loadCategory();
  }, [decodedCategory]);

  return (
    <div className="space-y-5">
      <Link to="/dashboard" className="inline-flex items-center gap-2 text-sm font-bold text-teal-800">
        <ArrowLeft size={16} aria-hidden="true" />
        Back to dashboard
      </Link>

      <section className="grid gap-3 sm:grid-cols-[1fr_auto] sm:items-end">
        <div>
          <p className="text-sm font-semibold uppercase tracking-wide text-teal-800">Category</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-950">{decodedCategory}</h1>
        </div>
        <div className="panel px-5 py-4">
          <p className="text-sm font-semibold text-slate-500">Products</p>
          <p className="mt-1 text-3xl font-bold text-slate-950">{products.length}</p>
        </div>
      </section>

      {isLoading && <LoadingSpinner label="Loading category products" />}

      {error && <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}

      {!isLoading && !error && products.length === 0 && (
        <div className="panel px-6 py-12 text-center">
          <h2 className="text-xl font-bold text-slate-950">No products in this category</h2>
          <p className="mt-2 text-sm text-slate-600">Try another category or search from the dashboard.</p>
        </div>
      )}

      {!isLoading && products.length > 0 && (
        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </section>
      )}
    </div>
  );
}
