import pytest
from app.schemas import Package
from app.services.packing import PackingError, pack_packages

def pkg(id, w, h, l, weight):
    return Package(id=id, width=w, height=h, length=l, weight=weight)

def test_empty_package_list_returns_zero_boxes():
    result = pack_packages([])
    assert result["boxes_required"] == 0
    assert result["boxes"] == []

def test_single_package_is_packed():
    result = pack_packages([pkg(1, 10, 10, 10, 5)])
    assert result["boxes_required"] == 1
    assert result["boxes"][0]["packages"][0]["package_id"] == 1

def test_multiple_small_packages_share_a_box():
    packages = [pkg(i, 10, 10, 10, 5) for i in range(1, 5)]
    result = pack_packages(packages)
    assert result["boxes_required"] == 1
    assert len(result["boxes"][0]["packages"]) == 4

def test_package_rotation_is_considered():
    # Fits in B after rotating 200x100x100 to 100x200x100.
    result = pack_packages([pkg(7, 200, 100, 100, 20)])
    assert result["boxes_required"] == 1
    assert result["boxes"][0]["box_type"] == "B"

def test_weight_capacity_causes_additional_box():
    packages = [pkg(1, 50, 50, 50, 600), pkg(2, 50, 50, 50, 600)]
    result = pack_packages(packages)
    assert result["boxes_required"] == 2

def test_unfit_package_is_a_deliberate_error():
    with pytest.raises(PackingError, match="cannot fit"):
        pack_packages([pkg(99, 500, 500, 500, 10)])

def test_response_contains_all_package_ids():
    packages = [pkg(1, 10, 10, 10, 5), pkg(2, 12, 12, 12, 6)]
    result = pack_packages(packages)
    packed_ids = {p["package_id"] for b in result["boxes"] for p in b["packages"]}
    assert packed_ids == {1, 2}

def test_box_total_weight_never_exceeds_capacity():
    packages = [pkg(i, 20, 20, 20, 300) for i in range(1, 5)]
    result = pack_packages(packages)
    assert all(b["total_weight"] <= b["max_weight"] for b in result["boxes"])
