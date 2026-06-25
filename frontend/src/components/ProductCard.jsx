import { ArrowUpRight } from "lucide-react";
import { Link } from "react-router-dom";

function formatScore(score) {
  if (score === null || score === undefined || score === "") {
    return "N/A";
  }
  return Number(score).toFixed(2);
}

export default function ProductCard({ product }) {
  const tags = Array.isArray(product.tags) ? product.tags : [];

  return (
    <article className="panel flex h-full flex-col p-5 transition hover:-translate-y-0.5 hover:border-teal-300">
      <div className="flex flex-1 flex-col gap-4">
        <div>
          <div className="mb-3 flex items-start justify-between gap-3">
            <span className="rounded-md bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-900">
              {product.category || "Uncategorized"}
            </span>
            <span className="rounded-md bg-teal-50 px-2.5 py-1 text-xs font-bold text-teal-800">
              Score {formatScore(product.relevance_score)}
            </span>
          </div>
          <h2 className="text-lg font-bold leading-snug text-slate-950">{product.product_name}</h2>
          {product.product_description && (
            <p className="mt-2 line-clamp-3 text-sm leading-6 text-slate-600">{product.product_description}</p>
          )}
        </div>

        {tags.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {tags.map((tag) => (
              <span key={tag} className="rounded-md bg-stone-100 px-2 py-1 text-xs font-medium text-slate-600">
                {tag}
              </span>
            ))}
          </div>
        )}

        {product.rank_reason && (
          <p className="rounded-md border border-stone-200 bg-stone-50 px-3 py-2 text-sm text-slate-600">
            {product.rank_reason}
          </p>
        )}
      </div>

      <Link to={`/products/${product.id}`} className="mt-5 inline-flex items-center gap-2 text-sm font-bold text-teal-800">
        View details
        <ArrowUpRight size={16} aria-hidden="true" />
      </Link>
    </article>
  );
}
