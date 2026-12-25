from fastapi import FastAPI, Depends, Request, HTTPException
from contextlib import asynccontextmanager
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
import os
from typing import Annotated
from psycopg import AsyncConnection
from model import Order


@asynccontextmanager
async def lifespan(app: FastAPI):
    dsn = os.environ.get("DATABASE", "")
    pool = AsyncConnectionPool(
        conninfo=dsn,
        open=False,
        check=AsyncConnectionPool.check_connection,
        kwargs={"application_name": "order_api", "row_factory": dict_row},
    )
    await pool.open(wait=True, timeout=10.0)
    app.state.pool = pool
    try:
        yield
    finally:
        await pool.close()


async def get_connection(request: Request):
    async with request.app.state.pool.connection() as conn:
        yield conn


ConnDep = Annotated[AsyncConnection, Depends(get_connection, scope="function")]

app = FastAPI(lifespan=lifespan)


@app.get("/")
async def service_info():
    return {"service": "order-api", "status": "ok"}


@app.get("/orders/{order_id}")
async def order_info(order_id: int, conn: ConnDep):
    async with conn.cursor() as cur:
        await cur.execute(
            "SELECT id, title, price, status, created_at FROM orders WHERE id = %s",
            (order_id,),
        )
        res = await cur.fetchone()
        if res is None:
            raise HTTPException(status_code=404, detail="Order not found")
        return res


@app.post("/orders", status_code=201)
async def create_order(order: Order, conn: ConnDep):
    cur = await conn.execute(
        "INSERT INTO orders (title, price) VALUES (%s, %s)"
        "RETURNING id, title, price, status, created_at",
        (order.title, order.price),
    )
    row = await cur.fetchone()
    return row
