export type Salon = {
  id: number;
  name: string;
  address: string;
  district: string;
  category: "salon_kosmetyczny" | "barber_shop";
  min_price: number;
  max_price: number;
  rating: number;
  review_count: number;
  url: string;
};

export type SalonUpdate = Partial<Omit<Salon, "id">>;
