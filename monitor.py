#!/usr/bin/env python3
"""
Trading Platform Monitor
- Consulta precios vía yfinance
- Guarda precios en SQLite
- Genera logs
- Envía alertas si precio fuera de rango
"""

import os
import time
import sqlite3
import logging
import argparse
from datetime import datetime
import yfinance as yf
import pandas as pd
import schedule

# ---------------- CONFIGURACIÓN ----------------
DB_PATH = "database.db"
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "monitor.log")

TICKERS = ["EURUSD=X", "AAPL", "BTC-USD"]

THRESHOLDS = {
    "EURUSD=X": {"min": 0.90, "max": 1.20},
    "AAPL": {"min": 120, "max": 180},
    "BTC-USD": {"min": 20000, "max": 40000},
}
# --------------------------------------------------

# Configuración del logger
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8"),
        logging.StreamHandler()
    ],
)

def init_db(path=DB_PATH):
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        price REAL NOT NULL,
        timestamp TEXT NOT NULL
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        price REAL NOT NULL,
        ts TEXT NOT NULL,
        message TEXT
    )
    """)
    conn.commit()
    return conn

def fetch_price(ticker):
    try:
        df = yf.download(tickers=ticker, period="1d", interval="1m", progress=False, threads=False, auto_adjust=True)
        if isinstance(df, pd.DataFrame) and not df.empty and "Close" in df.columns:
            return float(df["Close"].dropna().iloc[-1])
    except Exception as e:
        logging.error(f"Error fetching {ticker}: {e}")
    return None

def save_price(conn, ticker, price):
    ts = datetime.utcnow().isoformat()
    cur = conn.cursor()
    cur.execute("INSERT INTO prices (ticker, price, timestamp) VALUES (?, ?, ?)", (ticker, price, ts))
    conn.commit()

def save_alert(conn, ticker, price, msg):
    ts = datetime.utcnow().isoformat()
    cur = conn.cursor()
    cur.execute("INSERT INTO alerts (ticker, price, ts, message) VALUES (?, ?, ?, ?)", (ticker, price, ts, msg))
    conn.commit()

def check_threshold(ticker, price):
    cfg = THRESHOLDS.get(ticker)
    if not cfg:
        return None
    lo = cfg.get("min")
    hi = cfg.get("max")
    if lo is not None and price < lo:
        return f"PRICE BELOW MIN {price} < {lo}"
    if hi is not None and price > hi:
        return f"PRICE ABOVE MAX {price} > {hi}"
    return None

def monitor_once(conn):
    logging.info("Running one monitoring cycle...")
    for ticker in TICKERS:
        price = fetch_price(ticker)
        if price is None:
            logging.warning(f"{ticker}: Could not fetch price.")
            continue
        logging.info(f"{ticker}: {price}")
        save_price(conn, ticker, price)
        alert_msg = check_threshold(ticker, price)
        if alert_msg:
            logging.warning(f"ALERT {ticker}: {alert_msg}")
            save_alert(conn, ticker, price, alert_msg)

def run_loop(conn, interval_seconds=60):
    schedule.clear()
    schedule.every(interval_seconds).seconds.do(lambda: monitor_once(conn))
    logging.info(f"Starting loop: running every {interval_seconds} seconds. Logs -> {LOG_FILE}")
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Stopped by user (KeyboardInterrupt).")

def main():
    parser = argparse.ArgumentParser(description="Trading Platform Monitor")
    parser.add_argument("--once", action="store_true", help="Run one monitoring iteration and exit")
    parser.add_argument("--loop", action="store_true", help="Run continuously (scheduled)")
    parser.add_argument("--interval", type=int, default=60, help="Interval in seconds for --loop")
    args = parser.parse_args()

    conn = init_db()

    if args.once:
        monitor_once(conn)
    elif args.loop:
        run_loop(conn, args.interval)
    else:
        monitor_once(conn)

if __name__ == "__main__":
    print("Monitor iniciado")
    main()
