<div align="left">
  <div>
    <img src="img/icon.svg" width="128" height="128" align="left" alt="PGMY Logo">
    <h1>PGMY</h1>
    <p><b>PostgreSQL to MySQL / MariaDB Schema Converter</b></p>

  <p>
    <a href="https://aya-v2.github.io/pgmy/"><img src="https://img.shields.io/badge/web-github%20pages-E34F26?logo=html5&logoColor=white" alt="Web App"></a>
    <a href="https://github.com/aya-v2/pgmy/releases"><img src="https://img.shields.io/badge/release-v1.0.0-8A2BE2?logo=github" alt="Release v1.0.0"></a>
    <img src="https://img.shields.io/badge/windows-installer%20%26%20portable-0078D4?logo=windows&logoColor=white" alt="Windows">
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8+"></a>
    <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/postgresql-12%2B-336791?logo=postgresql&logoColor=white" alt="PostgreSQL"></a>
    <a href="https://www.mysql.com/"><img src="https://img.shields.io/badge/mysql-5.7%20%7C%208.0%2B-00758F?logo=mysql&logoColor=white" alt="MySQL"></a>
    <a href="https://mariadb.org/"><img src="https://img.shields.io/badge/mariadb-10.3%2B-C0765A?logo=mariadb&logoColor=white" alt="MariaDB"></a>
    <img src="https://img.shields.io/badge/dependencies-zero-brightgreen" alt="Zero Dependencies">
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-f39c12" alt="MIT License"></a>
  </p>
</div>

  <p>
    <a href="#what-is-pgmy">Overview</a> &bull;
    <a href="#web-app-instant">Web App</a> &bull;
    <a href="#windows-app--installer">Windows App</a> &bull;
    <a href="#desktop-gui-python">Desktop GUI</a> &bull;
    <a href="#quick-start-cli">CLI Usage</a> &bull;
    <a href="#step-by-step-migration-guide">Migration Guide</a> &bull;
    <a href="#data-type-conversion-matrix">Type Matrix</a> &bull;
    <a href="#build-from-source">Build Suite</a> &bull;
    <a href="#project-structure">Structure</a>
  </p>
</div>

---

## What is PGMY?

**PGMY** is a fast, zero-dependency migration suite that transforms PostgreSQL database DDL dumps (`pg_dump`) into clean, valid, and fully compatible MySQL and MariaDB SQL scripts.

It parses schema definitions to automatically rewrite data types, sequence linkages (`AUTO_INCREMENT`), primary keys, unique constraints, foreign keys, table indexes, timestamp formats, and JSON validation checks.

---

## Web App (Instant)

Run PGMY directly in your browser with zero installation or setup:

### **[Launch PGMY Web App (aya-v2.github.io/pgmy)](https://aya-v2.github.io/pgmy/)**

- **100% Client-Side:** Schema conversions happen entirely in your browser. No data is sent over the network.
- **Drag & Drop .sql Upload:** Drag any PostgreSQL `.sql` dump file into the browser to load and convert instantly.
- **1-Click Actions:** Copy converted MySQL DDL to clipboard or download as a `.sql` file.
- **Keyboard Shortcuts:** Press `Ctrl + Enter` (or `Cmd + Enter`) to convert immediately.
- **Themes:** Supports Light and Dark modes.

---

## Windows App & Installer

For Windows users who want a ready-to-use desktop application with zero Python setup required:

