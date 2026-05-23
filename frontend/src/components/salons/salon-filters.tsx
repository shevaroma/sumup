export const SalonFilters = ({
  search,
  district,
  category,
  districts,
  onSearchChange,
  onDistrictChange,
  onCategoryChange,
}: {
  search: string;
  district: string;
  category: string;
  districts: string[];
  onSearchChange: (value: string) => void;
  onDistrictChange: (value: string) => void;
  onCategoryChange: (value: string) => void;
}) => {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
      <label className="flex flex-1 flex-col gap-1 text-sm">
        <span className="font-medium text-slate-700">Search by name</span>
        <input
          type="search"
          value={search}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="e.g. Barber"
          className="rounded-md border border-slate-300 bg-white px-3 py-2 text-slate-900 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
        />
      </label>
      <label className="flex w-full flex-col gap-1 text-sm sm:w-56">
        <span className="font-medium text-slate-700">District</span>
        <select
          value={district}
          onChange={(e) => onDistrictChange(e.target.value)}
          className="rounded-md border border-slate-300 bg-white px-3 py-2 text-slate-900 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
        >
          <option value="">All districts</option>
          {districts.map((d) => (
            <option key={d} value={d}>
              {d}
            </option>
          ))}
        </select>
      </label>
      <label className="flex w-full flex-col gap-1 text-sm sm:w-56">
        <span className="font-medium text-slate-700">Category</span>
        <select
          value={category}
          onChange={(e) => onCategoryChange(e.target.value)}
          className="rounded-md border border-slate-300 bg-white px-3 py-2 text-slate-900 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
        >
          <option value="">All categories</option>
          <option value="salon_kosmetyczny">Beauty Salon</option>
          <option value="barber_shop">Barbershop</option>
        </select>
      </label>
    </div>
  );
};
