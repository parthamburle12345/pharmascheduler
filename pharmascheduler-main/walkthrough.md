# Pharmascheduler — Complete Project Documentation

## 1. Why This Project?

Pharmaceutical manufacturing involves **complex production processes** — each product requires a precise mix of many raw ingredients, processed through multiple machines in a specific sequence. In a typical pharma factory:

- There are **dozens of raw ingredients** (APIs, excipients, binders, coatings, etc.)
- **2–3 machines run simultaneously** to produce a single product (e.g., one for mixing, one for granulation, one for coating)
- Each product goes through **multiple manufacturing phases** (Phase 1, Phase 2), each requiring different ingredient quantities and machine setups
- Production planning is done **manually** using spreadsheets or paper-based systems

This manual approach leads to serious problems:

- **Human errors** in calculating how much of each raw ingredient is needed across multiple products and orders
- **Machine scheduling conflicts** — without a systematic plan, machines sit idle or get double-booked
- **Ingredient shortages** discovered too late — because no one calculated the total material requirement before starting production
- **Difficult to scale** — as the number of products and orders grows, manual planning becomes unmanageable

**This project was built to eliminate these human errors and automate the production planning process.**

---

## 2. Problem Statement

> In a pharmaceutical factory with many raw ingredients and limited machines (2–3 running at a time per product), production planning is done manually — leading to calculation errors, inefficient scheduling, and material shortages. **How do we automate this process?**

### Key Challenges:
1. **Many Ingredients** — Each product requires multiple raw ingredients in exact quantities. Manually calculating totals across dozens of orders is error-prone.
2. **Multi-Phase Production** — Products go through Phase 1 (e.g., mixing/granulation) and Phase 2 (e.g., coating/packaging), each with different ingredient needs.
3. **Limited Machines** — With only 2–3 machines running at a time, production must be sequenced carefully to avoid conflicts.
4. **No Automated Calculation** — Factory managers currently compute ingredient requirements by hand, leading to mistakes and delays.

### Our Solution:
**Pharmascheduler** — a web application that automates the entire workflow:

1. **Upload** master data (products, ingredients, compositions) via CSV/XLSX files
2. **Upload** production orders
3. **Generate** a production schedule with one click
4. **Automatically calculate** total raw material requirements across all orders

This replaces error-prone manual calculations with automated, accurate material planning — ensuring the factory knows exactly what ingredients are needed before production begins.

---

## 3. Project Overview

**Pharmascheduler** is a Django-based web application for scheduling the production of pharmaceutical products in a factory. It allows users to:

1. Upload master data (products, ingredients, compositions)
2. Upload production orders
3. Generate production schedules with material requirements

---

## 4. Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django (Python) |
| Database | SQLite |
| Frontend | HTML + Tailwind CSS |
| Tables | jQuery DataTables |
| Data Processing | Pandas (CSV/XLSX parsing) |

---

## 5. Project Structure

```
pharmascheduler-main/
├── manage.py                    # Django entry point
├── requirements.txt             # Dependencies (Django, pandas)
├── db.sqlite3                   # SQLite database
├── pharmascheduler/             # Main Django project settings
│   ├── settings.py
│   ├── urls.py                  # Root URL routing
│   └── wsgi.py
├── accounts/                    # User authentication (login/logout)
├── upload/                      # File upload module
│   ├── models.py                # Product, Ingredient, Composition, Order
│   ├── views.py                 # Upload handlers for all data types
│   ├── urls.py
│   ├── forms.py                 # UploadFileForm
│   └── templates/
│       ├── upload_products.html
│       ├── upload_ingredients.html
│       ├── upload_composition.html
│       └── upload_orders.html
├── inventory/                   # CRUD operations for master data
│   ├── views.py                 # Display, add, edit, delete
│   ├── urls.py
│   └── templates/
│       ├── product/             # Product CRUD templates
│       └── ingredient/          # Ingredient CRUD templates
├── schedule/                    # Production scheduling
│   ├── models.py                # Schedule, ScheduleEntry
│   ├── scheduler.py             # Scheduling engine
│   ├── views.py                 # Schedule views
│   ├── urls.py
│   └── templates/
│       ├── current.html         # Main schedule page
│       └── schedule_detail.html # Schedule detail view
├── templates/
│   └── base.html                # Base template with navbar
├── static/                      # CSS, JS (Tailwind, DataTables)
└── DataFiles/                   # Sample CSV files
```

---

## 6. Database Models

### 4.1 Product (`upload/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `product_id` | AutoField (PK) | Auto-generated ID |
| `product_name` | CharField | Unique product name |

### 4.2 Ingredient (`upload/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `ingredient_id` | AutoField (PK) | Auto-generated ID |
| `ingredient_name` | CharField | Unique ingredient name |

### 4.3 Composition (`upload/models.py`)
Links products to ingredients with quantities (Bill of Materials).

