from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import Base, engine
from load_data import load_salons_from_csv


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    load_salons_from_csv()
    yield
