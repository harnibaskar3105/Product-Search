import { useEffect, useMemo, useState } from "react";
import LoadingSpinner from "../components/LoadingSpinner";
import ProductCard from "../components/ProductCard";
import SearchBar from "../components/SearchBar";
import { getApiError, productApi } from "../services/api";

export default function Dashboard() {
  const [query, setQuery] = useState("smartphone");
  const [category, setCategory] = useState("");
  const [results, setResults] = useState([]);
  const [totalResults, setTotalResults] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [hasSearched, setHasSearched] = useState(false);

  const categories = useMemo(
    () => Array.from(new Set(results.map((product) => product.category).filter(Boolean))),
    [results],
  );

  const runSearch = async ({ nextQuery = query, nextCategory = category } = {}) => {
    if (!nextQuery.trim()) {
      return;
    }

    setIsLoading(true);
    setError("");
    setHasSearched(true);

    try {
      const { data } = await productApi.search({ query: nextQuery.trim(), category: nextCategory });
      const nextResults = data.results || [];
      setResults(nextResults);
      setTotalResults(data.total_results ?? nextResults.length);
    } catch (searchError) {
      setResults([]);
      setTotalResults(0);
      setError(getApiError(searchError));
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    runSearch({ nextQuery: "smartphone", nextCategory: "" });
  }, []);

  const handleSubmit = (event) => {
    event.preventDefault();
    runSearch();
  };

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-[1fr_280px] md:items-end">
        <div>
          <p className="text-sm font-semibold uppercase tracking-wide text-teal-800">Dashboard</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-950 sm:text-4xl">Product discovery</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            Search products by name, category, tags, and description with ranked relevance from the Rivyou API.
          </p>
        </div>
        <div className="panel p-5">
          <p className="text-sm font-semibold text-slate-500">Total products found</p>
          <p className="mt-2 text-4xl font-bold text-slate-950">{totalResults}</p>
        </div>
      </section>

      <SearchBar
        query={query}
        category={category}
        categories={categories}
        isLoading={isLoading}
        onQueryChange={setQuery}
        onCategoryChange={setCategory}
        onSubmit={handleSubmit}
      />

      {error && <div className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}

      {isLoading && <LoadingSpinner label="Searching products" />}

      {!isLoading && !error && hasSearched && results.length === 0 && (
        <div className="panel px-6 py-12 text-center">
          <h2 className="text-xl font-bold text-slate-950">No products found</h2>
          <p className="mt-2 text-sm text-slate-600">Try a broader keyword or clear the category filter.</p>
        </div>
      )}

      {!isLoading && results.length > 0 && (
        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {results.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </section>
      )}
    </div>
  );
}
