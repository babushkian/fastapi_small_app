from pydantic import BaseModel, ConfigDict
from typing import Optional



class UserRead(BaseModel):
    id: int
    username: str
    is_active: bool =True
    model_config = ConfigDict(from_attributes=True)


class RegisterUser(BaseModel):
    username: str
    password: str

    model_config = ConfigDict(from_attributes=True, extra="forbid")

class LoginUser(RegisterUser):
    pass

