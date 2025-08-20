from datetime import date
from sqlalchemy import (
    Column, String, Integer, ForeignKey, Boolean, Date, Float, Table, JSON
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .database import Base

# many-to-many: products <-> categories
product_categories = Table(
    "product_categories",
    Base.metadata,
    Column("product_id", ForeignKey("products.id"), primary_key=True),
    Column("category_id", ForeignKey("categories.id"), primary_key=True),
)

class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    products = relationship("Product", secondary=product_categories, back_populates="categories")
    attributes = relationship("CategoryAttribute", back_populates="category", cascade="all, delete-orphan")

class Attribute(Base):
    __tablename__ = "attributes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    data_type: Mapped[str] = mapped_column(String(50), nullable=False)  # string | number | date | boolean | enum

    options = relationship("AttributeOption", back_populates="attribute", cascade="all, delete-orphan")
    category_attributes = relationship("CategoryAttribute", back_populates="attribute", cascade="all, delete-orphan")

class AttributeOption(Base):
    __tablename__ = "attribute_options"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    value: Mapped[str] = mapped_column(String(100), nullable=False)
    attribute_id: Mapped[int] = mapped_column(ForeignKey("attributes.id"), nullable=False)
    # optional: scope to a category (nullable means "global")
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), nullable=True)

    attribute = relationship("Attribute", back_populates="options")
    category = relationship("Category")

class CategoryAttribute(Base):
    __tablename__ = "category_attributes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    attribute_id: Mapped[int] = mapped_column(ForeignKey("attributes.id"), nullable=False)

    category = relationship("Category", back_populates="attributes")
    attribute = relationship("Attribute", back_populates="category_attributes")

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)

    categories = relationship("Category", secondary=product_categories, back_populates="products")
    attributes = relationship("ProductAttributeValue", back_populates="product", cascade="all, delete-orphan")

class ProductAttributeValue(Base):
    __tablename__ = "product_attribute_values"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    attribute_id: Mapped[int] = mapped_column(ForeignKey("attributes.id"), nullable=False)

    # store typed values + a JSON mirror (handy for reads)
    value_string: Mapped[str | None] = mapped_column(String(255), nullable=True)
    value_number: Mapped[float | None] = mapped_column(Float, nullable=True)
    value_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    value_boolean: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    value_option_id: Mapped[int | None] = mapped_column(ForeignKey("attribute_options.id"), nullable=True)

    value_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    product = relationship("Product", back_populates="attributes")
    attribute = relationship("Attribute")
    value_option = relationship("AttributeOption")
