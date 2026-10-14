from pydantic import field_validator
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DateTimeModel(BaseModel):
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default_factory=datetime.now)

    @field_validator("created_at","updated_at", mode="before")
    def default_datetime(cls,value:datetime) -> datetime:
        return value or datetime.now()


