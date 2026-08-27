# 🐘 PostgreSQL to MySQL / MariaDB Schema Converter 🐬

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)]()

A lightweight, standalone Python CLI tool to convert PostgreSQL (`pg_dump`) DDL schema exports into clean, valid MySQL / MariaDB SQL scripts.

---

## Features

- **Zero External Dependencies**: Built entirely using Python's standard library (`re`, `sys`, `pathlib`).
- **Sequences & Auto Increment**: Automatically detects PostgreSQL `nextval()` sequences and converts them to `AUTO_INCREMENT`.
- **Constraint Handling**:
  - Primary Keys (`PRIMARY KEY`)
  - Unique Keys (`UNIQUE KEY`)
  - Secondary Indexes (`KEY` / `INDEX`)
  - Foreign Key constraints (`FOREIGN KEY`) with cascading rules (`ON DELETE CASCADE`, `ON DELETE SET NULL`, `RESTRICT`).
- **Postgres Syntax Stripping**: Removes Postgres-specific type casts (e.g., `'SIEGE'::character varying`, `'0'::numeric`, `::regclass`).
- **Safe Import Headers**: Wraps the output with `SET FOREIGN_KEY_CHECKS = 0;`, transactions (`START TRANSACTION;` / `COMMIT;`), and `utf8mb4_unicode_ci` collations.

---

## Type Conversion Mapping

| PostgreSQL Type | Converted MySQL / MariaDB Type |
| :--- | :--- |
| `character varying(N)` / `varchar` | `varchar(N)` |
| `character varying` (no length) | `varchar(255)` |
| `character(N)` / `char(N)` | `char(N)` |
| `uuid` | `char(36)` |
| `boolean DEFAULT false` | `tinyint(1) NOT NULL DEFAULT 0` |
| `boolean DEFAULT true` | `tinyint(1) NOT NULL DEFAULT 1` |
| `numeric(P, S)` / `decimal` | `decimal(P, S)` |
| `integer` / `int4` | `int(11)` |
| `smallint` / `int2` | `smallint(6)` |
| `bigint` / `int8` | `bigint(20)` |
| `serial` / `bigserial` | `int(11)` / `bigint(20) AUTO_INCREMENT` |
| `json` / `jsonb` | `longtext` with `CHECK (json_valid(...))` |
| `timestamp(0) without time zone` | `timestamp NULL DEFAULT NULL` |
| `double precision` / `real` | `double` / `float` |

---

## Quick Start

### 1. Requirements
- **Python 3.8+** (no `pip install` needed).

### 2. Export your PostgreSQL Schema
Export a **schema-only** dump from PostgreSQL using `pg_dump`:
```bash
pg_dump -U postgres --schema-only -d my_postgres_db > postgres_dump.sql
```

### 3. Convert to MySQL
Run the converter script:
```bash
# Specify input and output filenames
python pg_to_mysql.py postgres_dump.sql mysql_schema.sql

# Or let it auto-name the output (creates postgres_dump_mysql.sql)
python pg_to_mysql.py postgres_dump.sql
```

### 4. Import into MySQL / MariaDB
```bash
mysql -u root -p my_mysql_db < mysql_schema.sql
```

---

## 📁 Repository Structure

```text
├── pg_to_mysql.py    # Main converter script
├── README.md         # Documentation
└── LICENSE           # MIT License
```

---

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).
```
