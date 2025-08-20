from datetime import date
from typing import Any, Optional, List, Dict
from pydantic import BaseModel, ConfigDict, Field

# ---------- Category ----------
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ---------- Attribute ----------
class AttributeBase(BaseModel):
    name: str
    code: str
    data_type: str  # string | number | date | boolean | enum

class AttributeCreate(AttributeBase):
    pass

class Attribute(AttributeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class AttributeOptionBase(BaseModel):
    value: str
class AttributeOptionCreate(AttributeOptionBase):
    pass

class AttributeOption(AttributeOptionBase):
    id: int
    attribute_id: int
    model_config = ConfigDict(from_attributes=True)

# ---------- Category-Attribute ----------
class CategoryAttribute(BaseModel):
    id: int
    category_id: int
    attribute_id: int
    model_config = ConfigDict(from_attributes=True)

# ---------- Product ----------
class ProductBase(BaseModel):
    name: str

class ProductCreate(ProductBase):
    category_ids: List[int] = Field(default_factory=list)
    # values provided by attribute "code"
    attribute_values: Dict[str, Any] = Field(default_factory=dict)

class Product(ProductBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ---------- Enriched product ----------
class ProductAttributeValueOut(BaseModel):
    attribute_code: str
    attribute_name: str
    data_type: str
    value: Any

class ProductOut(BaseModel):
    id: int
    name: str
    categories: List[Category]
    attributes: List[ProductAttributeValueOut]
