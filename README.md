<div align='center'>
<img src='logo.svg' alt='IT Compass Logo' width='300'>
</div>

# 🧭 IT Compass

**IT Compass** is a web application designed to calculate ratings of Russian subjects for IT specialists, tailored to their qualification levels and based on objective metrics.

🚧 **Status:** Under active development.

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/python-%233670A0.svg?style=for-the-badge&logo=python&logoColor=ffdd54)
![FastAPI](https://img.shields.io/badge/fastapi-%23009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/sqlalchemy-%23D71F00.svg?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-%23000000.svg?style=for-the-badge)
![HTML](https://img.shields.io/badge/html-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/css-%23663399.svg?style=for-the-badge&logo=css&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![D3.js](https://img.shields.io/badge/D3.JS-%23000000.svg?style=for-the-badge&logo=D3&logoColor=#ff823e)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)

## 🗺️ Roadmap

### Analysis & Modeling

* [x] Define and analyze subject domain, user segments, and core workflows
* [x] Devise scoring methodology
* [x] Design relational database schema and ER diagram

### Backend

* [x] Set up PostgreSQL via Docker Compose
* [x] Implement database models and constraints with SQLAlchemy
* [x] Configure database migrations with Alembic
* [x] Seed reference tables (`districts`, `regions`, `metrics`, `grades`)
* [ ] Write a CLI tool for database management (`setup`, `clear`, `refresh`)
* [x] Extract & Load: Implement CSV ingestion from Google Sheets into `raw_metric_records`
* [ ] Implement the /subjects endpoint with filtering by district and subject
* [ ] Implement the /subjects/{subject_slug} endpoint
* [ ] Implement the /subjects/compare endpoint for comparing two subjects
* [ ] Implement the /subjects/rating endpoint

## 📚 Documentation

> Note: All documentation files are written in **Russian**.

* [Glossary](docs/GLOSSARY.md)
* [Project specification](docs/spec.md)
* [Scoring methodology](docs/scoring-methodology.md)

## 🪪 License

Distributed under the MIT License. See `LICENSE.txt` for more information.
