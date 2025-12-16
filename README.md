# Product Catalog Service (Systatum IMOTS Submission)

**I proudly present my submission for the Systatum Intern Member of Technical Staff Engineering Challenges.**

As required, this document will explain everything about all the things done in this work, from my initial thoughts, design decisions, discussions and limitations.

The service is live and its REST API can be accessed from: [dev.alibata.web.id/api/products](https://dev.alibata.web.id/api/products)

See also [setup guide](./docs/SETUP_GUIDE.md) in the `/docs` folder for local debugging.

---

## Table of Contents

1. [Introduction](#introduction)
2. [Design Principles](#design-principles)
3. [Architecture Options & Chosen Approach](#architecture-options--chosen-approach)
	- [Data Modeling](#data-modeling)
	- [SQL vs NoSQL](#sql-vs-nosql)
	- [Hybrid Idea](#hybrid-idea)
	- [Model-Controller-Service](#model-controller-service)
4. [Technology Stack](#technology-stack)
5. [Implementation](#implementation)
	- [MongoDB Atlas](#mongodb-atlas)
	- [RESTful APIs](#restful-apis)
	- [Caching](#caching)
	- [Tests](#tests)
6. [What I Could Have Done Better](#what-i-could-have-done-better)
    - [Security](#security)
    - [Observability](#observability)
    - [Fragmented API Documentations](#fragmented-api-documentations)
    - [Soft Deletion](#soft-deletion)
    - [Containerization](#containerization)
8. [Conclusion](#conclusion)

---

## Introduction

The task is to basically build a product catalog service with these two main requirements:
1. CRUD functionality.
2. Arbitrary attributes.

And it is noted explicitly and implicitly that the application shall be an API service without requiring a front-end.

While CRUD operations are the most basic thing one can implement for an application, to have records with dynamic attributes is not quite trivial. Well, CRUDs are quite clear about what approach you should take, but the latter requires more careful considerations. For example, you can't just (or shouldn't) add infinite columns to a relational database.

Older discussions on this problem mentions of an [Entity-attribute value model](https://stackoverflow.com/a/3016035/22757759) in relational database systems which specify that there be dedicated tables to store key-value facts as rows relating to an entity. While powerful, this approach has several problems, with the usual suspects being data integrity, performance and maintenance. Basically, it's just not optimal to handle this added complexity, from a developer experience standpoint.

In recent times, PostgreSQL has supported columns with JSONB data type (JSON as binary data). You can even do SQL operations such as querying, joining and indexing on the semi-structured data stored in these columns. As a matter of fact, I have used this column type in my previous hobby/learning projects to store implementation-specific data. PostgreSQL's JSONB are claimed to be so convenient and fast that it might as well [replaced EAV models](https://en.wikipedia.org/wiki/Entity%E2%80%93attribute%E2%80%93value_model#PostgreSQL:_JSONB_columns). However, why stop at it? Schema-less databases have grown so popular in the last decades. These database systems literally put JSON (to some extent) at their core (at least for MongoDB). The nature of the data stored in these systems are ever changing and flexible. And so, when it comes down to considering feasible paths to take for persistent storage in this challenge, I'm presented with two contrasting paradigms: SQL and NoSQL.

## Design Principles

Before advancing further, I guess I should state the rules of thumb I went with in this challenge. For the rest of the development, I will be basing my judgement (in all its limitations) from these two basic principles:
1. Minimality
2. Scalability

Minimality means the least possible concern that the system is going to concern itself with, it should be small and isolated, no unnecessary externalities, and it's responsible only for recording products. For example, I will only build a backend service without a front-end, for the purpose of minimal development cognitive load.

Scalability means that the system should well, be able to be expand efficiently in terms of maintainability and performance. For example, we want it to be easy to horizontally scale this system, and at the same time we want it to be easily maintainable by applying software engineering best practices. To achieve these, certain things need to be considered.

## Architecture Options & Chosen Approach

In the context of our application, being that a product catalog, the workload is I assume read-heavy, the schema is dynamic/evolving, and the dominant access pattern is querying by known fields (e.g. ID) plus a variable set of attributes. These assumptions will be the foundation for my architectural decisions.

### Data Modeling

As stated in the question, the product record is presented in JSON as the following:
```json
{
	"id": ....,
	"fields": {
		"name": "ultramilk",
		"price": 25000
	}
}
```
The `fields` field is where the variable attributes live. Programmatically, this can be achieved using dictionary-like data structures. Performing field updates, merging, and insertion is then as simple as manipulating said dictionary.

For example, in Python, the data can be represented using the following `Product` class:
```python
class Product:
	id: str
	# ...we can add more static attributes here...
	fields: Dict[str, Any]
```
And just like that, we have successfully manifested our data structure in memory.

### SQL vs NoSQL

As I have mentioned before, there are two approaches we can take to persistently store our arbitrary attributes:
- The first idea is to leverage the JSONB column supported by PostgreSQL.
- And the second is just to use a NoSQL database altogether, and leverage that fully.

Using PostgreSQL, we can of course benefit from its solid relational and transactional model. However, this capability might not be as relevant for our specific use case. We don't need complex relationships for a simple product catalog. So, the second option sounds more like what we simply need.

Why NoSQL? Well, recalling back to my previous design principles, I prefer to omit unnecessary complexity. This does not mean that NoSQL databases themselves are simple, but we want to focus our concern more efficiently. Furthermore, document or NoSQL stores are already inherently scalable (sharding, multi-master node, etc), so it can increase the overall scalability of our app. In the end, I chose MongoDB as the primary data store. It is not too complex, and it has the attributes we want from NoSQL systems.

Let's consider again the nature of `Product` data: It is self-contained, preferably denormalized and is rarely transactional across entities. A product does not meaningfully depend on other products, and updates are typically scoped to a single document. This maps almost perfectly to a document-oriented storage model. And we won't worry too much about strict consistency as `Product` data is not assumed to be critical (we probably don't want to put transactional stuff in there) so an [eventually consistent](https://en.wikipedia.org/wiki/Eventual_consistency) system is probably fine.

### Hybrid Idea

But this presented some challenges, especially when we start considering the externalities. What if we want to have some kind of an inventory or a payment system? Surely, we need a `price` field to be consistent everywhere, we don't want legal repercussions from would-be-customers if they think an item cost $5 but they paid $10. Well, I wouldn't go too in depth into this matter as I don't have the substantial system design experience to say confidently. However, the overall gist is that we can instead combine both paradigms. The product catalog is a self-contained service, it has its own document store, but it interacts with other services with their own respective databases such that we can mitigate their weaknesses in a distributed manner. At least that's what I think.

![Distributed System](./docs/cloud-configuration-2025-12-14-070733.svg)
*An example naive architecture of a hybrid database configuration.*

### Model-Controller-Service

For the structure of the code itself, I followed the Model-Controller-Service pattern as a way to separate concerns into three layers. This pattern is similar to traditional MVC with the difference being that we don't use Views, instead, we have Services which is the layer in the program that concerns itself with the business logic. By separating the business logic, we can create unit tests nicely for each logic. Besides that, nothing special, the Controller layer still handle REST API requests and orchestrate program flow, while the Model layer provides abstractions to the data layer.

```
program/
├── src/
│   ├── controller/
│   ├── models/
│   └── service/
└── entrypoint.py
```
*Example of folders organization for a Python app following the MCS pattern.*

With this, we can at least enforce some code maintainability.

## Technology Stack

I use the MFPB stack:
- Python
- FastAPI
- Beanie
- MongoDB

The catalog service is a pure Python program. In addition to being one of the languages noted to be used in Systatum, I choose Python because it is easy, quick to code, and apparently everybody is using it for backend, coming second only to JavaScript.[^1] As a matter of fact, I feel like Python is starting to become my main programming language...

<!-- ![athariqk's Top Languages](./docs/profile-stats.png)\ -->
![athariqk's Top Languages](https://github-readme-stats.vercel.app/api/top-langs/?username=athariqk&theme=vue-dark&show_icons=true&hide_border=true&layout=compact)\
*[Github profile stats generator](https://gh-stats-gen.vercel.app/)*

Anecdotes aside, I think it is true that Python provides an excellent set of libraries and frameworks to build modern apps. The FastAPI framework is based on ASGI which specifies asynchronous web services. As a result, services can utilize concurrency and benefit from the big performance boost needed for serious scalable production use.

In the data layer, I will be using MongoDB. In addition to the advantages previously discussed, this database is the most popular choice for a flexible document-oriented NoSQL store.[^1]

In the model layer, I will be using Beanie ODM (Object-document mapper) to provide data access based on Pydantic models. With it, we can logically think of documents as objects, abstracting away the unnecessary details.

[^1]: [Most popular technologies from the Stack Overflow Developer Survey 2025](https://survey.stackoverflow.co/2025/technology)

## Implementation

### MongoDB Atlas

I use a cloud-based service for the MongoDB database as opposed to self-deploying it. This translates well to a hypothetical production scenario where we may want to rapidly scale out the database either through sharding or replication. Atlas takes care all of that for us.

In MongoDB, "objects" are stored as "documents", and documents are organized into a "collection", while each collection constitutes to what's called the "database". Each document has a single unique object ID that is a 24-characters hexadecimal string:

```json
{
	"_id": "693d4c78a8ee6c525277c840",
	"fields": {
		...
	}
}
```
*A JSON string representing a single document in a collection.*

### RESTful APIs

Interactive API can be accessed via the `/docs` endpoint.

One important design choice here is **partial updates** (PATCH). Updating a product does not require resending the entire document. Incoming `fields` are merged with existing fields instead of completely replaced.

More about this section be found in [API.md](./docs/API.md).

### Caching

I implemented caching with the [FastAPICache](https://github.com/long2ice/fastapi-cache) library. This library will take care of control headers and provide `@cache` decorator for functions, caching their result. I simply decorated the `GET /` (all products) and `GET /{id}` (single product) endpoints. Although the library supports multiple storage backends, in here I used the in-memory (in-process) cache backend for quick demonstration.

I performed two load tests using [Locust](https://locust.io/) against the live server which is just a single-node dumb machine. First test is run with response caching disabled and the second one with caching enabled. I have provided full reports in the [docs](./docs) folder, but the following is the summary.

| Metric | No Caching | With Caching | Improvement |
|--|--|--|--|
| Requests Per Second *(RPS)* | 77.12 | 115.54 | **+50%** |
| Response Time *(median)* | 670 ms | 230 ms | **-65.7%** |

*Comparative results from load testing against the live API. Average run-time is 3.5 minutes*

As we can see, enabling caching to our product catalog service **boosts** its performance big time. With caching, test results show stable **1.5x** more RPS and **3x** lower response time and of course, the endpoints benefitting the most are `GET /` and `GET /{id}` endpoints. This means that read requests are correctly served with cached contents, cutting excess traffic going to the Atlas database and significantly increasing throughput.

I think it's amazing how a "simple" optimization like this can bring such great benefits, kind of reminiscent to the pareto principle. Well, I guess this applies to a lot of things in computer science in general.

These results justify and greatly emphasize the importance of adding a caching layer to backend systems.

### Tests

In this submission, I have also included automatic code testing using `pytest` consisting of unit tests and up to API tests. Also, I think it's imperative for me to say that most of the tests are the only thing in the code that is generated by a code assist LLM, which seem to be a lot more common practice these days.
 
![software testing pyramid](https://encrypted-tbn0.gstatic.com/licensed-image?q=tbn:ANd9GcQsK-OopVly79OVSzsNG2x5tIJaNO5i-BouyeEC_7qKIr04je_EAdtiia02glf0R17TDKyPyt5HuqhRwqgOJVDTQzHWBJeUD9f7YcF53MmqJ9BnaJI)
*Levels of software testing*

To run these tests, simply run `pytest` on the command line.

## What I Could Have Done Better

### Security

The current implementation lacks an authentication layer, partly for easier debugging. In real environment, integrating request authentication and authorization such as bearer authentication via JWT (JSON Web Tokens) or more elaborate schemes like OAuth2 is essential to ensure that only authorized users can perform write operations (`POST`, `PATCH`, `DELETE`) on the product catalog.

### Observability

Right now, the application relies on standard output for logging. For a real distributed system, this might not be sufficient for debugging issues. I would like to implement structured logging (JSON format) and integrate an observability stack (Prometheus, etc). This would allow us to monitor API latency, error rates, and resource consumption in **real-time**.

### Fragmented API Documentations

Currently, there are two sources of truth for API documentation, one from `/docs/API.md` and another from OpenAPI docs generated by FastAPI. This is not optimal and may be considered a tech debt. Such pattern could lead to mistakes and confusion. But why have this pattern in the first place? It's because we may also want a purely text-based API documentation, which can later be ported to many other formats.

I think a better way is to have a documentation generator similar to Doxygen but for generating/converting OpenAPI docs to markdown or PDF. This then can be automated with scripts and integrated into a CI/CD pipeline.

### Soft Deletion

The current `DELETE` endpoint performs a hard delete, permanently removing the document from the database. In my experience, data is rarely truly destroyed due to some specific reasons like auditability or recoverability. A better approach would be some kind of soft deletion.

By adding an `is_deleted` boolean flag or a `deleted_at` timestamp field to the document model, I think we can filter out "deleted" items in standard queries while preserving the data for historical analysis or restoration. In PostgreSQL this is easy, but I have never tried this pattern in a NoSQL database.

### Containerization

Although the service is hosted, I deployed it directly. Wrapping the application in a Docker container would ensure environment consistency across development, testing, and production.

## Conclusion

Building this Product Catalog Service was a refreshing challenge that allowed me to explore the intersection of flexible data modeling and high-performance API design. By choosing a NoSQL approach with MongoDB, I was (in theory) able to meet the requirement for arbitrary attributes without the overhead of complex patterns in SQL. Furthermore, implementing the Model-Controller-Service pattern ensured that the codebase remains modular and testable, while the caching layer proved to be a critical component for scaling read throughput.

I believe this submission demonstrates not just my ability to write code, but my ability to make architectural decisions based on trade-offs. I am eager to bring this mindset and my enthusiasm for building (and learning!) efficient software to the engineering team at Systatum.

Thank you for reviewing my work.

---

Authored by Ahmad Ghalib Athariq for the Systatum IMOTS Engineering Challenges (2025).