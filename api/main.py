from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database.mongo_queries import *


app = FastAPI(title="Product Recommendation API")


class BoughtWithRequest(BaseModel):
    product_name: str
    number_of_items: int
    frequency: str

class CategoryRequest(BaseModel):
    category: str
    top_n: int
    sort_order: str

class ProductNameRequest(BaseModel):
    product_name: str

class TopNRequest(BaseModel):
    top_n: int

class TopGamesForAgeRequest(BaseModel):
    direction: str
    age: int
    top_n: int


@app.get("/")
def root():
    return {"message": "Product Recommendation API is running"}


@app.post("/recommendations/bought-with")
def recommend_bought_with(req: BoughtWithRequest):
    try:
        results = get_products_bought_with(req.product_name, req.number_of_items, req.frequency)
        return {"results": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/recommendations/by-category")
def recommend_popular_products_in_category(req: CategoryRequest):
    try:
        results = get_products_by_category_sorted(req.category, req.top_n, req.sort_order)
        return {"results": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    

@app.post("/products/find")
def find_product(req: ProductNameRequest):
    try:
        product = find_product_by_name(req.product_name)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.post("/products/solo-sales")
def product_solo_sales(req: ProductNameRequest):
    try:
        solo_sales = get_solo_sales(req.product_name)
        return {"sold_alone": solo_sales}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/recommendations/top-sellers")
def top_sellers(req: TopNRequest):
    try:
        results = get_top_sellers(req.top_n)
        return {"results": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/recommendations/top-games-for-age")
def top_games_for_age(req: TopGamesForAgeRequest):
    try:
        results = get_top_games_for_age(req.direction, req.age, req.top_n)
        return {"results": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    

@app.post("/recommendations/most-common-copurchases")
def most_common_copurchases(req: TopNRequest):
    try:
        results = get_most_common_copurchases_with_any_product(req.top_n)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
