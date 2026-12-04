-- Skema SQL FuzzyHouse (SQLite)
CREATE TABLE IF NOT EXISTS houses (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  address TEXT NOT NULL,
  bedrooms INTEGER NOT NULL,
  building_area REAL NOT NULL,
  land_area REAL NOT NULL,
  actual_price REAL,
  source TEXT DEFAULT 'Input pengguna',
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS predictions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  house_id INTEGER,
  predicted_price REAL NOT NULL,
  active_rules INTEGER NOT NULL,
  total_alpha REAL NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(house_id) REFERENCES houses(id) ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS fuzzy_rules (
  rule_code TEXT PRIMARY KEY,
  bedrooms_label TEXT NOT NULL,
  building_label TEXT NOT NULL,
  land_label TEXT NOT NULL,
  price_label TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS membership_parameters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  variable_name TEXT NOT NULL,
  label_name TEXT NOT NULL,
  curve_type TEXT NOT NULL,
  parameters TEXT NOT NULL,
  source_note TEXT
);
