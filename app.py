from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = Path(os.environ.get("INVENTORY_DB_PATH", DATA_DIR / "inventory.db"))


def create_app() -> Flask:
    app = Flask(__name__)
    
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    init_db()

    @app.get("/")
    def index():
        query = request.args.get("q", "").strip()
        items = get_items(query)
        total_items, total_stock = get_inventory_totals()
        return render_template(
            "index.html",
            items=items,
            query=query,
            total_items=total_items,
            total_stock=total_stock,
        )

    @app.post("/items")
    def add_item():
        name = request.form.get("name", "").strip()
        sku = request.form.get("sku", "").strip()
        category = request.form.get("category", "").strip()
        stock = request.form.get("stock", "0").strip()

        if not name or not sku:
            flash("Nombre y SKU son obligatorios.", "error")
            return redirect(url_for("index"))

        try:
            stock_value = max(0, int(stock))
        except ValueError:
            flash("El stock debe ser un numero entero.", "error")
            return redirect(url_for("index"))

        try:
            with get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO items (name, sku, category, stock)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, sku, category, stock_value),
                )
                conn.commit()
        except sqlite3.IntegrityError:
            flash("El SKU ya existe. Usa un identificador unico.", "error")
            return redirect(url_for("index"))

        flash(f"Producto {name} agregado.", "success")
        return redirect(url_for("index"))

    @app.post("/items/<int:item_id>/adjust")
    def adjust_stock(item_id: int):
        delta = request.form.get("delta", "0").strip()
        try:
            delta_value = int(delta)
        except ValueError:
            flash("El ajuste debe ser numerico.", "error")
            return redirect(url_for("index"))

        with get_connection() as conn:
            conn.execute(
                "UPDATE items SET stock = MAX(stock + ?, 0) WHERE id = ?",
                (delta_value, item_id),
            )
            conn.commit()

        flash("Stock actualizado.", "success")
        return redirect(url_for("index"))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/search")
    def search_demo():
        """
        Ruta intencionalmente insegura para la demo DAST.
        La respuesta refleja el texto recibido sin neutralizarlo para que ZAP
        pueda detectar el problema durante el escaneo dinamico.
        """
        term = request.args.get("term", "")
        return render_template("search.html", term=term)

    return app


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sku TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL DEFAULT '',
                stock INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        
        row = conn.execute("SELECT COUNT(*) AS count FROM items").fetchone()
        if row["count"] == 0:
            conn.executemany(
                """
                INSERT INTO items (name, sku, category, stock)
                VALUES (?, ?, ?, ?)
                """,
                [
                    ("Teclado mecanico", "SKU-001", "Perifericos", 14),
                    ("Mouse inalambrico", "SKU-002", "Perifericos", 28),
                    ("Monitor 24 pulgadas", "SKU-003", "Pantallas", 9),
                ],
            )
        conn.commit()


def get_items(query: str) -> list[sqlite3.Row]:
    with get_connection() as conn:
        if query:
            return conn.execute(
                """
                SELECT id, name, sku, category, stock, created_at
                FROM items
                WHERE name LIKE ? OR sku LIKE ? OR category LIKE ?
                ORDER BY id DESC
                """,
                (f"%{query}%", f"%{query}%", f"%{query}%"),
            ).fetchall()

        return conn.execute(
            """
            SELECT id, name, sku, category, stock, created_at
            FROM items
            ORDER BY id DESC
            """
        ).fetchall()


def get_inventory_totals() -> tuple[int, int]:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS total_items, COALESCE(SUM(stock), 0) AS total_stock
            FROM items
            """
        ).fetchone()
        return row["total_items"], row["total_stock"]


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
