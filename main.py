from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="Logistics API")

carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]

class Carrier(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: str

class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: str
    shift: str

def find_carrier(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier
    return None

@app.post("/carriers")
def create_carrier(carrier: Carrier):
    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    for item in carriers:
        if item["code"].lower() == carrier.code.lower():
            raise HTTPException(status_code=400, detail="Carrier code already exists")

    new_carrier = carrier.model_dump()
    new_carrier["id"] = len(carriers) + 1

    carriers.append(new_carrier)

    return new_carrier


@app.get("/carriers")
def get_carriers(keyword: Optional[str] = Query(None), status: Optional[str] = Query(None), min_weight: Optional[int] = Query(None)):
    lst = carriers

    if keyword:
        lst = [carrier for carrier in lst if keyword.lower() in carrier["code"].lower() or keyword.lower() in carrier["name"].lower()]

    if status:
        lst = [carrier for carrier in lst if carrier["status"] == status]

    if min_weight:
        lst = [carrier for carrier in lst if carrier["max_weight_capacity"] >= min_weight]

    return lst


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    carrier = find_carrier(carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    return carrier


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: Carrier):
    old_carrier = find_carrier(carrier_id)

    if not old_carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    for item in carriers:
        if item["code"].lower() == carrier.code.lower() and item["id"] != carrier_id:
            raise HTTPException(status_code=400, detail="Carrier code already exists")

    old_carrier.update(carrier.model_dump())

    return old_carrier

@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    carrier = find_carrier(carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    carriers.remove(carrier)

    return {"message": "Carrier deleted successfully"}

@app.post("/shipments")
def create_shipment(shipment: Shipment):
    carrier = find_carrier(shipment.carrier_id)

    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")

    if carrier["status"] != "ACTIVE":
        raise HTTPException(status_code=400, detail="Carrier is not active")

    if shipment.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(status_code=400, detail="Invalid shift")

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(status_code=400, detail="Total weight exceeds carrier capacity")

    for item in shipments:
        if (item["carrier_id"] == shipment.carrier_id and item["dispatch_date"] == shipment.dispatch_date and item["shift"] == shipment.shift):
            raise HTTPException(status_code=400, detail="Carrier already has a shipment in this shift")

    new_shipment = shipment.model_dump()
    new_shipment["id"] = len(shipments) + 1

    shipments.append(new_shipment)

    return new_shipment

@app.get("/shipments")
def get_shipments():
    return shipments