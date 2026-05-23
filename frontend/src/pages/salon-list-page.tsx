import { useMemo, useState } from "react";
import { SalonCard } from "../components/salons/salon-card";
import { SalonFilters } from "../components/salons/salon-filters";
import { ErrorState } from "../components/ui/error-state";
import { LoadingState } from "../components/ui/loading-state";
import { useSalons } from "../hooks/use-salons";
import { ApiError } from "../api/client";

export const SalonListPage = () => {
  const { data: salons, isLoading, isError, error, refetch } = useSalons();
  const [search, setSearch] = useState("");
  const [district, setDistrict] = useState("");
  const [category, setCategory] = useState("");

  const districts = useMemo(() => {
    if (!salons) return [];
    return [...new Set(salons.map((s) => s.district))].sort((a, b) =>
      a.localeCompare(b),
    );
  }, [salons]);

  const filteredSalons = useMemo(() => {
    if (!salons) return [];
    const query = search.trim().toLowerCase();
    return salons.filter((salon) => {
      const matchesDistrict = !district || salon.district === district;
      const matchesSearch = !query || salon.name.toLowerCase().includes(query);
      const matchesCategory = !category || salon.category === category;
      return matchesDistrict && matchesSearch && matchesCategory;
    });
  }, [salons, search, district, category]);

  if (isLoading) {
    return <LoadingState label="Loading salons…" />;
  }

  if (isError) {
    const message =
      error instanceof ApiError
        ? error.message
        : "Failed to load salons. Is the backend running on port 8000?";
    return <ErrorState message={message} onRetry={() => refetch()} />;
  }

  return (
    <section className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">Salons</h2>
        <p className="mt-1 text-sm text-slate-600">
          {filteredSalons.length} of {salons?.length ?? 0} shown
        </p>
      </div>

      <SalonFilters
        search={search}
        district={district}
        category={category}
        districts={districts}
        onSearchChange={setSearch}
        onDistrictChange={setDistrict}
        onCategoryChange={setCategory}
      />

      {filteredSalons.length === 0 ? (
        <p className="py-8 text-center text-sm text-slate-500">
          No salons match your filters.
        </p>
      ) : (
        <ul className="grid gap-3 sm:grid-cols-2">
          {filteredSalons.map((salon) => (
            <li key={salon.id}>
              <SalonCard salon={salon} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
};
