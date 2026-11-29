from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from routers import closure_days, menus, orders, products, users

FRONT_DIR = Path(__file__).parent / "front"


app = FastAPI()

app.include_router(users.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(menus.router, prefix="/api")
app.include_router(closure_days.router, prefix="/api")
app.include_router(orders.router, prefix="/api")

# mounted last so it doesn't catch the /api routes
# https://fastapi.tiangolo.com/tutorial/static-files/
if FRONT_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONT_DIR, html=True))


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        errors.append({"loc": error["loc"], "msg": error["msg"], "type": error["type"]})

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "message": "Invalid input data",
            "errors": errors,
        },
    )
