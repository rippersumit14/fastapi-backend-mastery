from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse
from scalar_fastapi import get_scalar_api_reference

from app.database.models import Shipment, ShipmentStatus
from app.database.session import SessionDep, create_db_tables
from app.schemas import ShipmentCreate, ShipmentUpdate


@asynccontextmanager
async def lifespan_handler(app: FastAPI):
    await create_db_tables()
    print("Server is started...")
    yield
    print("Stopped")


# Initialize FastAPI application with lifespan handler
app = FastAPI(lifespan=lifespan_handler)


@app.get("/shipment", response_model=Shipment)
async def get_shipment(id: int, session: SessionDep):
    """
    Retrieve a specific shipment by its unique ID.
    """
    shipment = await session.get(Shipment, id)

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shipment with id {id} doesn't exist",
        )

    return shipment


@app.post("/shipment", status_code=status.HTTP_201_CREATED)
async def submit_shipment(
    shipment: ShipmentCreate, session: SessionDep
) -> dict[str, int]:
    """
    Create a new shipment, assign an auto-incremented ID, and persist to database.
    """
    new_shipment = Shipment(
        **shipment.model_dump(),
        status=ShipmentStatus.placed,
        estimated_delivery=datetime.now(UTC) + timedelta(days=3),
    )
    session.add(new_shipment)
    await session.commit()
    await session.refresh(new_shipment)

    return {"id": new_shipment.id}


@app.patch("/shipment", response_model=Shipment)
async def update_shipment(
    id: int, shipment_update: ShipmentUpdate, session: SessionDep
):
    update = shipment_update.model_dump(exclude_none=True)
    if not update:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided to update",
        )

    shipment = await session.get(Shipment, id)
    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shipment with id {id} doesn't exist",
        )

    shipment.sqlmodel_update(update)

    session.add(shipment)
    await session.commit()
    await session.refresh(shipment)

    return shipment


@app.delete("/shipment")
async def delete_shipment(id: int, session: SessionDep) -> dict[str, str]:
    shipment = await session.get(Shipment, id)
    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Shipment with id {id} doesn't exist",
        )

    await session.delete(shipment)
    await session.commit()

    return {"detail": f"Shipment with id #{id} is deleted!"}


@app.get("/scalar", include_in_schema=False)
def get_scalar_docs():
    """
    Serve the modern Scalar API Documentation interface.
    (include_in_schema=False prevents this endpoint from documenting itself)
    """
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API Docs - Shipment Management",
    )


@app.get("/", include_in_schema=False)
def home():
    """
    Redirect the root URL to the API documentation.
    """
    return RedirectResponse(url="/scalar")
