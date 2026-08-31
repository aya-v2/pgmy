// -------------------------------------------------------------
// PGMY - Core Conversion Engine: PostgreSQL DDL -> MySQL / MariaDB DDL
// -------------------------------------------------------------
function convertPgToMysql(sql, sourceFilename = 'input.sql') {
  const tableRegex = /CREATE TABLE (?:[\w"]+\.)?["`]?(\w+)["`]?\s*\((.*?)\);/gs;
  let tables = {};
  let match;

  while ((match = tableRegex.exec(sql)) !== null) {
    const tableName = match[1];
    const colsBlock = match[2];
    let columns = {};

    colsBlock.split('\n').forEach(line => {
      line = line.trim().replace(/,$/, '');
      if (!line || line.startsWith('--')) return;
      const colMatch = line.match(/^["`]?(\w+)["`]?\s+(.+)$/);
      if (colMatch) {
        columns[colMatch[1]] = colMatch[2];
      }
    });
    tables[tableName] = columns;
  }

  // Parse Sequences (AUTO_INCREMENT)
  const nextvalRegex = /ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ALTER COLUMN ["`]?(\w+)["`]?\s+SET DEFAULT nextval\(/gi;
  let autoIncs = {};
  while ((match = nextvalRegex.exec(sql)) !== null) {
    if (!autoIncs[match[1]]) autoIncs[match[1]] = {};
    autoIncs[match[1]][match[2]] = true;
  }

  // Parse Primary Keys
  const pkRegex = /ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? PRIMARY KEY \((.*?)\);/gi;
  let primaryKeys = {};
  while ((match = pkRegex.exec(sql)) !== null) {
    primaryKeys[match[1]] = match[3].split(',').map(c => c.trim().replace(/["`]/g, ''));
  }

  // Parse Unique Keys
  const uqRegex = /ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? UNIQUE \((.*?)\);/gi;
  let uniqueKeys = {};
  while ((match = uqRegex.exec(sql)) !== null) {
    if (!uniqueKeys[match[1]]) uniqueKeys[match[1]] = [];
    uniqueKeys[match[1]].push({
      name: match[2],
      columns: match[3].split(',').map(c => c.trim().replace(/["`]/g, ''))
    });
  }

  // Parse Indexes
  const idxRegex = /CREATE (?:UNIQUE )?INDEX ["`]?(\w+)["`]? ON (?:[\w"]+\.)?["`]?(\w+)["`]?\s+(?:USING \w+\s*)?\((.*?)\);/gi;
  let indexes = {};
  while ((match = idxRegex.exec(sql)) !== null) {
    if (!indexes[match[2]]) indexes[match[2]] = [];
    indexes[match[2]].push({
      name: match[1],
      columns: match[3].split(',').map(c => c.trim().replace(/["`]/g, ''))
    });
  }

  // Parse Foreign Keys
  const fkRegex = /ALTER TABLE ONLY (?:[\w"]+\.)?["`]?(\w+)["`]?\s+ADD CONSTRAINT ["`]?(\w+)["`]? FOREIGN KEY \((.*?)\) REFERENCES (?:[\w"]+\.)?["`]?(\w+)["`]?\s*\((.*?)\)(.*?);/gsi;
  let foreignKeys = [];
  while ((match = fkRegex.exec(sql)) !== null) {
    foreignKeys.push({
      table: match[1],
      name: match[2],
      columns: match[3].split(',').map(c => c.trim().replace(/["`]/g, '')),
      foreign_table: match[4],
      foreign_columns: match[5].split(',').map(c => c.trim().replace(/["`]/g, '')),
      actions: match[6].replace(/\s+/g, ' ').trim()
    });
  }

  function cleanColDef(colName, def, isAuto) {
    def = def.replace(/::[a-zA-Z0-9_\s\(\)]+/g, '');
    def = def.replace(/\buuid\b/gi, 'char(36)');
    def = def.replace(/DEFAULT\s+(?:gen_random_uuid\(\)|uuid_generate_v4\(\))/gi, '');
    def = def.replace(/character varying\((\d+)\)/gi, 'varchar($1)');
    def = def.replace(/character varying/gi, 'varchar(255)');
    def = def.replace(/\bcharacter\((\d+)\)/gi, 'char($1)');

    if (/timestamp(?:\(\d+\))?\s+without time zone\s+DEFAULT\s+CURRENT_TIMESTAMP\s+NOT NULL/i.test(def)) {
      def = 'timestamp NOT NULL DEFAULT current_timestamp()';
    } else if (/timestamp(?:\(\d+\))?\s+without time zone\s+NOT NULL/i.test(def)) {
      def = 'timestamp NOT NULL';
    } else if (/timestamp(?:\(\d+\))?\s+without time zone/i.test(def)) {
      def = 'timestamp NULL DEFAULT NULL';
    }

    if (/boolean\s+DEFAULT\s+false\s+NOT NULL/i.test(def)) {
      def = 'tinyint(1) NOT NULL DEFAULT 0';
    } else if (/boolean\s+DEFAULT\s+true\s+NOT NULL/i.test(def)) {
      def = 'tinyint(1) NOT NULL DEFAULT 1';
    } else if (/boolean\s+NOT NULL/i.test(def)) {
      def = 'tinyint(1) NOT NULL';
    } else if (/\bboolean\b/i.test(def)) {
      def = 'tinyint(1) DEFAULT NULL';
    }

    def = def.replace(/numeric\((\d+),(\d+)\)/gi, 'decimal($1,$2)');
    def = def.replace(/\bnumeric\b/gi, 'decimal(10,2)');
    def = def.replace(/\b(?:jsonb|json)\b/gi, `longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(\`${colName}\`))`);
    def = def.replace(/\bserial\b/gi, 'int(11) AUTO_INCREMENT');
    def = def.replace(/\bbigserial\b/gi, 'bigint(20) AUTO_INCREMENT');
    def = def.replace(/\binteger\b/gi, 'int(11)');
    def = def.replace(/\bsmallint\b/gi, 'smallint(6)');
    def = def.replace(/\bbigint\b/gi, 'bigint(20)');
    def = def.replace(/\bdouble precision\b/gi, 'double');
    def = def.replace(/\breal\b/gi, 'float');

    if (def.includes("DEFAULT '0'") && def.includes('decimal')) def = def.replace("DEFAULT '0'", 'DEFAULT 0.00');
    if (def.includes("DEFAULT '20'") && def.includes('decimal')) def = def.replace("DEFAULT '20'", 'DEFAULT 20.00');

    if (isAuto && !def.includes('AUTO_INCREMENT')) def += ' AUTO_INCREMENT';
    if (!/NOT NULL|DEFAULT|CHECK|AUTO_INCREMENT/i.test(def)) def += ' DEFAULT NULL';

    return def.trim();
  }

  let tableCount = Object.keys(tables).length;
  let out = [
    '--',
    '-- MySQL / MariaDB Schema Dump',
    `-- Converted with PGMY from: ${sourceFilename}`,
    '--',
    '',
    'SET FOREIGN_KEY_CHECKS = 0;',
    'SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";',
    'START TRANSACTION;',
    'SET time_zone = "+00:00";',
    '',
    '/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;',
    '/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;',
    '/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;',
    '/*!40101 SET NAMES utf8mb4 */;',
    ''
  ];

  for (const [tbl, cols] of Object.entries(tables)) {
    out.push(`-- --------------------------------------------------------`);
    out.push(`-- Table structure for \`${tbl}\``);
    out.push(`-- --------------------------------------------------------`);
    out.push(`DROP TABLE IF EXISTS \`${tbl}\`;`);
    out.push(`CREATE TABLE \`${tbl}\` (`);

    let elements = [];
    for (const [colName, rawDef] of Object.entries(cols)) {
      const isAuto = autoIncs[tbl] && autoIncs[tbl][colName];
      elements.push(`  \`${colName}\` ${cleanColDef(colName, rawDef, isAuto)}`);
    }

    if (primaryKeys[tbl]) {
      elements.push(`  PRIMARY KEY (${primaryKeys[tbl].map(c => `\`${c}\``).join(', ')})`);
    }

    if (uniqueKeys[tbl]) {
      uniqueKeys[tbl].forEach(uk => {
        elements.push(`  UNIQUE KEY \`${uk.name}\` (${uk.columns.map(c => `\`${c}\``).join(', ')})`);
      });
    }

    if (indexes[tbl]) {
      indexes[tbl].forEach(idx => {
        elements.push(`  KEY \`${idx.name}\` (${idx.columns.map(c => `\`${c}\``).join(', ')})`);
      });
    }

    out.push(elements.join(',\n'));
    out.push(`) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n`);
  }

  if (foreignKeys.length > 0) {
    out.push(`-- --------------------------------------------------------`);
    out.push(`-- Constraints for dumped tables`);
    out.push(`-- --------------------------------------------------------\n`);

    let fksByTable = {};
    foreignKeys.forEach(fk => {
      if (!fksByTable[fk.table]) fksByTable[fk.table] = [];
      fksByTable[fk.table].push(fk);
    });

    for (const [tbl, fks] of Object.entries(fksByTable)) {
      out.push(`ALTER TABLE \`${tbl}\``);
      let clauses = fks.map(fk => {
        let cl = `  ADD CONSTRAINT \`${fk.name}\` FOREIGN KEY (${fk.columns.map(c => `\`${c}\``).join(', ')}) REFERENCES \`${fk.foreign_table}\` (${fk.foreign_columns.map(c => `\`${c}\``).join(', ')})`;
        if (fk.actions) cl += ` ${fk.actions}`;
        return cl;
      });
      out.push(clauses.join(',\n') + ';\n');
    }
  }

  out.push('SET FOREIGN_KEY_CHECKS = 1;');
  out.push('COMMIT;\n');
  out.push('/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;');
  out.push('/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;');
  out.push('/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;');

  return {
    sql: out.join('\n'),
    tableCount: tableCount
  };
}

// -------------------------------------------------------------
// Sample PostgreSQL Schema
// -------------------------------------------------------------
const SAMPLE_PG_SCHEMA = `-- PostgreSQL Schema Sample Dump
CREATE TABLE public.users (
    id integer NOT NULL,
    guid uuid DEFAULT gen_random_uuid() NOT NULL,
    username character varying(150) NOT NULL,
    email character varying(255) NOT NULL,
    bio text,
    metadata jsonb,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp(0) without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE public.orders (
    id integer NOT NULL,
    user_id integer NOT NULL,
    total_amount numeric(10,2) DEFAULT '0'::numeric NOT NULL,
    discount_pct numeric(4,2) DEFAULT '0.00'::numeric,
    status character varying(50) DEFAULT 'pending'::character varying NOT NULL,
    created_at timestamp(0) without time zone
);

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);
ALTER TABLE ONLY public.orders ALTER COLUMN id SET DEFAULT nextval('public.orders_id_seq'::regclass);

ALTER TABLE ONLY public.users ADD CONSTRAINT users_pkey PRIMARY KEY (id);
ALTER TABLE ONLY public.users ADD CONSTRAINT users_guid_unique UNIQUE (guid);
ALTER TABLE ONLY public.users ADD CONSTRAINT users_email_key UNIQUE (email);

ALTER TABLE ONLY public.orders ADD CONSTRAINT orders_pkey PRIMARY KEY (id);

CREATE INDEX idx_users_username ON public.users USING btree (username);
CREATE INDEX idx_orders_user ON public.orders USING btree (user_id);

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;
`;

// -------------------------------------------------------------
// UI Interaction & State Management
// -------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  const inputArea = document.getElementById('inputText');
  const outputArea = document.getElementById('outputText');
  const convertBtn = document.getElementById('convertBtn');
  const copyBtn = document.getElementById('copyBtn');
  const downloadBtn = document.getElementById('downloadBtn');
  const fileInput = document.getElementById('fileInput');
  const sampleBtn = document.getElementById('sampleBtn');
  const clearInputBtn = document.getElementById('clearInputBtn');
  const clearOutputBtn = document.getElementById('clearOutputBtn');
  const inputPanel = document.getElementById('inputPanel');
  const themeToggle = document.getElementById('themeToggle');
  const themeIconSun = document.getElementById('themeIconSun');
  const themeIconMoon = document.getElementById('themeIconMoon');

  const inputLines = document.getElementById('inputLines');
  const inputChars = document.getElementById('inputChars');
  const outputTables = document.getElementById('outputTables');
  const outputLines = document.getElementById('outputLines');
  const outputChars = document.getElementById('outputChars');

  function updateInputStats() {
    const val = inputArea.value;
    const lines = val ? val.split('\n').length : 0;
    inputLines.textContent = `${lines} ${lines === 1 ? 'line' : 'lines'}`;
    inputChars.textContent = `${val.length} chars`;
  }

  function updateOutputStats(tables = 0) {
    const val = outputArea.value;
    const lines = val ? val.split('\n').length : 0;
    outputTables.textContent = `${tables} ${tables === 1 ? 'table' : 'tables'}`;
    outputLines.textContent = `${lines} ${lines === 1 ? 'line' : 'lines'}`;
    outputChars.textContent = `${val.length} chars`;
  }

  function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    const iconSvg = type === 'success'
      ? '<svg viewBox="0 0 24 24"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>'
      : '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>';

    toast.innerHTML = `${iconSvg}<span>${message}</span>`;
    container.appendChild(toast);

    requestAnimationFrame(() => {
      toast.classList.add('show');
    });

    setTimeout(() => {
      toast.classList.remove('show');
      setTimeout(() => toast.remove(), 250);
    }, 3000);
  }

  function handleConvert() {
    const input = inputArea.value.trim();
    if (!input) {
      showToast('Please enter or upload a PostgreSQL schema first.', 'info');
      inputArea.focus();
      return;
    }

    try {
      const result = convertPgToMysql(input);
      outputArea.value = result.sql;
      updateOutputStats(result.tableCount);
      showToast(`Successfully converted ${result.tableCount} ${result.tableCount === 1 ? 'table' : 'tables'}!`, 'success');
    } catch (err) {
      showToast('Conversion failed. Please check your SQL syntax.', 'info');
      console.error(err);
    }
  }

  convertBtn.addEventListener('click', handleConvert);
  inputArea.addEventListener('input', updateInputStats);

  // Keyboard Shortcut (Ctrl+Enter / Cmd+Enter)
  window.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      handleConvert();
    }
  });

  sampleBtn.addEventListener('click', () => {
    inputArea.value = SAMPLE_PG_SCHEMA;
    updateInputStats();
    handleConvert();
    showToast('Loaded sample PostgreSQL schema.', 'info');
  });

  clearInputBtn.addEventListener('click', () => {
    inputArea.value = '';
    updateInputStats();
  });

  clearOutputBtn.addEventListener('click', () => {
    outputArea.value = '';
    updateOutputStats(0);
  });

  copyBtn.addEventListener('click', async () => {
    if (!outputArea.value) {
      showToast('Nothing to copy. Convert a schema first.', 'info');
      return;
    }
    try {
      await navigator.clipboard.writeText(outputArea.value);
      showToast('MySQL schema copied to clipboard!', 'success');
    } catch (err) {
      outputArea.select();
      document.execCommand('copy');
      showToast('MySQL schema copied to clipboard!', 'success');
    }
  });

  downloadBtn.addEventListener('click', () => {
    if (!outputArea.value) {
      showToast('Nothing to download. Convert a schema first.', 'info');
      return;
    }
    const blob = new Blob([outputArea.value], { type: 'text/sql;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'pgmy_schema_mysql.sql';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(a.href);
    showToast('Downloaded pgmy_schema_mysql.sql', 'success');
  });

  fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (event) => {
      inputArea.value = event.target.result;
      updateInputStats();
      handleConvert();
      showToast(`Loaded ${file.name}`, 'info');
    };
    reader.readAsText(file);
    fileInput.value = '';
  });

  // Drag & Drop
  ['dragenter', 'dragover'].forEach(eventName => {
    inputPanel.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      inputPanel.classList.add('drag-over');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    inputPanel.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      inputPanel.classList.remove('drag-over');
    });
  });

  inputPanel.addEventListener('drop', (e) => {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      const reader = new FileReader();
      reader.onload = (event) => {
        inputArea.value = event.target.result;
        updateInputStats();
        handleConvert();
        showToast(`Loaded ${file.name}`, 'info');
      };
      reader.readAsText(file);
    }
  });

  // Theme Toggle (Default is Light)
  function setTheme(theme) {
    if (theme === 'dark') {
      document.documentElement.setAttribute('data-theme', 'dark');
      themeIconSun.style.display = 'block';
      themeIconMoon.style.display = 'none';
      localStorage.setItem('pgmy_theme', 'dark');
    } else {
      document.documentElement.removeAttribute('data-theme');
      themeIconSun.style.display = 'none';
      themeIconMoon.style.display = 'block';
      localStorage.setItem('pgmy_theme', 'light');
    }
  }

  const savedTheme = localStorage.getItem('pgmy_theme') || 'light';
  setTheme(savedTheme);

  themeToggle.addEventListener('click', () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    setTheme(isDark ? 'light' : 'dark');
  });

  // Initial stats
  updateInputStats();
  updateOutputStats(0);
});
