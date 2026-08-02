# 🔧 Garage Management — Odoo 19 + Flask

> Personal training project built to learn Odoo development in depth: from standard module configuration to custom module development, security, automation, PDF reporting, and external API integration.

![Odoo](https://img.shields.io/badge/Odoo-19.0-714B67?style=flat-square&logo=odoo&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-LGPL--3-blue?style=flat-square)

---

## 📋 Overview

**Garage Management** is a complete ERP solution for an auto/moto repair shop, built on **Odoo 19 Community Edition**. It combines standard Odoo apps (CRM, Sales, Inventory, Invoicing) with a fully custom module handling the shop's core business logic, plus an external **Flask** portal that lets customers check their repair status in real time — without needing an Odoo account.

This project was built as a self-directed learning exercise to master:
- Odoo's ORM, views, and module architecture
- Role-based security (record rules & access groups)
- Business process automation (status-triggered emails)
- QWeb PDF reporting
- Odoo's external API (XML-RPC) consumed by a separate web application

---

## ✨ Features

### Standard Odoo apps
- **CRM** — lead & quote tracking
- **Sales** — repair quotes → sales orders
- **Inventory** — spare parts stock management
- **Invoicing** — billing for completed repairs

### Custom module: `garage_management`
- **Vehicle management** (`garage.vehicule`) — brand, model, plate number, mileage, owner (linked to `res.partner`)
- **Repair tracking** (`garage.reparation`) — status workflow (*Diagnostic → In Progress → Done → Invoiced*), assigned mechanic, parts used, labor cost, auto-computed totals
- **Kanban dashboard** — drag-and-drop repairs between statuses
- **Role-based security**
  - *Mechanic*: read-only on vehicles, read/write only on their own assigned repairs (via `ir.rule`)
  - *Manager*: full access
- **Automated email notification** — customer is automatically emailed when their repair status changes to "Done"
- **QWeb PDF report** — printable vehicle handover document (parts, labor cost, total, signature blocks)
- **Automatic invoicing** — when a repair status changes to "Invoiced", a real Odoo customer invoice (`account.move`) is generated automatically with parts and labor as line items, directly linked to the repair record

### Customer portal (Flask)
- Standalone Flask app that queries Odoo via **XML-RPC**
- Customers enter their license plate → get real-time repair status
- No Odoo account required — demonstrates integrating Odoo as a headless backend

---

## 🏗️ Architecture

```
┌─────────────────────┐         XML-RPC          ┌──────────────────────┐
│   Flask Portal       │ ───────────────────────▶ │   Odoo 19 (Docker)    │
│   (customer-facing)  │ ◀─────────────────────── │   garage_management   │
│   localhost:5000      │                          │   localhost:8069      │
└─────────────────────┘                           └───────────┬──────────┘
                                                                │
                                                        ┌───────▼───────┐
                                                        │  PostgreSQL 16 │
                                                        │  (Docker)      │
                                                        └────────────────┘
```

---

## 🛠️ Tech Stack

| Layer            | Technology                                  |
|-------------------|----------------------------------------------|
| ERP backend       | Odoo 19 Community Edition                    |
| Database          | PostgreSQL 16                                |
| Custom module     | Python (Odoo ORM), XML (views/QWeb)          |
| Customer portal   | Flask, XML-RPC (`xmlrpc.client`)             |
| Infrastructure    | Docker & Docker Compose                       |

---

## 📸 Screenshots

| Kanban board | Repair form |
|---|---|
| ![kanban](docs/screenshots/kanban.png) | ![form](docs/screenshots/form.png) |

| PDF report | Customer portal |
|---|---|
| ![pdf](docs/screenshots/pdf.png) | ![portal](docs/screenshots/portal.png) |

---
### Bonus

| Vehicle list | Automated email trigger |
|---|---|
| ![vehicules](docs/screenshots/vehicules.png) | ![email](docs/screenshots/email_automation.png) |

**Module correctly installed in Odoo:**

![module installed](docs/screenshots/module_installed.png)

**Auto-generated customer invoice from a repair:**

![invoice](docs/screenshots/invoice.png)

---

## 🚀 Installation

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Python 3.10+ (for the Flask portal)

### 1. Clone the repository

```bash
git clone https://github.com/Houssam265/garage-management-odoo.git
cd garage-management-odoo
```

### 2. Start Odoo + PostgreSQL

```bash
docker compose up -d
```

Wait ~30 seconds, then go to [http://localhost:8069](http://localhost:8069) and create a database (e.g. `garage_dev`).

### 3. Install the module

- Enable **Developer Mode** (Settings → General Settings → bottom of page)
- Go to **Apps** → **Update Apps List**
- Search for **"Garage Management"** → **Activate**

### 4. Run the Flask customer portal

```bash
cd flask-portal
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install flask
python app.py
```

Go to [http://localhost:5000](http://localhost:5000) and search a repair by license plate.

> ⚠️ Update the Odoo credentials (`ODOO_USER`, `ODOO_PASSWORD`) at the top of `flask-portal/app.py` before running.

---

## 📁 Project Structure

```
garage-management/
├── custom-addons/
│   └── garage_management/
│       ├── models/              # garage.vehicule, garage.reparation
│       ├── views/                # list, form, kanban, menus
│       ├── security/             # access rights & record rules
│       ├── data/                 # email template
│       ├── reports/              # QWeb PDF report
│       ├── __manifest__.py
│       └── __init__.py
├── flask-portal/
│   ├── app.py
│   └── templates/
│       └── index.html
├── docker-compose.yml
└── README.md
```

---

## 🎯 What I Learned

- Structuring and packaging a full Odoo module from scratch (manifest, models, views, security, data, reports)
- Odoo 19-specific changes (e.g. `res.groups.privilege` replacing `category_id`, QWeb `t-out` syntax replacing Jinja `{{ }}` in email bodies)
- Implementing row-level security with `ir.rule` domains
- Triggering business logic (`write()` override) on state transitions
- Designing a QWeb PDF report with computed monetary fields
- Exposing/consuming Odoo data externally via XML-RPC from a separate Flask application
- Running a full Odoo + PostgreSQL stack with Docker Compose

---

## 👤 Author

**Houssam Hariss**
Computer Engineering student (Génie Informatique) — final year in 2026/2027
[LinkedIn](https://www.linkedin.com/in/harisshoussam/) · [GitHub](https://github.com/Houssam265)

---

## 📄 License

This project is licensed under LGPL-3, consistent with Odoo Community Edition's licensing.
