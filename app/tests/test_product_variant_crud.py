import pytest
from fastapi import status


class TestProductVariantCRUDLifecycle:

    def test_create_variant_success(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}

        response = client.post("/variants/", json=variant_data)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["product_id"] == created_product["id"]
        assert data["color"] == variant_data["color"]
        assert data["size"] == variant_data["size"]
        assert data["image_url"] == variant_data["image_url"]
        assert data["price"] == variant_data["price"]
        assert data["in_stock"] == variant_data["in_stock"]
        assert "id" in data
        assert isinstance(data["id"], int)

    def test_create_variant_invalid_product_id(self, client, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data, "product_id": 99999}

        response = client.post("/variants/", json=variant_data)
        assert response.status_code in [
            status.HTTP_404_NOT_FOUND, status.HTTP_500_INTERNAL_SERVER_ERROR]

    def test_create_duplicate_variant_fails(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}

        response1 = client.post("/variants/", json=variant_data)
        assert response1.status_code == status.HTTP_200_OK

        response2 = client.post("/variants/", json=variant_data)
        assert response2.status_code in [
            status.HTTP_400_BAD_REQUEST, status.HTTP_409_CONFLICT, status.HTTP_500_INTERNAL_SERVER_ERROR]

    def test_create_variant_different_attributes_same_product(self, client, created_product, sample_variant_data, mock_admin_token):
        variants_data = [
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Red", "size": "M"},
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Blue", "size": "M"},
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Red", "size": "L"},
        ]

        created_ids = []
        for variant_data in variants_data:
            response = client.post("/variants/", json=variant_data)
            assert response.status_code == status.HTTP_200_OK
            created_ids.append(response.json()["id"])

        assert len(created_ids) == len(set(created_ids))

    def test_get_all_variants(self, client, created_product, sample_variant_data, mock_admin_token):
        variants_data = [
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Red", "size": "S"},
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Blue", "size": "M"},
            {**sample_variant_data,
                "product_id": created_product["id"], "color": "Green", "size": "L"},
        ]

        created_ids = []
        for variant_data in variants_data:
            response = client.post("/variants/", json=variant_data)
            assert response.status_code == status.HTTP_200_OK
            created_ids.append(response.json()["id"])

        response = client.get("/variants/")
        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(variants_data)

        response_ids = [v["id"] for v in data]
        for created_id in created_ids:
            assert created_id in response_ids

    def test_get_variant_by_id_success(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}
        create_response = client.post("/variants/", json=variant_data)
        assert create_response.status_code == status.HTTP_200_OK
        variant_id = create_response.json()["id"]

        response = client.get(f"/variants/{variant_id}")
        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert data["id"] == variant_id
        assert data["product_id"] == created_product["id"]
        assert data["color"] == variant_data["color"]
        assert data["size"] == variant_data["size"]
        assert data["price"] == variant_data["price"]

    def test_get_variant_by_id_not_found(self, client):
        response = client.get("/variants/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_update_variant_success(self, client, created_product, sample_variant_data, sample_variant_update_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}
        create_response = client.post("/variants/", json=variant_data)
        assert create_response.status_code == status.HTTP_200_OK
        variant_id = create_response.json()["id"]

        update_response = client.put(
            f"/variants/{variant_id}", json=sample_variant_update_data)
        assert update_response.status_code == status.HTTP_200_OK

        data = update_response.json()
        assert data["id"] == variant_id
        assert data["color"] == sample_variant_update_data["color"]
        assert data["size"] == sample_variant_update_data["size"]
        assert data["price"] == sample_variant_update_data["price"]
        assert data["in_stock"] == sample_variant_update_data["in_stock"]

        get_response = client.get(f"/variants/{variant_id}")
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.json() == data

    def test_update_variant_partial(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}
        create_response = client.post("/variants/", json=variant_data)
        variant_id = create_response.json()["id"]

        partial_update = {"price": 4999, "in_stock": False}
        update_response = client.put(
            f"/variants/{variant_id}", json=partial_update)
        assert update_response.status_code == status.HTTP_200_OK

        data = update_response.json()
        assert data["price"] == partial_update["price"]
        assert data["in_stock"] == partial_update["in_stock"]
        assert data["color"] == variant_data["color"]
        assert data["size"] == variant_data["size"]

    def test_update_variant_not_found(self, client, sample_variant_update_data, mock_admin_token):
        response = client.put(
            "/variants/99999", json=sample_variant_update_data)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_variant_success(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}
        create_response = client.post("/variants/", json=variant_data)
        variant_id = create_response.json()["id"]

        delete_response = client.delete(f"/variants/{variant_id}")
        assert delete_response.status_code == status.HTTP_200_OK
        assert delete_response.json()["id"] == variant_id

        get_response = client.get(f"/variants/{variant_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_variant_not_found(self, client, mock_admin_token):
        response = client.delete("/variants/99999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_full_variant_crud_lifecycle(self, client, created_product, sample_variant_data, sample_variant_update_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"]}
        create_response = client.post("/variants/", json=variant_data)
        assert create_response.status_code == status.HTTP_200_OK
        variant_id = create_response.json()["id"]

        read_response = client.get(f"/variants/{variant_id}")
        assert read_response.status_code == status.HTTP_200_OK
        assert read_response.json()["color"] == variant_data["color"]
        assert read_response.json()["size"] == variant_data["size"]

        list_response = client.get("/variants/")
        assert list_response.status_code == status.HTTP_200_OK
        assert any(v["id"] == variant_id for v in list_response.json())

        update_response = client.put(
            f"/variants/{variant_id}", json=sample_variant_update_data)
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.json(
        )["color"] == sample_variant_update_data["color"]
        assert update_response.json(
        )["size"] == sample_variant_update_data["size"]

        delete_response = client.delete(f"/variants/{variant_id}")
        assert delete_response.status_code == status.HTTP_200_OK

        verify_response = client.get(f"/variants/{variant_id}")
        assert verify_response.status_code == status.HTTP_404_NOT_FOUND

    def test_variant_price_positive(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"], "price": 0}
        response = client.post("/variants/", json=variant_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        variant_data["price"] = -100
        response = client.post("/variants/", json=variant_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_variant_empty_color_or_size(self, client, created_product, sample_variant_data, mock_admin_token):
        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"], "color": ""}
        response = client.post("/variants/", json=variant_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        variant_data = {**sample_variant_data,
                        "product_id": created_product["id"], "size": ""}
        response = client.post("/variants/", json=variant_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_multiple_products_same_variant_attributes(self, client, sample_product_data, sample_variant_data, mock_admin_token):
        product1_response = client.post("/products/", json=sample_product_data)
        product1_id = product1_response.json()["id"]

        product2_data = {**sample_product_data, "name": "Another Product"}
        product2_response = client.post("/products/", json=product2_data)
        product2_id = product2_response.json()["id"]

        variant1_data = {**sample_variant_data,
                         "product_id": product1_id, "color": "Red", "size": "M"}
        variant1_response = client.post("/variants/", json=variant1_data)
        assert variant1_response.status_code == status.HTTP_200_OK

        variant2_data = {**sample_variant_data,
                         "product_id": product2_id, "color": "Red", "size": "M"}
        variant2_response = client.post("/variants/", json=variant2_data)
        assert variant2_response.status_code == status.HTTP_200_OK

        assert variant1_response.json()["id"] != variant2_response.json()["id"]
