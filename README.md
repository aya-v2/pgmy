<div align="center">
  <img src="icon.svg" width="128" height="128" alt="PGMY Logo">
  <h1>PGMY</h1>
  <p><b>PostgreSQL to MySQL / MariaDB Schema Converter</b></p>

  <p>
    <a href="https://github.com"><img src="https://img.shields.io/badge/Release-v1.0.0-8A2BE2?style=flat-square&logo=github" alt="Version"></a>
    <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/PostgreSQL-12%2B-336791?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL"></a>
    <a href="https://www.mysql.com/"><img src="https://img.shields.io/badge/MySQL-5.7%20%7C%208.0%2B-00758F?style=flat-square&logo=mysql&logoColor=white" alt="MySQL"></a>
    <a href="https://mariadb.org/"><img src="https://img.shields.io/badge/MariaDB-10.3%2B-C0765A?style=flat-square&logo=mariadb&logoColor=white" alt="MariaDB"></a>
    <img src="https://img.shields.io/badge/Windows-Setup%20%26%20Portable-0078D4?style=flat-square&logo=windows&logoColor=white" alt="Windows">
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
    <img src="https://img.shields.io/badge/Web-GitHub%20Pages-E34F26?style=flat-square&logo=html5&logoColor=white" alt="Web">
    <img src="https://img.shields.io/badge/Dependencies-Zero-2ea44f?style=flat-square" alt="Zero Dependencies">
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f39c12?style=flat-square" alt="MIT License"></a>
  </p>
</div>

---

## What is PGMY?

**PGMY** is a fast, zero-dependency DDL migration tool that transforms PostgreSQL database exports (`pg_dump`) into clean, valid, and fully compatible MySQL and MariaDB SQL scripts.

It automatically resolves schema incompatibilities by rewriting data types, sequence linkages (`AUTO_INCREMENT`), primary keys, unique constraints, foreign keys, table indexes, timestamp formats, and JSON validation checks.

---

## Choose Your Download & Usage Format

PGMY is available across multiple interfaces:

### 1. Web App (Instant / Zero Installation)
Run PGMY directly in your browser with 100% client-side privacy. Your database schemas are parsed in memory and never leave your computer.

- Open `index.html` locally or visit your hosted GitHub Pages site.
- **Features**: Drag-and-drop `.sql` files, live table & line statistics, 1-click clipboard copy, and `.sql` file download.

---

### 2. Standalone Portable Executable (`pgmy.exe`)
For users who want a direct single-file app with zero installation or setup wizard:

- Single `.exe` file (`dist/pgmy.exe`).
- Runs immediately on any Windows machine.
- No Python installation, runtime, or dependencies needed.

---

### 3. Windows Setup Wizard (`PGMY_Setup_v1.0.0.exe`)
A traditional installer created with Inno Setup:

- Full setup wizard with Desktop Shortcut named **PGMY - PostgreSQL to MySQL Converter**.
- Start Menu entry and clean Windows Uninstaller.
- Output filename: `dist_installer/PGMY_Setup_v1.0.0.exe`.

---

### 4. Desktop GUI Source (`pgmyUI.pyw` / `pgmyUI.py`)
If you have Python installed, launch the native desktop application without a console window:

```bash
py pgmyUI.pyw
```

- Open and inspect PostgreSQL `.sql` files.
- Paste raw SQL DDL.
- Real-time conversion feedback.
- Save directly to `.sql` or copy to clipboard.

---

### 5. CLI Mode (`pgmy.py`)
For terminal power users, batch jobs, and automated migration pipelines:

```bash
# Convert pg_dump.sql to pg_dump_mysql.sql
py pgmy.py pg_dump.sql

# Convert to custom output destination
py pgmy.py pg_dump.sql output_schema.sql
```

---

## Quick Step-by-Step Migration Guide

### 1. Export Schema from PostgreSQL
Run `pg_dump` with the `--schema-only` (`-s`) flag:

```bash
pg_dump -s -O -x -U my_postgres_user -d my_database -f postgres_dump.sql
```

