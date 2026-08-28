#!/usr/bin/env python3
"""
PGMY - PostgreSQL to MySQL / MariaDB Schema Converter
Multi-Interface: CLI + Desktop GUI + Web Support.

Usage:
    python pgmy.py                 # Launches the Desktop GUI
    python pgmy.py --gui           # Explicitly launches the GUI
    python pgmy.py <in.sql> [out]  # Runs in CLI mode
"""

import sys
import re
from pathlib import Path


def clean_col_def(col_name: str, def_str: str, is_auto_inc: bool) -> str:
    # 1. Strip PostgreSQL type casts (e.g. ::character varying, ::numeric)
    def_str = re.sub(r'::[a-zA-Z0-9_\s\(\)]+', '', def_str)

    # 2. UUID -> char(36)
    def_str = re.sub(r'\buuid\b', 'char(36)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'DEFAULT\s+(?:gen_random_uuid\(\)|uuid_generate_v4\(\))', '', def_str, flags=re.IGNORECASE)

    # 3. Varchar & Character types
    def_str = re.sub(r'character varying\((\d+)\)', r'varchar(\1)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'character varying', 'varchar(255)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bcharacter\((\d+)\)', r'char(\1)', def_str, flags=re.IGNORECASE)

    # 4. Timestamps
    if re.search(r'timestamp(?:\(\d+\))?\s+without time zone\s+DEFAULT\s+CURRENT_TIMESTAMP\s+NOT NULL', def_str, re.IGNORECASE):
        def_str = 'timestamp NOT NULL DEFAULT current_timestamp()'
    elif re.search(r'timestamp(?:\(\d+\))?\s+without time zone\s+NOT NULL', def_str, re.IGNORECASE):
        def_str = 'timestamp NOT NULL'
    elif re.search(r'timestamp(?:\(\d+\))?\s+without time zone', def_str, re.IGNORECASE):
        def_str = 'timestamp NULL DEFAULT NULL'

    # 5. Booleans
    if re.search(r'boolean\s+DEFAULT\s+false\s+NOT NULL', def_str, re.IGNORECASE):
        def_str = 'tinyint(1) NOT NULL DEFAULT 0'
    elif re.search(r'boolean\s+DEFAULT\s+true\s+NOT NULL', def_str, re.IGNORECASE):
        def_str = 'tinyint(1) NOT NULL DEFAULT 1'
    elif re.search(r'boolean\s+NOT NULL', def_str, re.IGNORECASE):
        def_str = 'tinyint(1) NOT NULL'
    elif re.search(r'\bboolean\b', def_str, re.IGNORECASE):
        def_str = 'tinyint(1) DEFAULT NULL'

    # 6. Numeric / Float types
    def_str = re.sub(r'numeric\((\d+),(\d+)\)', r'decimal(\1,\2)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bnumeric\b', 'decimal(10,2)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bdouble precision\b', 'double', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\breal\b', 'float', def_str, flags=re.IGNORECASE)

    # 7. JSON / JSONB
    def_str = re.sub(
        r'\b(?:jsonb|json)\b',
        f'longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`{col_name}`))',
        def_str,
        flags=re.IGNORECASE
    )

    # 8. Integers
    def_str = re.sub(r'\bserial\b', 'int(11) AUTO_INCREMENT', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bbigserial\b', 'bigint(20) AUTO_INCREMENT', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\binteger\b', 'int(11)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bsmallint\b', 'smallint(6)', def_str, flags=re.IGNORECASE)
    def_str = re.sub(r'\bbigint\b', 'bigint(20)', def_str, flags=re.IGNORECASE)

    # 9. Clean numeric defaults
    if "DEFAULT '0'" in def_str and "decimal" in def_str:
        def_str = def_str.replace("DEFAULT '0'", "DEFAULT 0.00")
    if "DEFAULT '20'" in def_str and "decimal" in def_str:
        def_str = def_str.replace("DEFAULT '20'", "DEFAULT 20.00")

    # 10. Auto Increment
    if is_auto_inc and 'AUTO_INCREMENT' not in def_str:
        def_str += ' AUTO_INCREMENT'

    # 11. Add DEFAULT NULL if column is nullable without explicit default
    if not any(kw in def_str for kw in ['NOT NULL', 'DEFAULT', 'CHECK', 'AUTO_INCREMENT']):
        def_str += ' DEFAULT NULL'

    return def_str.strip()


def convert_postgres_to_mysql(sql_content: str, source_filename: str = "input.sql") -> str:
    # 1. Parse Tables
    table_pattern = re.compile(r'CREATE TABLE (?:[\w"]+\.)?["`]?(\w+)["`]?\s*\((.*?)\);', re.DOTALL)
    tables = {}
    for match in table_pattern.finditer(sql_content):
        table_name = match.group(1)
        cols_block = match.group(2)
        columns = {}
        for line in cols_block.splitlines():
            line = line.strip()
            if not line or line.startswith('--'):
                continue
            line = line.rstrip(',')
            col_match = re.match(r'^["`]?(\w+)["`]?\s+(.+)$', line)
            if col_match:
                columns[col_match.group(1)] = col_match.group(2)
        tables[table_name] = columns

    # 2. Parse Sequences & nextval
    nextval_pattern = re.compile(
        r'ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ALTER COLUMN ["`]?(\w+)["`]?\s+SET DEFAULT nextval\(',
        re.IGNORECASE
    )
    auto_increments = {}
    for match in nextval_pattern.finditer(sql_content):
        tbl, col = match.group(1), match.group(2)
        auto_increments.setdefault(tbl, {})[col] = True

    # 3. Parse Primary Keys
    pk_pattern = re.compile(
        r'ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? PRIMARY KEY \((.*?)\);',
        re.IGNORECASE
    )
    primary_keys = {}
    for match in pk_pattern.finditer(sql_content):
        tbl, name, cols = match.group(1), match.group(2), match.group(3)
        primary_keys[tbl] = {
            'name': name,
            'columns': [c.strip().replace('"', '').replace('`', '') for c in cols.split(',')]
        }

    # 4. Parse Unique Constraints
    uq_pattern = re.compile(
        r'ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? UNIQUE \((.*?)\);',
        re.IGNORECASE
    )
    unique_keys = {}
    for match in uq_pattern.finditer(sql_content):
        tbl, name, cols = match.group(1), match.group(2), match.group(3)
        unique_keys.setdefault(tbl, []).append({
            'name': name,
            'columns': [c.strip().replace('"', '').replace('`', '') for c in cols.split(',')]
        })

    # 5. Parse Indexes
    idx_pattern = re.compile(
        r'CREATE (?:UNIQUE )?INDEX ["`]?(\w+)["`]? ON (?:[\w"]+\.)?["`]?(\w+)["`]?\s+(?:USING \w+\s*)?\((.*?)\);',
        re.IGNORECASE
    )
    indexes = {}
    for match in idx_pattern.finditer(sql_content):
        name, tbl, cols = match.group(1), match.group(2), match.group(3)
        indexes.setdefault(tbl, []).append({
            'name': name,
            'columns': [c.strip().replace('"', '').replace('`', '') for c in cols.split(',')]
        })

    # 6. Parse Foreign Keys
    fk_pattern = re.compile(
        r'ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? FOREIGN KEY \((.*?)\) REFERENCES (?:[\w"]+\.)?["`]?(\w+)["`]?\s*\((.*?)\)(.*?);',
        re.IGNORECASE | re.DOTALL
    )
    foreign_keys = []
    for match in fk_pattern.finditer(sql_content):
        tbl, name, cols, ref_tbl, ref_cols, actions = match.groups()
        foreign_keys.append({
            'table': tbl,
            'name': name,
            'columns': [c.strip().replace('"', '').replace('`', '') for c in cols.split(',')],
            'foreign_table': ref_tbl,
            'foreign_columns': [c.strip().replace('"', '').replace('`', '') for c in ref_cols.split(',')],
            'actions': ' '.join(actions.split()).strip()
        })

    # Build Output SQL
    out = [
        "-- --------------------------------------------------------",
        "-- MySQL / MariaDB Schema Dump",
        f"-- Converted with PGMY from: {source_filename}",
        "-- --------------------------------------------------------\n",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "SET SQL_MODE = \"NO_AUTO_VALUE_ON_ZERO\";",
        "START TRANSACTION;",
        "SET time_zone = \"+00:00\";\n",
        "/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;",
        "/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;",
        "/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;",
        "/*!40101 SET NAMES utf8mb4 */;\n"
    ]

    for table_name, cols in tables.items():
        out.append("-- --------------------------------------------------------")
        out.append(f"-- Table structure for `{table_name}`")
        out.append("-- --------------------------------------------------------")
        out.append(f"DROP TABLE IF EXISTS `{table_name}`;")
        out.append(f"CREATE TABLE `{table_name}` (")

        elements = []
        for col_name, raw_def in cols.items():
            is_auto = auto_increments.get(table_name, {}).get(col_name, False)
            conv_def = clean_col_def(col_name, raw_def, is_auto)
            elements.append(f"  `{col_name}` {conv_def}")

        # Primary Key
        if table_name in primary_keys:
            pk_cols = ", ".join(f"`{c}`" for c in primary_keys[table_name]['columns'])
            elements.append(f"  PRIMARY KEY ({pk_cols})")

        # Unique Keys
        for uq in unique_keys.get(table_name, []):
            uq_cols = ", ".join(f"`{c}`" for c in uq['columns'])
            elements.append(f"  UNIQUE KEY `{uq['name']}` ({uq_cols})")

        # Indexes
        for idx in indexes.get(table_name, []):
            idx_cols = ", ".join(f"`{c}`" for c in idx['columns'])
            elements.append(f"  KEY `{idx['name']}` ({idx_cols})")

        out.append(",\n".join(elements))
        out.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n")

    # Foreign Keys
    if foreign_keys:
        out.append("-- --------------------------------------------------------")
        out.append("-- Constraints for dumped tables")
        out.append("-- --------------------------------------------------------\n")

        fks_by_table = {}
        for fk in foreign_keys:
            fks_by_table.setdefault(fk['table'], []).append(fk)

        for table_name, fks in fks_by_table.items():
            out.append(f"ALTER TABLE `{table_name}`")
            clauses = []
            for fk in fks:
                local_cols = ", ".join(f"`{c}`" for c in fk['columns'])
                ref_cols = ", ".join(f"`{c}`" for c in fk['foreign_columns'])
                clause = f"  ADD CONSTRAINT `{fk['name']}` FOREIGN KEY ({local_cols}) REFERENCES `{fk['foreign_table']}` ({ref_cols})"
                if fk['actions']:
                    clause += f" {fk['actions']}"
                clauses.append(clause)
            out.append(",\n".join(clauses) + ";\n")

    out.append("SET FOREIGN_KEY_CHECKS = 1;")
    out.append("COMMIT;\n")
    out.append("/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;")
    out.append("/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;")
    out.append("/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;")

    return "\n".join(out)


def main():
    args = sys.argv[1:]

    # Help
    if "-h" in args or "--help" in args:
        print("PGMY - PostgreSQL to MySQL / MariaDB Schema Converter")
        print("\nUsage:")
        print("  py pgmy.py                      # Launch the Desktop GUI")
        print("  py pgmy.py --gui                # Launch the Desktop GUI")
        print("  py pgmy.py <input.sql> [output] # Run in CLI mode")
        sys.exit(0)

    # Launch GUI if no args or --gui / -g flag
    if len(args) == 0 or args[0] in ("--gui", "-g"):
        try:
            from pgmyUI import PgToMysqlGUI
            app = PgToMysqlGUI()
            app.mainloop()
        except ImportError:
            import subprocess
            subprocess.run([sys.executable, str(Path(__file__).parent / "pgmyUI.py")])
        sys.exit(0)

    # CLI Mode
    input_path = Path(args[0])
    if not input_path.exists():
        print(f"Error: File '{input_path}' not found.", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args[1]) if len(args) > 1 else input_path.with_name(f"{input_path.stem}_mysql.sql")

    print(f"Reading '{input_path}'...")
    content = input_path.read_text(encoding='utf-8', errors='ignore')

    converted_sql = convert_postgres_to_mysql(content, input_path.name)
    output_path.write_text(converted_sql, encoding='utf-8')

    print(f"Success! Converted output written to '{output_path}'.")


if __name__ == '__main__':
    main()
