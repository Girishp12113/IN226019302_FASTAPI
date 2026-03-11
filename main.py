from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel
from typing import Optional
from fastapi import status

app = FastAPI(title="FastAPI Day 4 - CRUD Operations")

# Initial products list (from Day 4 session)
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "USB Hub", "price": 799, "category": "Electronics", "in_stock": False},
    {"id": 3, "name": "Notebook", "price": 99, "category": "Stationery", "in_stock": True},
    {"id": 4, "name": "Pen Set", "price": 149, "category": "Stationery", "in_stock": True},
]

# Pydantic models
class Product(BaseModel):
    id: int
    name: str
    price: int
    category: str
    in_stock: bool

class NewProduct(BaseModel):
    name: str
    price: int
    category: str
    in_stock: bool = True

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[int] = None
    category: Optional[str] = None
    in_stock: Optional[bool] = None

# Helper functions
def find_product(product_id: int):
    return next((p for p in products if p["id"] == product_id), None)

def find_product_by_name(name: str):
    return next((p for p in products if p["name"].lower() == name.lower()), None)

# Base endpoints
@app.get("/")
def read_root():
    return {"message": "FastAPI Day 4 - CRUD Operations API"}

@app.get("/products")
def get_all_products():
    return {"products": products, "total": len(products)}

# Q5: GET /products/audit (must be ABOVE /products/{product_id})
@app.get("/products/audit")
def product_audit():
    in_stock_list = [p for p in products if p["in_stock"]]
    out_stock_list = [p for p in products if not p["in_stock"]]
    stock_value = sum(p["price"] * 10 for p in in_stock_list)
    priciest = max(products, key=lambda p: p["price"])
    return {
        "total_products": len(products),
        "in_stock_count": len(in_stock_list),
        "out_of_stock_names": [p["name"] for p in out_stock_list],
        "total_stock_value": stock_value,
        "most_expensive": {"name": priciest["name"], "price": priciest["price"]},
    }

# Bonus: PUT /products/discount (must be ABOVE /products/{product_id})
@app.put("/products/discount")
def bulk_discount(
    category: str = Query(..., description="Category to discount"),
    discount_percent: int = Query(..., ge=1, le=99, description="% off"),
):
    updated = []
    for p in products:
        if p["category"] == category:
            p["price"] = int(p["price"] * (1 - discount_percent / 100))
            updated.append(p)
    if not updated:
        return {"message": f"No products found in category: {category}"}
    return {
        "message": f"{discount_percent}% discount applied to {category}",
        "updated_count": len(updated),
        "updated_products": updated,
    }

@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

# Q1: POST /products - Add new products
@app.post("/products", status_code=status.HTTP_201_CREATED)
def add_product(product: NewProduct):
    # Check for duplicate name
    existing = find_product_by_name(product.name)
    if existing:
        raise HTTPException(
            status_code=400, 
            detail=f"Product with name '{product.name}' already exists"
        )
    
    # Generate new ID
    next_id = max(p["id"] for p in products) + 1
    
    # Create new product
    new_product = {
        "id": next_id,
        "name": product.name,
        "price": product.price,
        "category": product.category,
        "in_stock": product.in_stock,
    }
    
    products.append(new_product)
    return {"message": "Product added", "product": new_product}

# Q2: PUT /products/{product_id} - Update products
@app.put("/products/{product_id}")
def update_product(product_id: int, response: Response, 
                   name: Optional[str] = None,
                   price: Optional[int] = None,
                   category: Optional[str] = None,
                   in_stock: Optional[bool] = None):
    
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update fields only if they are provided (not None)
    if name is not None:
        product["name"] = name
    if price is not None:
        product["price"] = price
    if category is not None:
        product["category"] = category
    if in_stock is not None:
        product["in_stock"] = in_stock
    
    return product

# Q3: DELETE /products/{product_id} - Delete products
@app.delete("/products/{product_id}")
def delete_product(product_id: int, response: Response):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    products.remove(product)
    return {"message": f"Product '{product['name']}' deleted"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
