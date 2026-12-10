from pydantic import BaseModel, Field, ConfigDict
from typing import List

class Package(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: int
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    length: float = Field(gt=0)
    weight: float = Field(gt=0)

class PackingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    packages: List[Package]

class Placement(BaseModel):
    package_id: int
    x: float
    y: float
    z: float
    oriented_width: float
    oriented_height: float
    oriented_length: float
    weight: float

class PackedBox(BaseModel):
    box_type: str
    dimensions: dict
    max_weight: float
    total_weight: float
    packages: List[Placement]

class PackingResponse(BaseModel):
    boxes_required: int
    boxes: List[PackedBox]
    unpacked_package_ids: List[int] = []
