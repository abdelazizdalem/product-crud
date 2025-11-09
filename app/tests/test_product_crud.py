import pytest
from fastapi import status


class TestProductCRUDLifecycle:

    def test_create_product_success(self, client, sample_product_data, mock_admin_token):
        response = client.post("/products/", json=sample_product_data)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["name"] == sample_product_data["name"]
        assert data["description"] == sample_product_data["description"]
        assert data["guaranteed"] == sample_product_data["guaranteed"]
        assert "id" in data
        assert isinstance(data["id"], int)

    def test_create_product_invalid_data(self, client, mock_admin_token):
        invalid_data = {
            "name": "",
            "guaranteed": True
        }
        response = client.post("/products/", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_all_products(self, client, mock_admin_token):
        products_data = [
            {"name": "Product 1", "description": "Description 1", "guaranteed": True},
            {"name": "Product 2", "description": "Description 2", "guaranteed": False},
            {"name": "Product 3", "description": "Description 3", "guaranteed": True},
        ]

        created_ids = []
        for product_data in products_data:
            response = client.post("/products/", json=product_data)
            assert response.status_code == status.HTTP_200_OK
            created_ids.append(response.json()["id"])

        response = client.get("/products/")
        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(products_data)

        response_ids = [p["id"] for p in data]
        for created_id in created_ids:
            assert created_id in response_ids

    def test_get_product_by_id_success(self, client, sample_product_data, mock_admin_token):
        create_response = client.post("/products/", json=sample_product_data)
        assert create_response.status_code == status.HTTP_200_OK
        product_id = create_response.json()["id"]

        response = client.get(f"/products/{product_id}")
        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == sample_product_data["name"]
        assert data["description"] == sample_product_data["description"]
        assert data["guaranteed"] == sample_product_data["guaranteed"]

    def test_get_product_by_id_not_found(self, client):
        response = client.get("/products/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_update_product_success(self, client, sample_product_data, sample_product_update_data, mock_admin_token):
        create_response = client.post("/products/", json=sample_product_data)
        assert create_response.status_code == status.HTTP_200_OK
        product_id = create_response.json()["id"]

        update_response = client.put(
            f"/products/{product_id}", json=sample_product_update_data)
        assert update_response.status_code == status.HTTP_200_OK

        data = update_response.json()
        assert data["id"] == product_id
        assert data["name"] == sample_product_update_data["name"]
        assert data["description"] == sample_product_update_data["description"]
        assert data["guaranteed"] == sample_product_update_data["guaranteed"]

        get_response = client.get(f"/products/{product_id}")
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.json() == data

    def test_update_product_partial(self, client, sample_product_data, mock_admin_token):
        create_response = client.post("/products/", json=sample_product_data)
        product_id = create_response.json()["id"]

        partial_update = {"name": "Partially Updated Name"}
        update_response = client.put(
            f"/products/{product_id}", json=partial_update)
        assert update_response.status_code == status.HTTP_200_OK

        data = update_response.json()
        assert data["name"] == partial_update["name"]
        assert data["description"] == sample_product_data["description"]
        assert data["guaranteed"] == sample_product_data["guaranteed"]

    def test_update_product_not_found(self, client, sample_product_update_data, mock_admin_token):
        response = client.put(
            "/products/99999", json=sample_product_update_data)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_product_success(self, client, sample_product_data, mock_admin_token):
        create_response = client.post("/products/", json=sample_product_data)
        product_id = create_response.json()["id"]

        delete_response = client.delete(f"/products/{product_id}")
        assert delete_response.status_code == status.HTTP_200_OK
        assert delete_response.json()["id"] == product_id

        get_response = client.get(f"/products/{product_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_product_not_found(self, client, mock_admin_token):
        response = client.delete("/products/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_full_crud_lifecycle(self, client, sample_product_data, sample_product_update_data, mock_admin_token):
        create_response = client.post("/products/", json=sample_product_data)
        assert create_response.status_code == status.HTTP_200_OK
        product_id = create_response.json()["id"]

        read_response = client.get(f"/products/{product_id}")
        assert read_response.status_code == status.HTTP_200_OK
        assert read_response.json()["name"] == sample_product_data["name"]

        list_response = client.get("/products/")
        assert list_response.status_code == status.HTTP_200_OK
        assert any(p["id"] == product_id for p in list_response.json())

        update_response = client.put(
            f"/products/{product_id}", json=sample_product_update_data)
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.json(
        )["name"] == sample_product_update_data["name"]

        delete_response = client.delete(f"/products/{product_id}")
        assert delete_response.status_code == status.HTTP_200_OK

        verify_response = client.get(f"/products/{product_id}")
        assert verify_response.status_code == status.HTTP_404_NOT_FOUND
