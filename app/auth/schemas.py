from pydantic import BaseModel, ConfigDict, Field


class UserRead(BaseModel):
    id: int
    username: str
    is_active: bool = True


class RegisterUser(BaseModel):
    # TODO надо сделать нормализацию имени(как минимум удаление пробелов)
    username: str = Field(min_length=3, max_length=24)
    password: str = Field(min_length=4, max_length=32)

    # model_config = ConfigDict(extra="forbid")


class LoginUser(BaseModel):
    username: str
    password: str

    # model_config = ConfigDict(extra="forbid")

class ChangePassword(BaseModel):
    old_password: str = Field(min_length=4, max_length=32)
    new_password: str = Field(min_length=4, max_length=32)

    # model_config = ConfigDict(extra="forbid")
