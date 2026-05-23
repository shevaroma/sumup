import { apiFetch } from "./client";
import type { Salon, SalonUpdate } from "../types/salon";

export const fetchSalons = (): Promise<Salon[]> => apiFetch<Salon[]>("/salons");

export const fetchSalon = (id: number): Promise<Salon> =>
  apiFetch<Salon>(`/salons/${id}`);

export const updateSalon = (id: number, data: SalonUpdate): Promise<Salon> =>
  apiFetch<Salon>(`/salons/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
