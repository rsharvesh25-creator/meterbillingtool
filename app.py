
from flask import Flask, request, render_template_string
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# Fixed hourly billing rate
HOURLY_RATE = 50.0

# Database location
DATABASE = os.path.join(
    os.environ.get("HOME", os.getcwd()),
    "metered_billing.db"
)

def create_table():
    conn = sqlite3.connect(DATABASE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS usage_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            hours REAL NOT NULL,
            rate REAL NOT NULL,
            amount REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_records():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    records = conn.execute(
        "SELECT * FROM usage_records ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return records


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""

    if request.method == "POST":
        customer = request.form.get("customer", "").strip()

        try:
            hours = float(request.form.get("hours", 0))

            if not customer:
                message = "Please enter a customer or service name."
            elif hours <= 0 or hours != hours or hours == float("inf"):
                message = "Please enter valid usage hours."
            else:
                amount = hours * HOURLY_RATE
                created_at = datetime.now().strftime(
                    "%d-%m-%Y %H:%M:%S"
                )

                conn = sqlite3.connect(DATABASE)
                conn.execute("""
                    INSERT INTO usage_records
                    (customer, hours, rate, amount, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (customer, hours, HOURLY_RATE,
                      amount, created_at))
                conn.commit()
                conn.close()

                message = (
                    f"Usage recorded successfully! "
                    f"Total bill: Rs. {amount:.2f}"
                )

        except ValueError:
            message = "Please enter a valid number of hours."

    records = get_records()
    total_bill = sum(record["amount"] for record in records)
    total_hours = sum(record["hours"] for record in records)

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Metered Billing Tool</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #eef2f7;
                margin: 0;
                padding: 25px;
            }
            .container {
                max-width: 850px;
                margin: auto;
                background: white;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 3px 12px #ccc;
            }
            h1, h2 {
                color: #174a7e;
                text-align: center;
            }
            input, button {
                width: 100%;
                padding: 12px;
                margin: 8px 0;
                box-sizing: border-box;
                border-radius: 6px;
            }
            input {
                border: 1px solid #aaa;
            }
            button {
                background: #1769aa;
                color: white;
                border: none;
                cursor: pointer;
                font-size: 16px;
            }
            button:hover {
                background: #104b7c;
            }
            .message {
                background: #e4f5e9;
                padding: 12px;
                border-radius: 6px;
                margin: 15px 0;
            }
            .summary {
                display: flex;
                justify-content: space-around;
                flex-wrap: wrap;
                background: #eaf3fc;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 15px;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 10px;
                text-align: center;
            }
            th {
                background: #1769aa;
                color: white;
            }
            @media(max-width: 600px) {
                body { padding: 8px; }
                .container { padding: 12px; }
                table { font-size: 12px; }
            }
        </style>
    </head>
    <body>
    <div class="container">
        <h1>Metered Billing Tool</h1>
        <p style="text-align:center">
            Python Usage Logger and Hourly Billing System
        </p>

        <h2>Record Service Usage</h2>

        <p><b>Fixed Hourly Rate:</b>
           Rs. {{ rate }} per hour</p>

        <form method="POST">
            <label>Customer / Service Name</label>
            <input type="text" name="customer"
                   placeholder="Enter customer or service name"
                   required>

            <label>Usage Hours</label>
            <input type="number" name="hours"
                   min="0.01" step="0.01"
                   placeholder="Enter hours used" required>

            <button type="submit">Calculate and Record Bill</button>
        </form>

        {% if message %}
            <div class="message">{{ message }}</div>
        {% endif %}

        <div class="summary">
            <div>
                <b>Total Usage</b>
                <h2>{{ "%.2f"|format(total_hours) }} hrs</h2>
            </div>
            <div>
                <b>Total Revenue</b>
                <h2>Rs. {{ "%.2f"|format(total_bill) }}</h2>
            </div>
        </div>

        <h2>Usage and Billing Report</h2>

        <table>
            <tr>
                <th>ID</th>
                <th>Customer / Service</th>
                <th>Hours</th>
                <th>Rate</th>
                <th>Bill</th>
                <th>Date</th>
            </tr>

            {% for record in records %}
            <tr>
                <td>{{ record.id }}</td>
                <td>{{ record.customer }}</td>
                <td>{{ "%.2f"|format(record.hours) }}</td>
                <td>Rs. {{ "%.2f"|format(record.rate) }}</td>
                <td>Rs. {{ "%.2f"|format(record.amount) }}</td>
                <td>{{ record.created_at }}</td>
            </tr>
            {% endfor %}
        </table>

        {% if not records %}
            <p style="text-align:center">
                No usage records available yet.
            </p>
        {% endif %}

        <p style="text-align:center;color:gray">
            Metered Billing Tool | Measured Service
        </p>
    </div>
    </body>
    </html>
    """, records=records, total_bill=total_bill,
         total_hours=total_hours, rate=HOURLY_RATE,
         message=message)


create_table()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
