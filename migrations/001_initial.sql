-- Copyright © Devin B. Royal. All Rights Reserved.
-- Subscription Tracking Platform Initial Migration
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, color TEXT DEFAULT '#3b82d4');
CREATE TABLE IF NOT EXISTS subscriptions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER REFERENCES users(id), name TEXT NOT NULL, vendor TEXT, amount NUMERIC(10,2) NOT NULL, billing_cycle TEXT DEFAULT 'monthly', category_id INTEGER REFERENCES categories(id), renewal_date DATE, status TEXT DEFAULT 'active', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY AUTOINCREMENT, subscription_id INTEGER REFERENCES subscriptions(id), amount NUMERIC(10,2) NOT NULL, paid_date DATE);
CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, subscription_id INTEGER REFERENCES subscriptions(id), remind_days_before INTEGER DEFAULT 7, is_enabled BOOLEAN DEFAULT 1);
-- Copyright © Devin B. Royal. All Rights Reserved.
