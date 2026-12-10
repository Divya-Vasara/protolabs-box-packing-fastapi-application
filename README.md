# Shipping Box Packing API

A Python-based REST API built using **FastAPI** to calculate the number of shipping boxes required for a given list of packages.

The application uses a 3D greedy packing algorithm to place packages into predefined shipping boxes while considering package dimensions, rotations, and weight capacity.

## Tech Stack

- Python
- FastAPI
- Pydantic
- Pytest
- Uvicorn

## Features

- REST API to calculate the required number of shipping boxes.
- Supports multiple packages in a single box.
- Considers package rotation to improve space utilization.
- Validates package dimensions and weight capacity.
- Handles invalid and oversized packages with meaningful error responses.
- Provides interactive API documentation using Swagger UI.
- Includes unit tests and API integration tests using Pytest.

## Available Shipping Boxes

| Box Type | Width | Height | Length | Max Weight |
|---|---:|---:|---:|---:|
| A | 150 | 150 | 150 | 1000 |
| B | 100 | 200 | 100 | 1000 |
| C | 300 | 400 | 300 | 3000 |

All dimensions and weights use the same units as the provided box catalogue.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check application health |
| POST | `/api/v1/packing/calculate` | Calculate required shipping boxes |

## Sample API Request

**POST** `/api/v1/packing/calculate`

```json
{
  "packages": [
    {
      "id": 123,
      "width": 10,
      "height": 10,
      "length": 10,
      "weight": 5
    },
    {
      "id": 125,
      "width": 5,
      "height": 5,
      "length": 10,
      "weight": 10
    }
  ]
}
```

### Expected Response

**HTTP Status: 200 OK**

```json
{
  "boxes_required": 1,
  "boxes": [
    {
      "box_type": "A",
      "dimensions": {
        "width": 150,
        "height": 150,
        "length": 150
      },
      "max_weight": 1000,
      "total_weight": 15,
      "packages": [
        {
          "package_id": 123,
          "x": 0,
          "y": 0,
          "z": 0,
          "oriented_width": 10,
          "oriented_height": 10,
          "oriented_length": 10,
          "weight": 5
        },
        {
          "package_id": 125,
          "x": 0,
          "y": 0,
          "z": 10,
          "oriented_width": 5,
          "oriented_height": 5,
          "oriented_length": 10,
          "weight": 10
        }
      ]
    }
  ],
  "unpacked_package_ids": []
}
```

## Test Scenarios and API Validation

The following scenarios cover successful packing, box selection, package rotation, weight validation, and invalid input handling.

### 1. Empty Package List

**Purpose:** Verify that the API handles an empty package list.

Test Data:

```json
{
  "packages": []
}
```

Expected Response:

**HTTP Status: 200 OK**

```json
{
  "boxes_required": 0,
  "boxes": [],
  "unpacked_package_ids": []
}
```

### 2. Single Package

**Purpose:** Verify that a single package is assigned to a suitable shipping box.

Test Data:

```json
{
  "packages": [
    {
      "id": 101,
      "width": 20,
      "height": 20,
      "length": 20,
      "weight": 50
    }
  ]
}
```

Expected Result:

- Required boxes: 1
- Selected box: A
- Total weight: 50

### 3. Multiple Packages in One Box

**Purpose:** Verify that multiple small packages can share the same shipping box.

Test Data:

```json
{
  "packages": [
    {
      "id": 101,
      "width": 10,
      "height": 10,
      "length": 10,
      "weight": 5
    },
    {
      "id": 102,
      "width": 10,
      "height": 10,
      "length": 10,
      "weight": 10
    },
    {
      "id": 103,
      "width": 10,
      "height": 10,
      "length": 10,
      "weight": 15
    }
  ]
}
```

Expected Result:

- Required boxes: 1
- Selected box: A
- Total weight: 30
- All three packages are placed in the same box.

### 4. Package Rotation

**Purpose:** Verify that the packing algorithm considers different package orientations.

Test Data:

```json
{
  "packages": [
    {
      "id": 104,
      "width": 200,
      "height": 100,
      "length": 100,
      "weight": 100
    }
  ]
}
```

Expected Result:

- Required boxes: 1
- Selected box: B
- Package orientation: 100 × 200 × 100

The package cannot fit into box A, but fits into box B after rotation.

### 5. Weight Capacity Validation

**Purpose:** Verify that the maximum weight capacity of a box is respected.

Test Data:

```json
{
  "packages": [
    {
      "id": 105,
      "width": 50,
      "height": 50,
      "length": 50,
      "weight": 600
    },
    {
      "id": 106,
      "width": 50,
      "height": 50,
      "length": 50,
      "weight": 600
    }
  ]
}
```

