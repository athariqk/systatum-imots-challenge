# Product Catalog API Documentation

Interactive API can be accessed via the `/docs` endpoint.

All endpoints are prefixed with `/` and tagged under **Products**.

Documentation template from: https://gist.github.com/iros/3426278.

---

## Table of Contents

- [Get All Products (Paginated)](#get-all-products-paginated)
- [Get Single Product](#get-single-product)
- [Create Product](#create-product)
- [Update Product (Partial)](#update-product-partial)
- [Delete Product](#delete-product)
- [Health Check](#health-check)
- [Common Response Formats](#common-response-formats)
- [Rate Limiting](#rate-limiting)
- [Caching](#caching)
- [MongoDB ObjectId Format](#mongodb-objectid-format)
- [Product Fields Schema](#product-fields-schema)

---

## Get All Products (Paginated)

Retrieve a paginated list of all products in the catalog.

* **URL**

  `/`

* **Method:**

  `GET`
  
* **URL Params**

   **Optional:**
 
   `page=[integer]` - Page number (default: 1)
   
   `size=[integer]` - Number of items per page (default: 50, max: 100)

* **Data Params**

  None

* **Success Response:**
  
  * **Code:** 200 OK <br />
    **Content:** 
    ```json
    {
      "message": "success",
      "status_code": 200,
      "data": {
        "items": [
          {
            "_id": "507f1f77bcf86cd799439011",
            "fields": {
              "name": "Product Name",
              "price": 99.99,
              "description": "Product description",
              "stock": 10
            }
          }
        ],
        "total": 100,
        "page": 1,
        "size": 50,
        "pages": 2
      }
    }
    ```
 
* **Error Response:**

  * **Code:** 429 TOO MANY REQUESTS <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Too many calls" },
      "status_code": 429
    }
    ```

  OR

  * **Code:** 500 INTERNAL SERVER ERROR <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Internal server error. Please try again later." },
      "status_code": 500
    }
    ```

* **Sample Call:**

  ```bash
  curl -X GET "http://localhost:8000/?page=1&size=10"
  ```

  ```javascript
  fetch('http://localhost:8000/?page=1&size=10')
    .then(response => response.json())
    .then(data => console.log(data));
  ```

* **Notes:**

  - Rate limiting is applied to this endpoint
  - Default pagination parameters can be overridden via query parameters
  - Returns empty items array if no products exist
  - **Caching** is applied to this endpoint

---

## Get Single Product

Retrieve a specific product by its ID.

* **URL**

  `/{id}`

* **Method:**

  `GET`
  
* **URL Params**

   **Required:**
 
   `id=[ObjectId]` - MongoDB ObjectId (24 character hex string)

* **Data Params**

  None

* **Success Response:**
  
  * **Code:** 200 OK <br />
    **Content:** 
    ```json
    {
      "message": "success",
      "status_code": 200,
      "data": {
        "_id": "507f1f77bcf86cd799439011",
        "fields": {
          "name": "Product Name",
          "price": 99.99,
          "description": "Product description",
          "stock": 10
        }
      }
    }
    ```
 
* **Error Response:**

  * **Code:** 404 NOT FOUND <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Product with id 507f1f77bcf86cd799439011 not found" },
      "status_code": 404
    }
    ```

  OR

  * **Code:** 422 UNPROCESSABLE ENTITY <br />
    **Content:** 
    ```json
    {
      "error": [{ "message": "Invalid ObjectId format" }],
      "status_code": 422
    }
    ```

  OR

  * **Code:** 429 TOO MANY REQUESTS <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Too many calls" },
      "status_code": 429
    }
    ```

* **Sample Call:**

  ```bash
  curl -X GET "http://localhost:8000/507f1f77bcf86cd799439011"
  ```

  ```javascript
  fetch('http://localhost:8000/507f1f77bcf86cd799439011')
    .then(response => response.json())
    .then(data => console.log(data));
  ```

* **Notes:**

  - The `id` parameter must be a valid MongoDB ObjectId (24 character hexadecimal string)
  - Rate limiting is applied to this endpoint
  - **Caching** is applied to this endpoint

---

## Create Product

Create a new product in the catalog.

* **URL**

  `/`

* **Method:**

  `POST`
  
* **URL Params**

  None

* **Data Params**

  **Required:**
  
  ```json
  {
    "fields": {
      "name": "string",
      "price": "number",
      "description": "string",
      "stock": "integer"
    }
  }
  ```

  **Note:** The `fields` object can contain any key-value pairs. The structure above is a common example but not enforced.

* **Success Response:**
  
  * **Code:** 201 CREATED <br />
    **Content:** 
    ```json
    {
      "message": "success",
      "status_code": 201,
      "data": {
        "_id": "507f1f77bcf86cd799439011",
        "fields": {
          "name": "New Product",
          "price": 149.99,
          "description": "A new product",
          "stock": 20
        }
      }
    }
    ```
 
* **Error Response:**

  * **Code:** 422 UNPROCESSABLE ENTITY <br />
    **Content:** 
    ```json
    {
      "error": [{ "message": "Field required" }],
      "status_code": 422
    }
    ```

  OR

  * **Code:** 429 TOO MANY REQUESTS <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Too many calls" },
      "status_code": 429
    }
    ```

  OR

  * **Code:** 500 INTERNAL SERVER ERROR <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Internal server error. Please try again later." },
      "status_code": 500
    }
    ```

* **Sample Call:**

  ```bash
  curl -X POST "http://localhost:8000/" \
    -H "Content-Type: application/json" \
    -d '{
      "fields": {
        "name": "New Product",
        "price": 149.99,
        "description": "A new product",
        "stock": 20
      }
    }'
  ```

  ```javascript
  fetch('http://localhost:8000/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      fields: {
        name: 'New Product',
        price: 149.99,
        description: 'A new product',
        stock: 20
      }
    })
  })
    .then(response => response.json())
    .then(data => console.log(data));
  ```

* **Notes:**

  - The `fields` object is flexible and accepts any JSON structure
  - Rate limiting is applied to this endpoint
  - Empty `fields` object is valid and will create a product with no fields

---

## Update Product (Partial)

Update an existing product. This performs a partial update, merging new fields with existing ones.

* **URL**

  `/`

* **Method:**

  `PATCH`
  
* **URL Params**

  None

* **Data Params**

  **Required:**
  
  ```json
  {
    "id": "507f1f77bcf86cd799439011",
    "fields": {
      "price": 199.99
    }
  }
  ```

  **Note:** Only the fields provided in the `fields` object will be updated. Other fields will be preserved.

* **Success Response:**
  
  * **Code:** 201 CREATED <br />
    **Content:** 
    ```json
    {
      "message": "success",
      "status_code": 201,
      "data": {
        "_id": "507f1f77bcf86cd799439011",
        "fields": {
          "name": "Product Name",
          "price": 199.99,
          "description": "Product description",
          "stock": 10
        }
      }
    }
    ```
 
* **Error Response:**

  * **Code:** 404 NOT FOUND <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Product with id 507f1f77bcf86cd799439011 not found" },
      "status_code": 404
    }
    ```

  OR

  * **Code:** 422 UNPROCESSABLE ENTITY <br />
    **Content:** 
    ```json
    {
      "error": [{ "message": "Invalid ObjectId format" }],
      "status_code": 422
    }
    ```

  OR

  * **Code:** 429 TOO MANY REQUESTS <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Too many calls" },
      "status_code": 429
    }
    ```

  OR

  * **Code:** 500 INTERNAL SERVER ERROR <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Internal server error. Please try again later." },
      "status_code": 500
    }
    ```

* **Sample Call:**

  ```bash
  curl -X PATCH "http://localhost:8000/" \
    -H "Content-Type: application/json" \
    -d '{
      "id": "507f1f77bcf86cd799439011",
      "fields": {
        "price": 199.99,
        "stock": 15
      }
    }'
  ```

  ```javascript
  fetch('http://localhost:8000/', {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      id: '507f1f77bcf86cd799439011',
      fields: {
        price: 199.99,
        stock: 15
      }
    })
  })
    .then(response => response.json())
    .then(data => console.log(data));
  ```

* **Notes:**

  - This is a **partial update** - only fields specified in the request will be updated
  - Existing fields not included in the request will be preserved
  - To replace all fields, include all desired fields in the request
  - Rate limiting is applied to this endpoint
  - The `id` must be a valid MongoDB ObjectId

---

## Delete Product

Delete a product from the catalog.

* **URL**

  `/`

* **Method:**

  `DELETE`
  
* **URL Params**

   **Required:**
 
   `id=[ObjectId]` - MongoDB ObjectId (24 character hex string)

* **Data Params**

  None

* **Success Response:**
  
  * **Code:** 200 OK <br />
    **Content:** 
    ```json
    {
      "message": "success",
      "status_code": 200,
      "data": 1
    }
    ```
    
    **Note:** The `data` field contains the count of deleted documents (always 1 on success).
 
* **Error Response:**

  * **Code:** 404 NOT FOUND <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Product with id 507f1f77bcf86cd799439011 not found" },
      "status_code": 404
    }
    ```

  OR

  * **Code:** 422 UNPROCESSABLE ENTITY <br />
    **Content:** 
    ```json
    {
      "error": [{ "message": "Invalid ObjectId format" }],
      "status_code": 422
    }
    ```

  OR

  * **Code:** 429 TOO MANY REQUESTS <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Too many calls" },
      "status_code": 429
    }
    ```

  OR

  * **Code:** 500 INTERNAL SERVER ERROR <br />
    **Content:** 
    ```json
    {
      "error": { "message": "Failed to delete Product with id 507f1f77bcf86cd799439011" },
      "status_code": 500
    }
    ```

* **Sample Call:**

  ```bash
  curl -X DELETE "http://localhost:8000/?id=507f1f77bcf86cd799439011"
  ```

  ```javascript
  fetch('http://localhost:8000/?id=507f1f77bcf86cd799439011', {
    method: 'DELETE'
  })
    .then(response => response.json())
    .then(data => console.log(data));
  ```

* **Notes:**

  - Once deleted, the product cannot be recovered
  - Rate limiting is applied to this endpoint
  - The `id` parameter must be a valid MongoDB ObjectId

---

## Health Check

Check the health status of the API.

* **URL**

  `/health`

* **Method:**

  `GET`
  
* **URL Params**

  None

* **Data Params**

  None

* **Success Response:**
  
  * **Code:** 200 OK <br />
    **Content:** 
    ```json
    {
      "status": "healthy",
      "version": "1.0.0"
    }
    ```

* **Error Response:**

  None - this endpoint should always return 200 if the service is running.

* **Sample Call:**

  ```bash
  curl -X GET "http://localhost:8000/health"
  ```

* **Notes:**

  - No rate limiting applied
  - Used for monitoring and uptime checks

---

## Common Response Formats

### Success Response Structure

```json
{
  "message": "success",
  "status_code": <http_status_code>,
  "data": <response_data>
}
```

### Error Response Structure

```json
{
  "error": { "message": "<error_message>" },
  "status_code": <http_status_code>
}
```

### Validation Error Response Structure

```json
{
  "error": [
    { "message": "<validation_error_1>" },
    { "message": "<validation_error_2>" }
  ],
  "status_code": 422
}
```

---

## Rate Limiting

All product endpoints are rate-limited. When the rate limit is exceeded, the API returns:

* **Code:** 429 TOO MANY REQUESTS
* **Content:** 
  ```json
  {
    "error": { "message": "Too many calls" },
    "status_code": 429
  }
  ```

The rate limit strategy is a fixed window counter. Requests are **limited to 15 calls every 15 minutes** by default.

---

## Caching

Some endpoints are cached. The response header X-FastAPI-Cache indicates whether the request is served from cache or not (either `HIT` or `MISS`). The cache time for all endpoints are 35000 seconds by default.

Caches are stored in-memory server-side.

Response caching can be bypassed on-demand by adding `Cache-Control` directive with either `no-cache` or `no-store` value to the request header.

---

## MongoDB ObjectId Format

MongoDB ObjectIds are 24-character hexadecimal strings. Example: `507f1f77bcf86cd799439011`

Valid characters: `0-9`, `a-f` (lowercase)

---

## Product Fields Schema

The `fields` object in products is flexible and can contain any JSON structure. Common fields include:

```json
{
  "name": "string",
  "price": "number",
  "description": "string",
  // ... any other custom fields
}
```

There are no enforced constraints on the `fields` structure, allowing for flexible product data modeling.
