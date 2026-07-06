from pydantic import BaseModel


class EmailRequest(BaseModel):
    recipient: str
    subject: str
    body: str


class EmailResult(BaseModel):
    sent: bool
    message: str