Expected Result:

- Required boxes: 2
- Selected box type: A for both packages.
- Each box contains one package.
- Total weight per box: 600.

Although the packages fit dimensionally in one box, their combined weight exceeds the maximum capacity of 1000.

### 6. Package Does Not Fit Any Available Box

**Purpose:** Verify that oversized packages are handled deliberately rather than causing an internal server error.

Test Data:

```json
{
  "packages": [
    {
      "id": 107,
      "width": 500,
      "height": 500,
      "length": 500,
      "weight": 100
    }
  ]
}
```

Expected Response:

**HTTP Status: 422 Unprocessable Entity**

```json
{
  "detail": "Package 107 cannot fit in any available box type (A, B, or C), considering rotation and weight capacity."
}
```

### 7. Negative Dimensions

**Purpose:** Verify that negative package dimensions are rejected by Pydantic validation.

Test Data:

```json
{
  "packages": [
    {
      "id": 108,
      "width": -10,
      "height": 20,
      "length": 20,
      "weight": 50
    }
  ]
}
```

Expected Response:

**HTTP Status: 422 Unprocessable Entity**

The API rejects the request because width must be greater than zero.

### 8. Missing Required Field

**Purpose:** Verify that the API rejects packages with missing required fields.

Test Data:

```json
{
  "packages": [
    {
      "id": 109,
      "width": 10,
      "height": 20,
      "weight": 50
    }
  ]
}
```

Expected Response:

**HTTP Status: 422 Unprocessable Entity**

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "packages",
        0,
        "length"
      ],
      "msg": "Field required"
    }
  ]
}
```

### Test Summary

| Test Scenario | Expected Result |
|---|---|
| Empty package list | 200 – Zero boxes |
| Single package | 200 – One box |
| Multiple packages | 200 – Shared box |
| Package rotation | 200 – Suitable rotated placement |
| Weight capacity exceeded | 200 – Separate boxes |
| Oversized package | 422 – Validation error |
| Negative dimensions | 422 – Input validation error |
| Missing required field | 422 – Input validation error |

## Automated Test Coverage

Automated tests are implemented using Pytest and FastAPI TestClient.

### Packing Logic Tests

File: `tests/test_packing.py`

- Empty package list.
- Single package packing.
- Multiple packages sharing one box.
- Package rotation.
- Weight capacity validation.
- Unpackable package handling.
- Package ID verification.
- Box weight limit verification.

### API Tests

File: `tests/test_api.py`

- Health endpoint validation.
- Successful packing request.
- Empty package request.
- Negative dimension validation.
- Missing required field validation.
- Unpackable package response validation.

### Execute Tests

Run all test cases:

```bash
pytest -v
```

Run only packing tests:

```bash
pytest tests/test_packing.py -v
```

Run only API tests:

```bash
pytest tests/test_api.py -v
```

## Packing Algorithm

The application uses a greedy 3D packing approach.

1. Sort packages by volume, placing larger packages first.
2. Generate possible orientations by rotating package dimensions.
3. Check whether an existing box has sufficient available space and weight capacity.
4. If an existing box cannot accommodate the package, select the smallest suitable box from the catalogue.
5. Split the remaining available space into smaller free spaces after placing each package.
6. Return the required number of boxes along with package placement details.

The algorithm prioritizes reusing existing boxes to reduce the number of boxes required.

**Note:** This is a heuristic approach and does not guarantee a mathematically optimal packing solution.

## Project Structure

```text
box-packing-fastapi/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   └── services/
│       ├── __init__.py
│       └── packing.py
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_packing.py
│
├── requirements.txt
├── pytest.ini
├── Dockerfile
├── .gitignore
└── README.md
```

## Local Setup and Execution

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
uvicorn app.main:app --reload
```

Application URL:

`http://127.0.0.1:8000`

### 5. Access Swagger Documentation

`http://127.0.0.1:8000/docs`

Use Swagger UI to submit package data and verify API responses.

## Assumptions and Design Decisions

- Packages are rectangular cuboids.
- Packages can be rotated along their three axes.
- Multiple packages can share a box when the algorithm finds suitable non-overlapping spaces.
- Both dimensions and weight capacity must be respected.
- Invalid dimensions and weights are rejected through request validation.
- Packages that cannot fit any available box result in an HTTP 422 response.
- An empty package list returns zero required boxes.
- The packing algorithm uses a greedy heuristic rather than an optimal bin-packing solver.

## Author

Divya Vasara