- `-s` (`--schema-only`): DDL table definitions, sequences, indexes, and constraints.
- `-O` (`--no-owner`): Excludes PostgreSQL owner commands.
- `-x` (`--no-privileges`): Excludes PostgreSQL privilege statements.

### 2. Convert with PGMY
- **Web App**: Drag `postgres_dump.sql` into the browser and click **Convert Schema**.
- **Desktop App**: Open `postgres_dump.sql` in PGMY and click **Convert Now**.
- **CLI**: Run `py pgmy.py postgres_dump.sql mysql_dump.sql`.

### 3. Import into MySQL or MariaDB
Import the generated MySQL script into your database:

```bash
# Direct MySQL Import
mysql -u root -p my_mysql_database < mysql_dump.sql
```

Or open **phpMyAdmin** -> select your target database -> click **Import** -> choose the converted `.sql` file -> click **Go**.

---

## Data Type Conversion Matrix

| PostgreSQL Type | Converted MySQL / MariaDB Type | Conversion Details |
| :--- | :--- | :--- |
| `serial` / `bigserial` | `int(11)` / `bigint(20) AUTO_INCREMENT` | Automatically mapped to primary key auto-increment |
| `nextval('seq'::regclass)` | `AUTO_INCREMENT` | Sequence linkage resolved to MySQL column modifier |
| `character varying(N)` | `varchar(N)` | Length preserved |
| `character varying` | `varchar(255)` | Standard default length assigned |
| `character(N)` / `char(N)` | `char(N)` | Fixed character length preserved |
| `uuid` | `char(36)` | Strips `gen_random_uuid()` / `uuid_generate_v4()` |
| `boolean DEFAULT false` | `tinyint(1) NOT NULL DEFAULT 0` | Standard MySQL boolean numeric representation |
| `boolean DEFAULT true` | `tinyint(1) NOT NULL DEFAULT 1` | Standard MySQL boolean numeric representation |
| `numeric(P, S)` / `decimal` | `decimal(P, S)` | Exact precision and scale preserved |
| `json` / `jsonb` | `longtext` | Added `CHECK (json_valid(...))` constraint |
| `timestamp without time zone` | `timestamp NULL DEFAULT NULL` | Standardized datetime compatibility |
| `integer` / `int4` | `int(11)` | Standard integer |
| `smallint` / `int2` | `smallint(6)` | Small integer |
| `bigint` / `int8` | `bigint(20)` | Big integer |
| `double precision` | `double` | Double precision float |
| `real` | `float` | Single precision float |
| `::character varying`, `::numeric` | *(Removed)* | All PostgreSQL casting syntax cleanly stripped |

---

## How to Build the Installer with Inno Setup

PGMY includes an Inno Setup configuration script in [`installer.iss`](installer.iss).

### Automated 1-Step Build:
Run the build script:
```bash
py build_exe.py
```
This script will:
1. Compile the portable standalone executable to `dist/pgmy.exe`.
2. Automatically locate your installed Inno Setup Compiler (`ISCC.exe`) and build the installer wizard to `dist_installer/PGMY_Setup_v1.0.0.exe`.

### Manual Build in Inno Setup GUI:
1. Open the **Inno Setup Compiler** application.
2. Click **File** -> **Open** and select `installer.iss`.
3. Click **Build** -> **Compile** (or press `Ctrl+F9`).
4. The setup package will be generated in `dist_installer/PGMY_Setup_v1.0.0.exe`.

---

## Project Structure

```text
pgmy/
├── icon.ico              Windows application icon
├── icon.png              High-resolution PNG icon
├── icon.svg              Vector logo (Cow & Dolphin mascot art)
├── index.html            Browser-based web converter (GitHub Pages)
├── pgmy.py               CLI conversion engine & launcher
├── pgmyUI.pyw            Desktop GUI (Tkinter, zero console popup)
├── pgmyUI.py             Desktop GUI source script
├── build_exe.py          Automated .exe & Inno Setup compiler script
├── pgmy.spec             PyInstaller specification file
├── installer.iss         Inno Setup wizard configuration script
├── README.md             Documentation & usage guide
└── LICENSE               MIT License
```

---

## License

This project is licensed under the [MIT License](LICENSE).
