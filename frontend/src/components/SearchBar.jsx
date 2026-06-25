import { Search } from "lucide-react";

const fallbackCategories = [
  "Smartphones",
  "Laptops",
  "Tablets",
  "Audio",
  "Accessories",
  "Wearables",
  "Cameras",
  "Gaming",
];

export default function SearchBar({
  query,
  category,
  categories = [],
  isLoading,
  onQueryChange,
  onCategoryChange,
  onSubmit,
}) {
  const categoryOptions = Array.from(new Set([...categories, ...fallbackCategories])).filter(Boolean).sort();

  return (
    <form onSubmit={onSubmit} className="panel p-4 sm:p-5">
      <div className="grid gap-3 lg:grid-cols-[1fr_240px_auto]">
        <label className="block">
          <span className="mb-1.5 block text-sm font-semibold text-slate-700">Search products</span>
          <input
            className="input"
            type="search"
            value={query}
            onChange={(event) => onQueryChange(event.target.value)}
            placeholder="Search for smartphone, camera, laptop..."
          />
        </label>

        <label className="block">
          <span className="mb-1.5 block text-sm font-semibold text-slate-700">Category</span>
          <select className="input" value={category} onChange={(event) => onCategoryChange(event.target.value)}>
            <option value="">All categories</option>
            {categoryOptions.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>

        <div className="flex items-end">
          <button type="submit" disabled={isLoading || !query.trim()} className="btn-primary w-full lg:w-auto">
            <Search size={16} aria-hidden="true" />
            Search
          </button>
        </div>
      </div>
    </form>
  );
}
