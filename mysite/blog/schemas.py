from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    slug: str
    body: str
    status: str
    publish: datetime


class PostListOut(BaseModel):
    posts: list[PostOut]
    total_pages: int
    current_page: int
    has_next: bool