| Field | Type | Description |
|-------|------|-------------|
| `product` | ForeignKey → Product | Which product |
| `ingredient` | ForeignKey → Ingredient | Which ingredient |
| `quantity` | FloatField | Amount of ingredient per unit of product |

### 4.4 Order (`upload/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `order_id` | AutoField (PK) | Auto-generated ID |
| `product` | ForeignKey → Product | Which product to produce |
| `quantity` | PositiveIntegerField | How many units |
| `created_at` | DateTimeField | When the order was created |
| `is_scheduled` | BooleanField | Whether this order has been scheduled |

### 4.5 Schedule (`schedule/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `schedule_id` | AutoField (PK) | Auto-generated ID |
| `name` | CharField | Auto-generated name with timestamp |
| `created_at` | DateTimeField | When the schedule was created |

### 4.6 ScheduleEntry (`schedule/models.py`)
| Field | Type | Description |
|-------|------|-------------|
| `schedule` | ForeignKey → Schedule | Parent schedule |
| `order` | ForeignKey → Order | Linked order |
| `product` | ForeignKey → Product | Product to produce |
| `quantity` | PositiveIntegerField | Total quantity |
| `sequence_number` | PositiveIntegerField | Production order (1, 2, 3...) |

---

## 7. Application Flow (End-to-End)

### Step 1: Upload Master Data
Upload CSV/XLSX files to populate the database:

| Upload Page | URL | Required Columns |
|-------------|-----|-----------------|
| Products | `/upload/products/` | `product_id`, `product_name` |
| Ingredients | `/upload/ingredients/` | `ingredient_id`, `ingredient_name` |
| Composition | `/upload/composition/` | `product_id`, `ingredient_id`, `quantity` |

### Step 2: Upload Orders
Upload an order file at `/upload/orders/`:
- **Required column**: `Product Name`
- **Optional column**: `quantity` (defaults to 1)
- Products are matched by name (supports partial matching, e.g., "GlucoClear" matches "GlucoClear (Phase 1)")
- Each row creates an `Order` record linked to the matching product(s)

### Step 3: Generate Schedule
Navigate to `/schedule/`:
1. View all **Pending Orders** in a DataTable
2. Select orders using checkboxes (use "Select All" for all on the current page)
3. Click **"Generate Schedule"**

### Step 4: View Schedule
The generated schedule shows two tables:

**Production Plan:**
| Sequence | Product | Quantity |
|----------|---------|----------|
| 1 | Blood Sugar Fix (Phase 1) | 1 |
| 2 | Blood Sugar Fix (Phase 2) | 1 |
| ... | ... | ... |

**Material Requirements:**
| Ingredient | Total Quantity Required |
|------------|----------------------|
| Metformin HCl | 250.5 |
| Microcrystalline Cellulose | 100.0 |
| ... | ... |

Material requirements are calculated by multiplying composition quantities by order quantities.

---

## 8. Scheduling Logic (`schedule/scheduler.py`)

```
Input: Selected Order IDs
  ↓
1. Fetch unscheduled orders
  ↓
2. Group orders by product, sum quantities
  ↓
3. Create Schedule record
  ↓
4. Create ScheduleEntry for each product (sequenced alphabetically)
  ↓
5. Mark orders as "scheduled" (is_scheduled = True)
  ↓
6. Calculate material requirements:
   For each product:
     Look up Composition (ingredient + quantity per unit)
     Total needed = composition_quantity × order_quantity
  ↓
Output: Schedule object + Material Requirements dict
```

---

## 9. URL Routing Summary

| URL | View | Purpose |
|-----|------|---------|
| `/` | Redirect | → Login page |
| `/accounts/login/` | Auth | Login |
| `/accounts/logout/` | Auth | Logout |
| `/upload/products/` | `upload_products` | Upload products CSV |
| `/upload/ingredients/` | `upload_ingredients` | Upload ingredients CSV |
| `/upload/composition/` | `upload_composition` | Upload composition CSV |
| `/upload/orders/` | `upload_orders` | Upload orders CSV |
| `/inventory/` | `display_products` | View all products |
| `/inventory/ingredients/` | `display_ingredients` | View all ingredients |
| `/schedule/` | `current_schedule` | Pending orders + past schedules |
| `/schedule/generate/` | `generate_schedule_view` | POST: generate a schedule |
| `/schedule/<id>/` | `schedule_detail` | View schedule details |
| `/schedule/<id>/delete/` | `delete_schedule` | Delete a schedule |

---

## 10. Setup & Run Instructions

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply database migrations
python manage.py makemigrations
python manage.py migrate

# 4. Create admin user
python manage.py createsuperuser

# 5. Start server
python manage.py runserver
```

Then open: **http://127.0.0.1:8000**

---

## 11. Sample Data Files

Located in `DataFiles/` directory:

| File | Description |
|------|-------------|
| `Products.csv` | 30 products (15 drugs × 2 phases each) |
| `Ingredients.csv` | Raw material list |
| `Composition.csv` | Bill of Materials (product → ingredient → quantity) |
| `orderFile.csv` | Production orders (product names) |
