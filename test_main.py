def test_get(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": "order-api", "status": "ok"}


def test_orders(client):
    response = client.get("orders/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Тестовый заказ в тестовой базе"
    assert response.json()["price"] == 100.00
    assert response.json()["status"] == "new"


def test_orders_uncorrect(client):
    response = client.get("orders/abc")

    assert response.status_code == 422


def test_empty_order(client):
    response = client.get("/orders/5555")
    assert response.status_code == 404
    assert response.json() == {"detail": "Order not found"}
