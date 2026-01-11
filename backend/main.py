from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from mangum import Mangum

app = FastAPI(title="AWS Full Stack API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Item(BaseModel):
    id: int
    name: str
    description: str


# Sample in-memory data store
items_db: List[Item] = [
    Item(id=1, name="Sample Item 1", description="This is a sample item"),
    Item(id=2, name="Sample Item 2", description="Another sample item"),
]


@app.get("/")
async def root():
    return {"message": "Welcome to AWS Full Stack API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/items", response_model=List[Item])
async def get_items():
    return items_db


@app.get("/api/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    for item in items_db:
        if item.id == item_id:
            return item
    return {"error": "Item not found"}


@app.post("/api/items", response_model=Item)
async def create_item(item: Item):
    items_db.append(item)
    return item


# Lambda handler for AWS
handler = Mangum(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
