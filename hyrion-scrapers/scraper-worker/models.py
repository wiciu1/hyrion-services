from datetime import datetime

from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List

class JobOfferDto(BaseModel):
    title: str
    company: str
    url: HttpUrl
    location: str
    experience_level: str = Field(default="Junior", description="Staż, Junior, Mid, Senior, Expert")
    salary_from: Optional[int] = None
    salary_to: Optional[int] = None
    currency: Optional[str] = None
    salary_schedule: Optional[str] = Field(default="monthly", description="Okres rozliczeniowy: monthly, hourly")
    skills: List[str] = []
    remote: bool = False
    source_platform: str
    created_at: Optional[datetime] = None
    valid_through: Optional[datetime] = None
    original_id: str
