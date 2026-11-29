import os
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import event
from sqlmodel import Session, create_engine

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
IS_PROD = os.getenv("env", "dev").lower() == "prod"
DATABASE_FILE = os.getenv("database_file")
CORS_ORIGINS = os.getenv("cors_origins", "").split(",")

sqlite_url = f"sqlite:///{DATABASE_FILE}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, _connection_record):
    cursor = connection.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# https://fastapi.tiangolo.com/tutorial/sql-databases/#create-an-engine
def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
