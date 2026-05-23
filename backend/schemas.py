from typing import Optional

from pydantic import BaseModel, ConfigDict


class SalonSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    address: str
    district: str
    min_price: float
    max_price: float
    rating: float
    review_count: int
    url: str
    category: str


class SalonUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    district: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    url: Optional[str] = None
    category: Optional[str] = None
