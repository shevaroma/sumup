import { Link, useParams } from "react-router-dom";
import { ApiError } from "../api/client";
import { SalonEditForm } from "../components/salons/salon-edit-form";
import { ErrorState } from "../components/ui/error-state";
import { LoadingState } from "../components/ui/loading-state";
import { useSalon, useUpdateSalon } from "../hooks/use-salons";

export const SalonDetailPage = () => {
  const { salonId } = useParams();
  const id = Number(salonId);
  const { data: salon, isLoading, isError, error, refetch } = useSalon(id);
  const updateSalon = useUpdateSalon();

  if (!Number.isFinite(id) || id <= 0) {
    return <ErrorState message="Invalid salon id." />;
  }

  if (isLoading) {
    return <LoadingState label="Loading salon…" />;
  }

  if (isError || !salon) {
    const message =
      error instanceof ApiError ? error.message : "Failed to load salon.";
    return <ErrorState message={message} onRetry={() => refetch()} />;
  }

  const mutationError =
    updateSalon.error instanceof ApiError
      ? updateSalon.error.message
      : updateSalon.error
        ? "Failed to save changes."
        : undefined;

  return (
    <section className="space-y-6">
      <Link
        to="/"
        className="inline-block text-sm font-medium text-blue-700 hover:text-blue-900"
      >
        ← Back to list
      </Link>

      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-xl font-semibold text-slate-900">{salon.name}</h2>
        <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
          <div>
            <dt className="font-medium text-slate-500">Address</dt>
            <dd className="text-slate-900">{salon.address}</dd>
          </div>
          <div>
            <dt className="font-medium text-slate-500">District</dt>
            <dd className="text-slate-900">{salon.district}</dd>
          </div>
          <div>
            <dt className="font-medium text-slate-500">Price range</dt>
            <dd className="text-slate-900">
              {salon.min_price}–{salon.max_price} PLN
            </dd>
          </div>
          <div>
            <dt className="font-medium text-slate-500">Rating</dt>
            <dd className="text-slate-900">
              {salon.rating.toFixed(1)} ({salon.review_count} reviews)
            </dd>
          </div>
          <div className="sm:col-span-2">
            <dt className="font-medium text-slate-500">URL</dt>
            <dd>
              <a
                href={salon.url}
                target="_blank"
                rel="noreferrer"
                className="break-all text-blue-700 hover:underline"
              >
                {salon.url}
              </a>
            </dd>
          </div>
        </dl>
      </div>

      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <SalonEditForm
          key={salon.id}
          salon={salon}
          isPending={updateSalon.isPending}
          errorMessage={mutationError}
          onSubmit={(data) => updateSalon.mutate({ id: salon.id, data })}
        />
        {updateSalon.isSuccess && (
          <p className="mt-3 text-sm text-green-700" role="status">
            Salon updated successfully.
          </p>
        )}
      </div>
    </section>
  );
};
