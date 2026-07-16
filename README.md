# High-Performance Django API (Eliminating N+1 Queries)

This repository contains a containerized Django REST API demonstrating the classic **N+1 query problem**, followed by two levels of database optimization using Django's ORM capabilities.

The primary goal of this project is to illustrate how naive database queries degrade performance as data scales, and how eager loading, database annotations, and subqueries can reduce database queries to a constant $O(1)$ factor.

---

## 🛠️ Technology Stack

* **Language:** Python 3.12
* **Framework:** Django 5.x, Django REST Framework
* **Database:** PostgreSQL 15
* **Server:** Gunicorn
* **Containerization:** Docker & Docker Compose
* **Data Generation:** Faker
* **HTTP Client:** Requests (for benchmarking)

---

## 📁 Project Structure

```text
django-nplusone-api/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── manage.py
├── benchmark.py
├── submission.json
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── blog/
    ├── __init__.py
    ├── apps.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    ├── middleware.py
    ├── migrations/
    │   └── __init__.py
    └── management/
        └── commands/
            └── seed_db.py
```

---

## 🚀 Getting Started (Docker Compose)

The entire project is containerized. To build, run migrations, seed the database, and start the application server, simply execute:

```bash
docker compose up --build
```

Once the containers are running and healthy (health check takes around 10–15 seconds to finish):
* The Django server will be accessible at `http://localhost:8000`.
* The PostgreSQL database will be listening on `localhost:5432`.

### Clean database state & restart
To reset the database, run:
```bash
docker compose down -v
docker compose up --build
```

---

## 🔌 API Endpoints

All endpoints return a JSON array of post records. The server logs the query count using the `X-Query-Count` response header.

### 1. Naive Endpoint (`GET /api/posts/naive`)
Demonstrates the classic N+1 query bottleneck.
* **Query count:** 401 queries (1 for Posts + 200 for Authors + 200 for Comment Counts)
* **Response structure:**
  ```json
  [
    {
      "id": 1,
      "title": "A Fake Post Title",
      "author_name": "John Doe",
      "comment_count": 10
    }
  ]
  ```

### 2. Optimized Endpoint (`GET /api/posts/optimized`)
Fixes the N+1 problem by leveraging eager loading and database aggregation.
* **ORM optimization:** `select_related('author')` and `annotate(comment_count=Count('comments'))`
* **Query count:** 1 query ($O(1)$)
* **Response structure:** Same as the naive endpoint.

### 3. Advanced Endpoint (`GET /api/posts/advanced`)
Calculates an author-wide aggregate field (total views for all posts written by the author of each post) in a single database query.
* **ORM optimization:** Eager loading, comment count aggregation, and a SQL `Subquery` to fetch the author's total views.
* **Query count:** 1 query ($O(1)$)
* **Response structure:**
  ```json
  [
    {
      "id": 1,
      "title": "A Fake Post Title",
      "author_name": "John Doe",
      "comment_count": 10,
      "total_author_views": 3500
    }
  ]
  ```

---

## 📊 Benchmarking & Performance Results

A python script `benchmark.py` is included to measure the response time and query performance of the three API endpoints.

### Run Benchmark
First, install the benchmark script dependencies locally (ensure you have Python installed):
```bash
pip install requests
```

To run benchmarks on all three endpoints automatically:
```bash
python benchmark.py all http://localhost:8000
```

To run a benchmark on a single endpoint:
```bash
python benchmark.py http://localhost:8000/api/posts/naive
```

### Expected Output
The benchmarking script will output summaries for each endpoint and write/update the results to `submission.json` in the project root:

```json
{
  "naive": {
    "query_count": 401,
    "avg_response_ms": 182.4,
    "min_response_ms": 178.1,
    "max_response_ms": 190.5
  },
  "optimized": {
    "query_count": 1,
    "avg_response_ms": 23.6,
    "min_response_ms": 22.0,
    "max_response_ms": 25.2
  },
  "advanced": {
    "query_count": 1,
    "avg_response_ms": 25.7,
    "min_response_ms": 24.4,
    "max_response_ms": 27.9
  }
}
```

---

## 📸 Performance Comparison

_Visualizing query count reductions:_

| Endpoint | Query Count | Latency Profile | Complexity |
| :--- | :---: | :---: | :---: |
| Naive | 401 | 🔴 High | $O(N)$ |
| Optimized | 1 | 🟢 Low | $O(1)$ |
| Advanced | 1 | 🟢 Low | $O(1)$ |

---

## 🧪 Database Seeder
The custom seeding command can be run manually using:
```bash
python manage.py seed_db
```
This command deletes all existing data and populates:
* **20** Authors
* **200** Posts (exactly 10 posts per author)
* **2000** Comments (exactly 10 comments per post)
