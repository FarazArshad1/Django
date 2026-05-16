from datetime import datetime

from pydantic import BaseModel


class PostOut(BaseModel):
    title: str
    slug: str
    body: str
    status: str
    publish: datetime


class PostListOut(BaseModel):
    posts: list[PostOut]
