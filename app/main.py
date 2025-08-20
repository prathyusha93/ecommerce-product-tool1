from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from . import models, schemas, crud

# create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Commerce Product Management Tool",
    version="0.1.0",
    openapi_version="3.1.0"
)

# dependency: db session per request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "Ecommerce Tool is running 🚀"}

# ----- categories -----
@app.post("/categories/", response_model=schemas.Category)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_category(db, category)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/categories/", response_model=list[schemas.Category])
def get_categories(db: Session = Depends(get_db)):
    return crud.get_categories(db)

# ----- attributes -----
@app.post("/categories/{category_id}/attributes/", response_model=schemas.Attribute)
def create_attribute(category_id: int, attribute: schemas.AttributeCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_attribute(db, category_id, attribute)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/categories/{category_id}/attributes/", response_model=list[schemas.Attribute])
def get_attributes(category_id: int, db: Session = Depends(get_db)):
    return crud.get_attributes_by_category(db, category_id)

@app.post("/attributes/{attribute_id}/options/", response_model=schemas.AttributeOption)
def add_attribute_option(attribute_id: int, option: schemas.AttributeOptionCreate, db: Session = Depends(get_db)):
    try:
        return crud.add_attribute_option(db, attribute_id, option)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/attributes/{attribute_id}/options/", response_model=list[schemas.AttributeOption])
def get_attribute_options(attribute_id: int, db: Session = Depends(get_db)):
    return crud.get_attribute_options(db, attribute_id)

# ----- products -----
@app.post("/products/", response_model=schemas.Product)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_product(db, product)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/products/", response_model=list[schemas.Product])
def list_products(db: Session = Depends(get_db)):
    return crud.list_products(db)

@app.get("/products/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    data = crud.get_product_detail(db, product_id)
    if not data:
        raise HTTPException(status_code=404, detail="Product not found")
    return data
