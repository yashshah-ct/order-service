from pydantic import BaseModel


class OrderCreate(BaseModel):
    total_cents: int


class OrderResponse(BaseModel):
    id: str
    user_id: str
    total_cents: int
    status: str
    created_at: str

    class Config:
        from_attributes = True
