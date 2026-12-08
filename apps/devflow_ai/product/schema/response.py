from ninja import Schema


class CommonSuccess(Schema):
    success: bool = True
    message: str
    data: dict | None = None



class CommonError(Schema):
    success: bool = False
    message: str

