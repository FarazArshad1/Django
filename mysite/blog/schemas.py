from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    slug: str
    body: str
    status: str
    publish: datetime
    tags: list[str]


class PostDetailOut(PostOut):
    similar_posts: list[PostOut]


class PostListOut(BaseModel):
    posts: list[PostOut]
    total_pages: int
    current_page: int
    has_next: bool


class PostListIn(BaseModel):
    page: int = Field(default=1, ge=1)
