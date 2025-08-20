from datetime import date
from typing import Any, List
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from . import models, schemas

# ----- helpers -----
def _coerce_value(dt: str, raw: Any):
    if dt == "string":
        if raw is None:
            raise ValueError("string value cannot be null")
        return {"value_string": str(raw)}, str(raw)

    if dt == "number":
        try:
            num = float(raw)
        except Exception:
            raise ValueError("number value must be numeric")
        return {"value_number": num}, num

    if dt == "boolean":
        if isinstance(raw, bool):
            b = raw
        elif str(raw).lower() in {"true", "1", "yes"}:
            b = True
        elif str(raw).lower() in {"false", "0", "no"}:
            b = False
        else:
            raise ValueError("boolean value must be true/false")
        return {"value_boolean": b}, b

    if dt == "date":
        try:
            y, m, d = map(int, str(raw).split("-"))
            dd = date(y, m, d)
        except Exception:
            raise ValueError("date must be ISO format YYYY-MM-DD")
        return {"value_date": dd}, dd.isoformat()

    if dt == "enum":
        if raw is None:
            raise ValueError("enum value cannot be null")
        return {}, str(raw)

    raise ValueError(f"unsupported data_type: {dt}")

# ----- categories -----
def create_category(db: Session, category: schemas.CategoryCreate) -> models.Category:
    obj = models.Category(name=category.name)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_categories(db: Session) -> List[models.Category]:
    return db.execute(select(models.Category)).scalars().all()

# ----- attributes -----
def create_attribute(db: Session, category_id: int, attribute: schemas.AttributeCreate) -> models.Attribute:
    # upsert attribute by code
    attr = db.execute(select(models.Attribute).where(models.Attribute.code == attribute.code)).scalar_one_or_none()
    if not attr:
        attr = models.Attribute(name=attribute.name, code=attribute.code, data_type=attribute.data_type)
        db.add(attr)
        db.flush()

    # ensure mapping exists
    exists = db.execute(
        select(models.CategoryAttribute).where(
            and_(
                models.CategoryAttribute.category_id == category_id,
                models.CategoryAttribute.attribute_id == attr.id,
            )
        )
    ).scalar_one_or_none()
    if not exists:
        db.add(models.CategoryAttribute(category_id=category_id, attribute_id=attr.id))

    db.commit()
    db.refresh(attr)
    return attr

def get_attributes_by_category(db: Session, category_id: int) -> List[models.Attribute]:
    stmt = (
        select(models.Attribute)
        .join(models.CategoryAttribute, models.CategoryAttribute.attribute_id == models.Attribute.id)
        .where(models.CategoryAttribute.category_id == category_id)
    )
    return db.execute(stmt).scalars().all()

def add_attribute_option(db: Session, attribute_id: int, option: schemas.AttributeOptionCreate) -> models.AttributeOption:
    opt = models.AttributeOption(value=option.value, attribute_id=attribute_id)
    db.add(opt)
    db.commit()
    db.refresh(opt)
    return opt

def get_attribute_options(db: Session, attribute_id: int) -> List[models.AttributeOption]:
    return db.execute(
        select(models.AttributeOption).where(models.AttributeOption.attribute_id == attribute_id)
    ).scalars().all()

# ----- products -----
def create_product(db: Session, payload: schemas.ProductCreate) -> models.Product:
    product = models.Product(name=payload.name)
    db.add(product)
    db.flush()  # get product.id

    # attach categories
    if payload.category_ids:
        cats = db.execute(
            select(models.Category).where(models.Category.id.in_(payload.category_ids))
        ).scalars().all()
        product.categories = cats

    # attribute values
    for code, raw_value in payload.attribute_values.items():
        attr = db.execute(
            select(models.Attribute).where(models.Attribute.code == code)
        ).scalar_one_or_none()
        if not attr:
            raise ValueError(f"attribute with code '{code}' not found")

        cols, display_val = _coerce_value(attr.data_type, raw_value)
        pav = models.ProductAttributeValue(
            product_id=product.id,
            attribute_id=attr.id,
            value_json={"code": code, "data_type": attr.data_type, "value": display_val},
            **cols
        )

        if attr.data_type == "enum":
            option = db.execute(
                select(models.AttributeOption)
                .where(models.AttributeOption.attribute_id == attr.id)
                .where(models.AttributeOption.value == str(raw_value))
            ).scalar_one_or_none()
            if not option:
                raise ValueError(f"enum option '{raw_value}' not found for attribute '{code}'")
            pav.value_option_id = option.id
            pav.value_json = {"code": code, "data_type": "enum", "value": option.value, "option_id": option.id}

        db.add(pav)

    db.commit()
    db.refresh(product)
    return product

def list_products(db: Session) -> List[models.Product]:
    return db.execute(select(models.Product)).scalars().all()

def get_product_detail(db: Session, product_id: int) -> dict:
    p = db.get(models.Product, product_id)
    if not p:
        return {}

    attrs_out = []
    for pav in p.attributes:
        attr = pav.attribute
        if attr.data_type == "string":
            val = pav.value_string
        elif attr.data_type == "number":
            val = pav.value_number
        elif attr.data_type == "boolean":
            val = pav.value_boolean
        elif attr.data_type == "date":
            val = pav.value_date.isoformat() if pav.value_date else None
        elif attr.data_type == "enum":
            val = pav.value_option.value if pav.value_option else None
        else:
            val = None

        attrs_out.append({
            "attribute_code": attr.code,
            "attribute_name": attr.name,
            "data_type": attr.data_type,
            "value": val
        })

    return {
        "id": p.id,
        "name": p.name,
        "categories": [{"id": c.id, "name": c.name} for c in p.categories],
        "attributes": attrs_out
    }
