from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from models import Receipe, Ingredient
from services import generate_receipe
from prompt import Receipe_Generation
from typing import Optional
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

app = FastAPI()

# Serve static assets from ./static
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the single-page frontend."""
    return FileResponse(HERE / "static" / "index.html")


@app.post("/get_receipe/", response_model=Receipe)
async def get_receipe(ingredient: Ingredient):
    try:
        # use the high-level generate_receipe wrapper which accepts Ingredient
        receipe = generate_receipe(ingredient)
        return receipe
    except Exception as e:
        # raise an HTTP 500 with the original error message
        raise HTTPException(status_code=500, detail=str(e))
    