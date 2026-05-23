import { Link } from "react-router-dom";
import type { Salon } from "../../types/salon";

export const SalonCard = ({ salon }: { salon: Salon }) => {
  return (
    <Link
      to={`/salons/${salon.id}`}
      className="block rounded-lg border border-slate-200 bg-white p-4 shadow-sm transition hover:border-blue-300 hover:shadow-md"
    >
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-medium text-slate-900">{salon.name}</h3>
        <span className="shrink-0 rounded-full bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-700">
          {salon.rating.toFixed(1)} ★
        </span>
      </div>
      <p className="mt-1 text-sm text-slate-600">{salon.address}</p>
      <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-500">
        <span className="rounded bg-slate-100 px-2 py-1">{salon.district}</span>
        <span>
          {salon.min_price}–{salon.max_price} PLN
        </span>
        <span>{salon.review_count} reviews</span>
      </div>
    </Link>
  );
};
