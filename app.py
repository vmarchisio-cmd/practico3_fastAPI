from typing import Annotated

from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

@app.get("/")
def root():
    return {"message": "API de productos funcionando"}

class Product(BaseModel):

    id: Annotated[
        int,
        Field(gt=0, description="ID mayor a 0")
    ]

    name: Annotated[
        str,
        Field(
            min_length=3,
            max_length=50,
            description="Nombre del producto"
        )
    ]

    price: Annotated[
        float,
        Field(
            gt=0,
            description="Precio mayor a 0"
        )
    ]

    stock: Annotated[
        int,
        Field(
            ge=0,
            description="Stock igual o mayor a 0"
        )
    ]



products = [
    {"id": 1, "name": "Granola", "price": 2200, "stock": 10},
    {"id": 2, "name": "Almohaditas de frutilla", "price": 1500, "stock": 25},
    {"id": 3, "name": "Avena", "price": 900, "stock": 30},
]




@app.get(
    "/products",
    response_model=list[Product]
)
def get_products(
    max_price: Annotated[
        float | None,
        Query(
            gt=0,
            description="Precio máximo mayor a 0"
        )
    ] = None
):

    if max_price is not None:
        return [p for p in products if p["price"] <= max_price]

    return products



@app.get(
    "/products/{product_id}",
    response_model=Product,
    responses={
        404: {"description": "Producto no encontrado"}
    }
)
def get_product(
    product_id: Annotated[
        int,
        Path(
            gt=0,
            description="ID debe ser mayor a 0"
        )
    ]
):

    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Producto no encontrado"
    )




@app.post(
    "/products",
    response_model=Product,
    status_code=201,
    responses={
        400: {"description": "El ID ya existe"},
        422: {"description": "Error de validación"}
    }
)
def create_product(product: Product):

    for p in products:
        if p["id"] == product.id:
            raise HTTPException(
                status_code=400,
                detail="El ID ya existe"
            )

    products.append(product.model_dump())

    return product



@app.put(
    "/products/{product_id}",
    response_model=Product,
    responses={
        404: {"description": "Producto no encontrado"}
    }
)
def update_product(
    product_id: Annotated[
        int,
        Path(gt=0)
    ],
    updated_product: Product
):

    for index, product in enumerate(products):

        if product["id"] == product_id:

            products[index] = updated_product.model_dump()

            return updated_product

    raise HTTPException(
        status_code=404,
        detail="Producto no encontrado"
    )



@app.delete(
    "/products/{product_id}",
    responses={
        404: {"description": "Producto no encontrado"}
    }
)
def delete_product(
    product_id: Annotated[
        int,
        Path(
            gt=0,
            description="ID mayor a 0"
        )
    ]
):

    for index, product in enumerate(products):

        if product["id"] == product_id:

            deleted = products.pop(index)

            return {
                "message": "Producto eliminado",
                "product": deleted
            }

    raise HTTPException(
        status_code=404,
        detail="Producto no encontrado"
    )