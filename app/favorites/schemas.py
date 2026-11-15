from pydantic import BaseModel

class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    trip_id: int

    model_config = {
        "from_attributes": True
    }
