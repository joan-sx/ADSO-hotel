from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

class RoomBase(BaseModel):
    room_number: str = Field(..., min_length=1, max_length=20)
    type: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = ""
    price_per_night: Decimal = Field(..., gt=0)
    capacity: int = Field(..., ge=1)
    discount_percentage: Decimal = Field(default=0, ge=0, le=100)
    amenities: List[str] = []
    status: str = "disponible"
    images: List[str] = []

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel): 
    room_number: Optional[str] = Field(None, min_length=1, max_length= 20)
    type: Optional[str] = Field(None, min_length=1, max_length=50)
    description:Optional[str] = None
    price_per_night:Optional[Decimal] = Field(None, gt=0)
    capacity:Optional[int] = Field(None, ge=1)
    discount_percentage:Optional[Decimal] = Field(None, ge=0, le=100)
    amenities:Optional[List[str]] = None
    status:Optional[str] = None
    images:Optional[List[str]] = None

class RoomResponse(RoomBase):
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: str

    class Config:
        from_attributes = True #activa el modo ORM DE JSON A DICT


