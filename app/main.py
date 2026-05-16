from fastapi import FastAPI
from app.database.database import engine
from app.models import models
from app.routes import (
    auth,
    room_image,
    room_category,
    cover_image,
    room,
    customers,
    booking,
    payment,
    refund,
    dashboard,
)

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(room_image.router)
app.include_router(room_category.router)
app.include_router(cover_image.router)
app.include_router(room.router)
app.include_router(customers.router)
app.include_router(booking.router)
app.include_router(payment.router)
app.include_router(refund.router)
app.include_router(dashboard.router)


@app.get("/")
def home():
    return {"message": "Server runing"}
