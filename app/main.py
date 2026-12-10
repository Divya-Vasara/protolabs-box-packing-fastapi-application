from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.schemas import PackingRequest, PackingResponse
from app.services.packing import PackingError, pack_packages

app = FastAPI(
    title="Shipping Box Packing API",
    description="Estimate the number of shipping boxes required for a list of packages.",
    version="1.0.0",
)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}

@app.post("/api/v1/packing/calculate", response_model=PackingResponse, tags=["Packing"])
def calculate_packing(payload: PackingRequest):
    """Pack packages into the fixed A/B/C box catalogue."""
    try:
        return pack_packages(payload.packages)
    except PackingError as exc:
        return JSONResponse(status_code=422, content={"detail": str(exc)})
