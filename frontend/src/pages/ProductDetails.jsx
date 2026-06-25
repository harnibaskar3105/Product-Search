import { ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import LoadingSpinner from "../components/LoadingSpinner";
import { getApiError, productApi } from "../services/api";

function formatDate(value) {
  if (!value) {
    return "N/A";
  }
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export default function ProductDetails() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadProduct = async () => {
      setIsLoading(true);
      setError("");
      try {
        const { data } = await productApi.details(id);
        setProduct(data);
      } catch (detailsError) {
        setError(getApiError(detailsError));
      } finally {
        setIsLoading(false);
      }
    };

    loadProduct();
  }, [id]);

  if (isLoading) {
    return <LoadingSpinner label="Loading product details" />;
  }

  if (error) {
    return <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>;
  }

  if (!product) {
    return (
      <div className="panel px-6 py-12 text-center">
        <h1 className="text-xl font-bold text-slate-950">Product not found</h1>
      </div>
    );
  }

  const tags = Array.isArray(product.tags) ? product.tags : [];

  return (
    <div className="space-y-5">
      <Link to="/dashboard" className="inline-flex items-center gap-2 text-sm font-bold text-teal-800">
        <ArrowLeft size={16} aria-hidden="true" />
        Back to dashboard
      </Link>

      <article className="panel overflow-hidden">
        <div className="border-b border-stone-200 bg-white p-6">
          <div className="mb-4 flex flex-wrap gap-2">
            <Link
              to={`/category/${encodeURIComponent(product.category)}`}
              className="rounded-md bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-900"
            >
              {product.category}
            </Link>
            {product.relevance_score !== undefined && (
              <span className="rounded-md bg-teal-50 px-2.5 py-1 text-xs font-bold text-teal-800">
                Score {Number(product.relevance_score).toFixed(2)}
              </span>
            )}
          </div>
          <h1 className="text-3xl font-bold text-slate-950">{product.product_name}</h1>
          <p className="mt-4 max-w-4xl text-base leading-7 text-slate-600">{product.product_description}</p>
        </div>

        <div className="grid gap-6 p-6 lg:grid-cols-[1fr_320px]">
          <section>
            <h2 className="text-sm font-bold uppercase tracking-wide text-slate-500">Tags</h2>
            {tags.length > 0 ? (
              <div className="mt-3 flex flex-wrap gap-2">
                {tags.map((tag) => (
                  <span key={tag} className="rounded-md bg-stone-100 px-2.5 py-1.5 text-sm font-medium text-slate-700">
                    {tag}
                  </span>
                ))}
              </div>
            ) : (
              <p className="mt-3 text-sm text-slate-500">No tags available.</p>
            )}

            {product.rank_reason && (
              <div className="mt-6 rounded-md border border-stone-200 bg-stone-50 p-4">
                <h2 className="text-sm font-bold uppercase tracking-wide text-slate-500">Rank reason</h2>
                <p className="mt-2 text-sm leading-6 text-slate-700">{product.rank_reason}</p>
              </div>
            )}
          </section>

          <aside className="rounded-lg border border-stone-200 bg-stone-50 p-5">
            <h2 className="text-sm font-bold uppercase tracking-wide text-slate-500">Product information</h2>
            <dl className="mt-4 space-y-4 text-sm">
              <div>
                <dt className="font-semibold text-slate-500">Product ID</dt>
                <dd className="mt-1 text-slate-950">{product.id}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">Category</dt>
                <dd className="mt-1 text-slate-950">{product.category}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">Created</dt>
                <dd className="mt-1 text-slate-950">{formatDate(product.created_at)}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500">Updated</dt>
                <dd className="mt-1 text-slate-950">{formatDate(product.updated_at)}</dd>
              </div>
            </dl>
          </aside>
        </div>
      </article>
    </div>
  );
}
