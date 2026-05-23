import { type SyntheticEvent, useState } from "react";
import type { Salon, SalonUpdate } from "../../types/salon";

type FormState = {
  name: string;
  address: string;
  district: string;
  min_price: string;
  max_price: string;
  rating: string;
  review_count: string;
  url: string;
};

const salonToForm = (salon: Salon): FormState => ({
  name: salon.name,
  address: salon.address,
  district: salon.district,
  min_price: String(salon.min_price),
  max_price: String(salon.max_price),
  rating: String(salon.rating),
  review_count: String(salon.review_count),
  url: salon.url,
});

const formToUpdate = (form: FormState): SalonUpdate => ({
  name: form.name,
  address: form.address,
  district: form.district,
  min_price: Number(form.min_price),
  max_price: Number(form.max_price),
  rating: Number(form.rating),
  review_count: Number(form.review_count),
  url: form.url,
});

export const SalonEditForm = ({
  salon,
  isPending,
  errorMessage,
  onSubmit,
}: {
  salon: Salon;
  isPending: boolean;
  errorMessage?: string;
  onSubmit: (data: SalonUpdate) => void;
}) => {
  const [form, setForm] = useState<FormState>(() => salonToForm(salon));

  const handleChange = (field: keyof FormState, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e: SyntheticEvent<HTMLFormElement>) => {
    e.preventDefault();
    onSubmit(formToUpdate(form));
  };

  const fields: { key: keyof FormState; label: string; type?: string }[] = [
    { key: "name", label: "Name" },
    { key: "address", label: "Address" },
    { key: "district", label: "District" },
    { key: "min_price", label: "Min price (PLN)", type: "number" },
    { key: "max_price", label: "Max price (PLN)", type: "number" },
    { key: "rating", label: "Rating", type: "number" },
    { key: "review_count", label: "Review count", type: "number" },
    { key: "url", label: "URL" },
  ];

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <h3 className="text-sm font-semibold text-slate-800">Edit salon</h3>
      <div className="grid gap-4 sm:grid-cols-2">
        {fields.map(({ key, label, type = "text" }) => (
          <label key={key} className="flex flex-col gap-1 text-sm">
            <span className="font-medium text-slate-700">{label}</span>
            <input
              type={type}
              step={type === "number" ? "any" : undefined}
              required
              value={form[key]}
              onChange={(e) => handleChange(key, e.target.value)}
              className="rounded-md border border-slate-300 bg-white px-3 py-2 text-slate-900 shadow-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </label>
        ))}
      </div>
      {errorMessage && (
        <p className="text-sm text-red-700" role="alert">
          {errorMessage}
        </p>
      )}
      <button
        type="submit"
        disabled={isPending}
        className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isPending ? "Saving…" : "Save changes"}
      </button>
    </form>
  );
};