### 1. Windows Setup Wizard ([`PGMY_Setup_v1.0.0.exe`](https://github.com/aya-v2/pgmy/releases/latest/download/PGMY_Setup_v1.0.0.exe))
- Traditional Windows installer built with Inno Setup 7.
- Creates Start Menu shortcuts and a Desktop Shortcut named **PGMY - PostgreSQL to MySQL Converter**.
- Includes a clean Windows uninstaller.
- **[Download Installer (PGMY_Setup_v1.0.0.exe)](https://github.com/aya-v2/pgmy/releases/latest/download/PGMY_Setup_v1.0.0.exe)**

### 2. Standalone Portable Executable ([`pgmy.exe`](https://github.com/aya-v2/pgmy/releases/latest/download/pgmy.exe))
- Single standalone `.exe` file.
- Runs immediately on any Windows machine with zero installation or setup wizard.
- No Python runtime or third-party dependencies required.
- **[Download Portable Executable (pgmy.exe)](https://github.com/aya-v2/pgmy/releases/latest/download/pgmy.exe)**

*(You can also find all release assets on the [GitHub Releases page](https://github.com/aya-v2/pgmy/releases).)*

---

## Desktop GUI (Python)

If you have Python installed, PGMY includes a native desktop interface built with Python's standard Tkinter library:

### Launch GUI
- **Direct Double-Click (No terminal needed):**
  Simply double-click [`pgmyUI.pyw`](pgmyUI.pyw) in File Explorer. It opens immediately like a native desktop app with zero console/terminal popup.
- **Run via Terminal (Windowless mode on Windows):**
  ```bash
  py pgmyUI.pyw
  ```
- **Standard Python Execution:**
  ```bash
  py pgmyUI.py
  ```

### GUI Features
- **Open .sql Files:** Load PostgreSQL schema dumps directly into the editor.
- **Paste DDL:** Paste raw SQL snippets straight into the input pane.
- **Side-by-Side View:** Compare the input PostgreSQL schema and generated MySQL DDL in real time.
- **1-Click Actions:** Convert instantly, copy output to clipboard, or save directly to a `.sql` file.

---

## Quick Start (CLI)

For terminal users, batch jobs, and automated migration scripts:

### 1. Basic Conversion
Convert any PostgreSQL `.sql` dump into a MySQL-compatible script:

```bash
py pgmy.py postgres_schema.sql
```
*Output: `postgres_schema_mysql.sql` generated in the same directory.*

### 2. Custom Output Path
Specify a custom destination file:

```bash
py pgmy.py input_pg_dump.sql output_mysql_schema.sql
```

---

## Step-by-Step Migration Guide

### 1. Export Schema from PostgreSQL
Export a clean, schema-only DDL dump from your PostgreSQL database using `pg_dump`:

```bash
pg_dump -s -O -x -U my_user -d my_database -f schema_pg.sql
```

- `-s` (`--schema-only`): DDL table definitions, sequences, indexes, and constraints.
- `-O` (`--no-owner`): Excludes PostgreSQL owner statements.
- `-x` (`--no-privileges`): Excludes PostgreSQL privilege statements.

### 2. Convert with PGMY
Run PGMY using the Web App, Windows App, Desktop GUI, or CLI:

```bash
py pgmy.py schema_pg.sql schema_mysql.sql
```

### 3. Import into MySQL or MariaDB
Import the generated MySQL script into your database:

```bash
# MySQL Command Line
mysql -u root -p my_target_database < schema_mysql.sql
```

Or open **phpMyAdmin** -> select your target database -> click **Import** -> select `schema_mysql.sql` -> click **Go**.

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

## Build from Source

You can compile the portable `.exe` and the Inno Setup installer wizard locally:

### Build Commands:
- **Build Both (Portable .exe + Setup Installer):**
  ```bash
  py build_exe.py
  ```
- **Build Portable `.exe` Alone:**
  ```bash
  py build_exe.py --exe-only
  ```
- **Build Setup Installer Alone:**
  ```bash
  py build_exe.py --installer
  ```

### Inno Setup GUI Build:
1. Open the Inno Setup Compiler application.
2. Open [`installer.iss`](installer.iss).
3. Click **Build** -> **Compile** (or press `Ctrl+F9`).

---

## Project Structure

```text
pgmy/
├── img/
│   ├── icon.ico          Windows icon asset
│   ├── icon.png          High-resolution PNG mascot logo
│   ├── icon.svg          Vector mascot artwork
│   ├── mysql.svg         MySQL logo vector
│   ├── postgre.svg       PostgreSQL logo vector
│   └── setup.png         Inno Setup installer wizard artwork
├── js/
│   └── app.js            Client-side conversion engine & UI logic
├── index.html            Web application (GitHub Pages)
├── pgmy.py               Core CLI conversion engine
├── pgmyUI.py             Desktop GUI application (Tkinter)
├── pgmyUI.pyw            Desktop GUI launcher (Windowless / No console)
├── build_exe.py          Automated .exe & Inno Setup build script
├── installer.iss         Inno Setup 7 configuration script
├── README.md             Documentation & usage guide
├── LICENSE               MIT License
└── .gitignore            Git configuration
```

---

## License

This project is open-source and available under the [MIT License](LICENSE).
