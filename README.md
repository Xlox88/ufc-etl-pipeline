# UFC Data Pipeline

ETL pipeline that ingests UFC fighter and fight data from Kaggle, transforms it, and loads it into a PostgreSQL database running in Docker.

## Stack

- Python 3.14
- PostgreSQL 15 (Docker)
- pandas, psycopg2, python-dotenv
- pytest
- Makefile

## Project Structure
```
docker-exercise/
├── src/
│   ├── extract.py       # Reads raw CSVs into DataFrames
│   ├── transform.py     # Cleans and standardizes data
│   ├── load.py          # Connects to PostgreSQL and inserts data
│   └── main.py          # Orchestrates the full pipeline
├── tests/
│   ├── test_extract.py
│   └── test_transform.py
├── .env                 # DB credentials (not committed)
├── docker-compose.yml   # PostgreSQL container definition
├── requirements.txt
└── Makefile
```

## Setup

1. Clone the repo
2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\Activate
```
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Configure credentials in `.env`:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ufc_db
DB_USER=ufc_user
DB_PASSWORD=ufc_pass
```
5. Start the database:
```bash
make up
```

## Usage

Run the full pipeline:
```bash
make run
```

Run tests:
```bash
make test
```

## Data Source

[UFC Dataset — Kaggle](https://www.kaggle.com/datasets/rajeevw/ufcdata)

Contains 3,596 fighter records and 6,012 fight records.

## Pipeline Overview

**Extract** — Loads `raw_fighter_details.csv` and `raw_total_fight_data.csv` into pandas DataFrames via the Kaggle API.

**Transform** — Cleans and standardizes data: parses height to inches, reach to inches, weight to lbs, converts DOB to datetime, drops null fighter names, normalizes column names.

**Load** — Creates `fighters` and `fights` tables in PostgreSQL if they don't exist, then inserts records with proper NULL handling. Skips duplicate fighters on conflict.