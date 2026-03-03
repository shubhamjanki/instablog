from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, AnyUrl


class BlogBase(BaseModel):
    title: str
    content: str
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    url: AnyUrl


class BlogCreate(BlogBase):
    pass


class BlogResponse(BlogBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True
