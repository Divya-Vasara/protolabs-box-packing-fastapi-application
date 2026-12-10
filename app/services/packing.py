from dataclasses import dataclass, field
from itertools import permutations
from typing import List, Tuple
from app.schemas import Package

# Catalogue is deliberately kept in one easy-to-edit location.
BOX_TYPES = [
    {"name": "A", "width": 150, "height": 150, "length": 150, "max_weight": 1000},
    {"name": "B", "width": 100, "height": 200, "length": 100, "max_weight": 1000},
    {"name": "C", "width": 300, "height": 400, "length": 300, "max_weight": 3000},
]

@dataclass
class Space:
    x: float
    y: float
    z: float
    width: float
    height: float
    length: float

@dataclass
class Bin:
    box: dict
    free_spaces: List[Space] = field(default_factory=list)
    placements: list = field(default_factory=list)
    total_weight: float = 0.0

    def __post_init__(self):
        if not self.free_spaces:
            self.free_spaces = [Space(0, 0, 0, self.box["width"], self.box["height"], self.box["length"])]

class PackingError(ValueError):
    pass

def orientations(package: Package) -> List[Tuple[float, float, float]]:
    # A rectangular package may be rotated on any axis.
    return list(dict.fromkeys(permutations((package.width, package.height, package.length))))

def fits(space: Space, dims: Tuple[float, float, float]) -> bool:
    w, h, l = dims
    return w <= space.width and h <= space.height and l <= space.length

def _contains(a: Space, b: Space) -> bool:
    return (a.x <= b.x and a.y <= b.y and a.z <= b.z
            and a.x + a.width >= b.x + b.width
            and a.y + a.height >= b.y + b.height
            and a.z + a.length >= b.z + b.length)

def _prune_spaces(spaces: List[Space]) -> List[Space]:
    # Remove zero-sized spaces and spaces wholly contained by another space.
    valid = [s for s in spaces if min(s.width, s.height, s.length) > 0]
    result = []
    for i, space in enumerate(valid):
        if any(i != j and _contains(other, space) for j, other in enumerate(valid)):
            continue
        result.append(space)
    return result

def _place(bin_: Bin, package: Package):
    """Return best (space, orientation) candidate for this already-open box."""
    if bin_.total_weight + package.weight > bin_.box["max_weight"]:
        return None
    candidates = []
    for space in bin_.free_spaces:
        for dims in orientations(package):
            if fits(space, dims):
                leftover = (space.width * space.height * space.length) - (dims[0] * dims[1] * dims[2])
                candidates.append((leftover, space, dims))
    if not candidates:
        return None
    _, space, dims = min(candidates, key=lambda item: item[0])
    w, h, l = dims
    # Guillotine split into three non-overlapping residual regions.
    residual = [
        Space(space.x + w, space.y, space.z, space.width - w, space.height, space.length),
        Space(space.x, space.y + h, space.z, w, space.height - h, space.length),
        Space(space.x, space.y, space.z + l, w, h, space.length - l),
    ]
    bin_.free_spaces.remove(space)
    bin_.free_spaces = _prune_spaces(bin_.free_spaces + residual)
    bin_.total_weight += package.weight
    bin_.placements.append({
        "package_id": package.id, "x": space.x, "y": space.y, "z": space.z,
        "oriented_width": w, "oriented_height": h, "oriented_length": l,
        "weight": package.weight,
    })
    return True

def _smallest_box_for(package: Package):
    candidates = []
    for box in BOX_TYPES:
        if package.weight <= box["max_weight"] and any(
            fits(Space(0, 0, 0, box["width"], box["height"], box["length"]), dims)
            for dims in orientations(package)
        ):
            volume = box["width"] * box["height"] * box["length"]
            candidates.append((volume, box["name"], box))
    return min(candidates, default=(None, None, None))[2]

def pack_packages(packages: List[Package]) -> dict:
    if not packages:
        return {"boxes_required": 0, "boxes": [], "unpacked_package_ids": []}

    # Larger packages first reduces the chance that they are blocked by small items.
    ordered = sorted(packages, key=lambda p: p.width * p.height * p.length, reverse=True)
    bins: List[Bin] = []

    for package in ordered:
        placed = False
        # Reuse an existing box before opening another one.
        for bin_ in bins:
            if _place(bin_, package):
                placed = True
                break
        if placed:
            continue

        box = _smallest_box_for(package)
        if box is None:
            raise PackingError(
                f"Package {package.id} cannot fit in any available box type (A, B, or C), "
                "considering rotation and weight capacity."
            )
        new_bin = Bin(box=box)
        if not _place(new_bin, package):
            raise PackingError(f"Package {package.id} could not be placed in selected box.")
        bins.append(new_bin)

    result_boxes = []
    for bin_ in bins:
        result_boxes.append({
            "box_type": bin_.box["name"],
            "dimensions": {
                "width": bin_.box["width"], "height": bin_.box["height"],
                "length": bin_.box["length"],
            },
            "max_weight": bin_.box["max_weight"],
            "total_weight": bin_.total_weight,
            "packages": bin_.placements,
        })
    return {
        "boxes_required": len(result_boxes),
        "boxes": result_boxes,
        "unpacked_package_ids": [],
    }
