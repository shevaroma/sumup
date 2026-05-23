import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchSalon, fetchSalons, updateSalon } from "../api/salons";
import type { SalonUpdate } from "../types/salon";

export const salonKeys = {
  all: ["salons"] as const,
  detail: (id: number) => ["salons", id] as const,
};

export const useSalons = () => {
  return useQuery({
    queryKey: salonKeys.all,
    queryFn: fetchSalons,
  });
};

export const useSalon = (id: number) => {
  return useQuery({
    queryKey: salonKeys.detail(id),
    queryFn: () => fetchSalon(id),
    enabled: Number.isFinite(id) && id > 0,
  });
};

export const useUpdateSalon = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: SalonUpdate }) =>
      updateSalon(id, data),
    onSuccess: (salon) => {
      queryClient.setQueryData(salonKeys.detail(salon.id), salon);
      queryClient.invalidateQueries({ queryKey: salonKeys.all });
    },
  });
};
