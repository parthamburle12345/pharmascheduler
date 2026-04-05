# PharmaScheduler — Interview Prep (Start to End)

---

## 1. The One-Liner

> **PharmaScheduler** is a Django web app that automates production planning for a pharmaceutical factory — it replaces error-prone manual spreadsheets with automated scheduling and raw-material calculation.

---

## 1.5 Project Timeline & Origin (Start to End)

**Where We Started & Why:**
The project originated from observing factory managers manually calculating the Bill of Materials (BOM) on complex Excel sheets. This led to human errors, late ingredient shortages, and scheduling conflicts. The very first technical step we took was designing the **Entity-Relationship (ER) Diagram** to map out how Products, Ingredients, and Compositions interact.

**Timeline (5 Phases):**
1. **Phase 1: Database Design & Setup:** Designed the ER schema and initialized the Django environment.
2. **Phase 2: Data Ingestion Module:** Built the Pandas-based upload engine for handling CSV/XLSX files idempotently.
3. **Phase 3: Inventory CRUD:** Built the interface for viewing and manually editing the master data.
4. **Phase 4: Core Scheduling Algorithm:** Wrote the mathematical aggregation logic to process pending orders and calculate exact BOM constraints.
5. **Phase 5: Frontend Integration & Polish:** Integrated Tailwind CSS and jQuery DataTables to create a responsive, instant-search UI.

---

## 2. Your Elevator Pitch (How to start explaining the project)

**The Context (The 'Who' and 'What'):**
> "Imagine a pharmaceutical company that manufactures various medicine products. To make these medicines, they depend on many different types of raw materials arriving at the factory. They also have a limited manufacturing setup — typically only 2 or 3 kinds of machines that actually produce the medicine."

**The Problem (The 'Why'):**
> "Currently, managing all these raw materials and planning the production **manually** is extremely difficult. It introduces a massive amount of **human error** when calculating exact ingredient formulas. Another huge challenge is efficiency: they need to **keep all the machines running without stopping**. However, scheduling them manually leads to conflicts, idle time, and material shortages."

**The Approach & Solution (The 'How'):**
> "To solve this, we built a system powered by a custom scheduling algorithm. The factory managers simply upload their master data files — the raw materials, the medicine compositions, and their pending orders. By updating these files in our system, the algorithm automatically generates an optimized **production schedule**. It tells them exactly **which machine to run**, **which ingredients to use**, and analyzes the requirements against the **current inventory** to ensure production never has to stop unexpectedly."

---

## 3. Tech Stack

| Layer | Technology | Why? |
|-------|-----------|------|
| Backend | **Django (Python)** | Rapid development, built-in ORM, admin panel, auth |
| Database | **SQLite** | Lightweight, zero-config, good for single-server use |
| Frontend | **HTML + Tailwind CSS** | Fast, utility-first styling |
| Tables | **jQuery DataTables** | Sortable, searchable, paginated tables out of the box |
| Data Processing | **Pandas** | Powerful CSV/XLSX parsing with `read_csv()` / `read_excel()` |

### 3.1 Algorithms & Concepts Used

- **Backend Algorithm (Data Aggregation):** The core engine uses an aggregation algorithm leveraging Python's `defaultdict`. It filters pending orders, groups identical product requests, and then applies a **linear scaling calculation** (BOM quantity × Order quantity) across all ingredients to output total material requirements.

**How to Explain the "Linear Scaling Calculation" Formula:**
> **BOM Quantity (Bill of Materials):** The exact amount of a specific raw ingredient needed to make **just ONE single unit** of the medicine. *(e.g., 1 tablet of GlucoClear requires 500mg of Metformin).*
> 
> **Order Quantity:** The total number of units the factory has been asked to produce. *(e.g., We received an order to make 10,000 tablets).*
> 
> **The Formula (`Raw Material Needed = BOM Quantity × Order Quantity`):**
> It dynamically scales up the exact formula based on the order size.
> *Example:* If **1 tablet** needs **500mg** (BOM) and the **order** is for **10,000 tablets**, then:
> **500mg × 10,000 = 5,000,000mg (or 5kg) of total Metformin needed from inventory.**
> The algorithm loops through every single ingredient for every single order, adds them all up, and gives the final required amount.

- **Frontend Concept (Client-Side State):** We utilize jQuery DataTables for client-side pagination, sorting, and filtering. Instead of querying the database every time the user searches, the server loads the table once, and the browser handles the DOM manipulation, drastically reducing server load.
- **Integration Workflow:** It follows Django’s MTV (Model-Template-View) pattern. The user selects orders on the frontend (Template) → submits an HTTP POST request → the scheduling algorithm runs (View) → records are saved to SQLite (Model) → the user is redirected to the **Final Output**.
- **Final Output:** A final dashboard consisting of two distinct sections: a **Production Schedule** (what to make and in what sequence) and a **Material Requirements Plan** (exactly how much of each raw ingredient is needed).

---

## 4. Architecture — The 5 Django Apps

```
pharmascheduler/         ← Main project (settings, root URLs)
├── accounts/            ← Authentication (login/logout)
├── upload/              ← File upload & data ingestion
├── inventory/           ← CRUD operations on master data
├── schedule/            ← Scheduling engine + material calc
└── templates/static/    ← Shared base template, CSS, JS
```

### How they connect (data flow):
```
User Logs In (accounts)
        ↓
Upload CSV files (upload)      →  Products, Ingredients, Composition, Orders → saved to DB
        ↓
View/Edit master data (inventory)  →  CRUD on Products, Ingredients, Composition
        ↓
Select orders → Generate Schedule (schedule)  →  Production Plan + Material Requirements
```

---

## 5. Database Models (ER Diagram in Words)

### 5.1 [Product](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/models.py#3-12)
| Field | Type | Notes |
|-------|------|-------|
| `product_id` | AutoField (PK) | Auto-incremented |
| `product_name` | CharField (unique) | e.g., "GlucoClear (Phase 1)" |

### 5.2 [Ingredient](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/models.py#13-22)
| Field | Type | Notes |
|-------|------|-------|
| `ingredient_id` | AutoField (PK) | Auto-incremented |
| `ingredient_name` | CharField (unique) | e.g., "Metformin HCl" |

### 5.3 [Composition](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/models.py#23-34) (Bill of Materials — the **key** table)
| Field | Type | Notes |
|-------|------|-------|
| [product](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/inventory/views.py#76-86) | FK → Product | Which product |
| [ingredient](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/inventory/views.py#116-126) | FK → Ingredient | Which ingredient |
| `quantity` | FloatField | Amount per unit of product |

- **`unique_together = ('product', 'ingredient')`** — one row per product-ingredient pair.
- This is essentially a **many-to-many** relationship between Product and Ingredient, with an extra `quantity` field.

### 5.4 [Order](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/models.py#35-47)
| Field | Type | Notes |
|-------|------|-------|
| `order_id` | AutoField (PK) | |
| [product](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/inventory/views.py#76-86) | FK → Product | What to produce |
| `quantity` | PositiveIntegerField | How many units |
| `created_at` | DateTimeField (auto) | Timestamp |
| `is_scheduled` | BooleanField | Tracks if already scheduled |

### 5.5 [Schedule](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/models.py#5-16)
| Field | Type | Notes |
|-------|------|-------|
| `schedule_id` | AutoField (PK) | |
| `name` | CharField | Auto-generated: "Schedule 2026-03-11 17:00" |
| `created_at` | DateTimeField (auto) | |

### 5.6 [ScheduleEntry](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/models.py#18-31)
| Field | Type | Notes |
|-------|------|-------|
| [schedule](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/views.py#77-89) | FK → Schedule | Parent schedule |
| [order](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#186-247) | FK → Order | Linked order |
| [product](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/inventory/views.py#76-86) | FK → Product | Product to produce |
| `quantity` | PositiveIntegerField | Total qty for this product |
| `sequence_number` | PositiveIntegerField | Production order: 1, 2, 3… |

### Relationships Diagram:
```
Product ←──FK── Composition ──FK──→ Ingredient
   ↑                                     
   FK                                    
   │                                     
 Order ←──FK── ScheduleEntry ──FK──→ Schedule
```

---

## 6. Each App Explained in Detail

### 6.1 `accounts/` — Authentication

- Uses **Django's built-in auth system** (`django.contrib.auth`).
- Root URL (`/`) redirects to `/accounts/login/`.
- All views across the app use **`@login_required`** decorator — no unauthenticated access.
- Superuser created via `python manage.py createsuperuser`.

**Interview tip:** *"I used Django's built-in authentication instead of writing my own — it's secure, tested, and supports session management out of the box."*

---

### 6.2 [upload/](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#186-247) — Data Ingestion (4 upload views)

This app lets users upload **CSV or XLSX files** to populate the database.

| Upload View | URL | What It Does |
|------------|-----|-------------|
| [upload_products](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#63-101) | `/upload/products/` | Reads `product_id`, `product_name` → `update_or_create` |
| [upload_ingredients](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#102-140) | `/upload/ingredients/` | Reads `ingredient_id`, `ingredient_name` → `update_or_create` |
| [upload_composition](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#141-185) | `/upload/composition/` | Reads `product_id`, `ingredient_id`, `quantity` → links product to ingredient |
| [upload_orders](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#186-247) | `/upload/orders/` | Reads `product_name`, optional `quantity` → creates Order records |

#### Key technical details you should know:

1. **File handling:** Uses `FileSystemStorage` to save the uploaded file temporarily → reads it with Pandas → deletes it after processing.
2. **`update_or_create`:** If a product/ingredient with the same ID already exists, it updates the name instead of creating a duplicate. This makes uploads **idempotent**.
3. **Order upload is smart:**
   - Column names are **normalized** (`df.columns.str.strip().str.lower().str.replace(' ', '_')`) — so "Product Name", "product_name", "PRODUCT NAME" all work.
   - Quantity **defaults to 1** if not in the file.
   - **Partial matching:** If "GlucoClear" is in the order file, it matches both "GlucoClear (Phase 1)" and "GlucoClear (Phase 2)" using `product_name__icontains`.

**Interview tip:** *"The order upload uses partial name matching with Django's `__icontains` lookup, so a single order line like 'GlucoClear' automatically creates orders for both Phase 1 and Phase 2 of that product."*

---

### 6.3 `inventory/` — CRUD on Master Data

Provides full **Create, Read, Update, Delete** for Products and Ingredients through the web UI (not just file uploads).

| Operation | Product URL | Ingredient URL |
|-----------|------------|---------------|
| List all | `/inventory/` | `/inventory/ingredients/` |
| Add new | `/inventory/product/add/` | `/inventory/ingredient/add/` |
| Edit | `/inventory/product/<id>/edit/` | `/inventory/ingredient/<id>/edit/` |
| Delete | `/inventory/product/<id>/delete/` | `/inventory/ingredient/<id>/delete/` |

#### Advanced: Editing Product Compositions

When you edit a product, you can also **edit its composition** (which ingredients it needs and in what quantity). This uses Django's **`formset_factory`** — a set of forms rendered together so you can edit multiple composition rows at once.

The code cleverly checks:
- If a composition already exists → **update** the quantity
- If it's a new ingredient → **create** a new composition entry
- Compositions can also be **deleted via AJAX** ([delete_composition](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/inventory/views.py#130-136) returns `JsonResponse`)

---

### 6.4 [schedule/](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/views.py#77-89) — The Core Scheduling Engine ⭐

This is the **heart of the project**. It has three parts:

#### A. Main Page ([current_schedule](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/views.py#10-20) view — `/schedule/`)
- Shows a **DataTable** of all **pending (unscheduled) orders**
- Shows a list of **past schedules** (last 10)
- User selects orders via checkboxes → clicks "Generate Schedule"

#### B. Schedule Generation ([scheduler.py](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/scheduler.py) — The Core Algorithm & Logic)

**The Method (How the logic works):**
The core method is an **Aggregation and Mapping Algorithm**. It takes all the unorganized orders for various medicines and consolidates them into a unified plan, ensuring that no machine time is wasted and all raw materials are accounted for instantly. 

**The Step-by-Step Logic (The Algorithm):**
1. **Data Ingestion (Input):** The system takes the selected Order IDs as the input and fetches only those that are `is_scheduled=False`.
2. **Order Aggregation (Grouping):** The algorithm uses a Python `defaultdict` to group all identical medicine orders together. If the factory received 3 separate orders for "GlucoClear Phase 1", it combines them into 1 master production run.
3. **Sequence Mapping:** It maps out the exact sequence of production. Currently, it sorts them alphabetically to avoid machine transition logic, generating a `ScheduleEntry` for each required product.
4. **Material Calculation Engine (The Key Logic):** 
   - For every aggregated product, it loops through the Bill of Materials (Composition).
   - **Formula used:** `Raw Material Needed = Composition Quantity per unit × Total Aggregated Order Quantity`.
   - It accumulates these requirements into a global dictionary (`defaultdict(float)`). If 5 different drugs need "Metformin HCl", the algorithm adds all 5 quantities together to give one final number.
5. **State Update:** It marks the processed orders as `is_scheduled=True` so they aren't processed twice.
6. **The Final Output (The Solution presented):** It returns two distinct datasets: The finalized Production Plan (what to run) and the aggregated Material Requirements Dictionary (what raw materials are instantly needed from inventory).

#### C. Schedule Detail ([schedule_detail](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/views.py#46-75) view — `/schedule/<id>/`)

Shows two tables:
1. **Production Plan:** Sequence → Product → Quantity
2. **Material Requirements:** Ingredient → Total Quantity Needed

#### D. Delete Schedule ([delete_schedule](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/schedule/views.py#77-89))

- Deletes the schedule **and** marks its orders back as `is_scheduled = False` — so they can be rescheduled.

---

## 7. End-to-End Workflow (What You'd Demo)

```
1. Login → /accounts/login/
2. Upload Products.csv     → creates 30 products (15 drugs × 2 phases)
3. Upload Ingredients.csv  → creates all raw ingredients
4. Upload Composition.csv  → links each product to its ingredients with quantities
5. Upload orderFile.csv    → creates orders (smart matching by product name)
6. Go to /schedule/        → see all pending orders in a table
7. Select orders → "Generate Schedule"
8. View the schedule:
   - Production Plan (sequenced list)
   - Material Requirements (exact ingredient quantities)
9. Optionally: delete schedule → orders become pending again
```

---

## 8. Key Design Decisions (What Interviewers Love)

| Decision | Why |
|----------|-----|
| **Separate [upload](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/views.py#186-247) and `inventory` apps** | Upload handles bulk CSV imports; Inventory handles individual CRUD. Separation of concerns. |
| **`is_scheduled` flag on Order** | Prevents double-scheduling; allows rescheduling if schedule is deleted. |
| **`update_or_create` for uploads** | Makes uploads idempotent — re-uploading the same file doesn't create duplicates. |
| **Partial name matching for orders** | A single product name in the order file can match multiple phases, reducing manual work. |
| **`select_related` on queries** | Reduces N+1 query problems by joining related tables in a single SQL query. |
| **Composition as a separate model** | Acts as a Bill of Materials; many-to-many with extra `quantity` data. |
| **Alphabetical sequencing** | Simple, deterministic ordering. Can be extended to priority-based or dependency-based. |

---

## 9. Potential Interview Questions & Answers

### Q1: "What problem does this project solve?"
> In a pharma factory, production planning is done manually — leading to ingredient calculation errors, machine conflicts, and shortages. PharmaScheduler automates this by letting users upload product and order data, then generates an optimized production schedule with exact material requirements in one click.

### Q2: "Why Django?"
> Django gives me a batteries-included framework: built-in ORM for database, auth system, admin panel, form handling, and URL routing. For an internal business tool, Django's rapid development and security features are ideal.

### Q3: "Explain your database design."
> I have 6 models. Product and Ingredient are the master data. Composition is a many-to-many junction table linking products to ingredients with a `quantity` field — this is the Bill of Materials. Order tracks what needs to be produced. Schedule and ScheduleEntry store the generated production plan. The key relationship is: `Composition.quantity × Order.quantity = material needed`.

### Q4: "How does the scheduling algorithm work?"
> It takes selected order IDs, filters for unscheduled ones, groups them by product, sums quantities, creates a schedule with entries sorted alphabetically, marks orders as scheduled, then calculates total material requirements by multiplying each ingredient's composition quantity by the order quantity and aggregating across all products.

### Q5: "What is `update_or_create` and why did you use it?"
> It's a Django ORM method that checks if a record with the given lookup fields exists — if yes, it updates the `defaults`; if no, it creates a new record. I used it so that re-uploading a CSV doesn't create duplicate products or ingredients. It makes the upload operation **idempotent**.

### Q6: "What is `select_related` and why is it important?"
> `select_related` performs a SQL JOIN to fetch related objects in one query instead of making a separate query for each related object. Without it, iterating over 100 orders and accessing `order.product.product_name` would fire 100 extra queries (the N+1 problem). With `select_related('product')`, it's just 1 query.

### Q7: "How do you handle file uploads securely?"
> I use Django's `FileSystemStorage` to save the file to a temp directory, process it with Pandas, then immediately `os.remove()` the file. The upload views are all protected with `@login_required`. I also validate the file format (only CSV/XLSX accepted).

### Q8: "Why did you use Pandas instead of Python's csv module?"
> Pandas handles both CSV and XLSX with the same API (`read_csv` / `read_excel`), auto-handles encoding issues, gives me DataFrame operations for column normalization (`str.strip().str.lower()`), and makes iterating over rows clean with `iterrows()`.

### Q9: "How would you improve this project?"
> - Add **priority-based scheduling** instead of alphabetical ordering
> - Add **machine constraint modeling** (assign products to specific machines with time slots)
> - Use **Celery** for async schedule generation for large order sets
> - Add **inventory tracking** to check if ingredients are in stock before scheduling
> - Add **REST API** with Django REST Framework for integration with other factory systems
> - Switch from **SQLite to PostgreSQL** for production deployment

### Q10: "What's the `unique_together` constraint on Composition?"
> `unique_together = ('product', 'ingredient')` ensures that for a given product, each ingredient appears only once in the composition table. It prevents duplicate bill-of-materials entries and enforces data integrity at the database level.

### Q11: "What is the biggest downside or limitation of your current project?"
> The primary downside is that the scheduling algorithm is **unconstrained**. It assumes infinite machine availability and infinite raw material inventory. If the factory doesn't actually have enough "Metformin HCl" in storage, the system will still generate the schedule. It doesn't warn you *before* generating it.

### Q12: "How would you solve the 'unconstrained' downside in the future? (Future Scope)"
> I would integrate an **Inventory Tracking** module. Before generating a schedule, the algorithm would check the total required materials against a `CurrentInventory` table. If there's a shortage, it would block the schedule generation and highlight the missing ingredients. I'd also add machine capacity limits so the schedule maps to specific time slots.

### Q13: "How do you handle a scenario where a user uploads a massive, 100,000-row CSV file?"
> Right now, processing is synchronous, meaning the server and frontend will freeze while Pandas processes the file. In a production environment, I would offload file processing to a background worker using **Celery** and **Redis**, and notify the user via webhooks or WebSockets when the upload is complete.

### Q14: "Why did you choose SQLite, and how would you migrate it for production?"
> SQLite was chosen for rapid development and zero-configuration setup, which is perfect for a local proof-of-concept. For production, SQLite struggles with concurrent writes and scaling. I would migrate to **PostgreSQL** by updating the `DATABASES` dictionary in Django settings and re-running `python manage.py migrate`.

### Q15: "Can you explain the difference between a Foreign Key and your Composition model?"
> A Foreign Key represents a 1-to-many relationship (e.g., one Schedule has many ScheduleEntries). The relationship between Products and Ingredients is **Many-to-Many** (a product has many ingredients, an ingredient is in many products). The Composition model acts as a "through" table (or junction table) that not only links them but also adds extra data — specifically, the `quantity` of the ingredient required.

### 9.1 Advanced "Smart" Technical Questions

### Q16: "If 10 orders for the same drug are scattered across a massive 1,000-row file, how exactly does your algorithm group them before doing the math?"
> I use Python's `defaultdict`. Before applying the mathematical formula, the algorithm loops through all pending orders. It uses the specific 'Product Name' as the dictionary *key*. Every time it encounters that key in the file, it takes the order quantity (the *value*) and dynamically adds it to the existing total. By the time the loop finishes, all 10 scattered orders have been instantly aggregated into one massive, optimized production block.

### Q17: "You load the DataTable on the client side to reduce server load. What happens when your database grows to 50,000 pending orders? Won't that crash the user's browser?"
> That is a real limitation of client-side rendering. For the current factory scale, sending 500-1000 rows to the browser is perfectly fast. But at 50,000 rows, the initial DOM load would freeze the browser. To solve this at massive scale, I would switch jQuery DataTables to **Server-Side Processing**, where it makes AJAX calls on every page turn to fetch just 10 rows at a time using Django's `Paginator`.

### Q18: "What happens if a user accidentally uploads the same Order CSV file twice? Do they double-book the machines?"
> Not in the master data (because we use `update_or_create`), but for Orders, yes, right now it is a risk. We don't have a unique identifier for an *order instance* from the CSV. To fix this, I would add a `file_hash` or `batch_id` column to the Order table to track exactly which Excel file row generated it, preventing duplicate file processing.

### Q19: "Why did you build this as a web app using Django rather than a standalone desktop app on a factory computer?"
> A web app provides a single source of truth. If we used an Excel sheet or desktop app, the factory floor, the warehouse (inventory), and management might have out-of-sync data. By using a Django web server on an internal network, any authorized user can log in instantly from any device and view the *exact same* live inventory and production schedule simultaneously.

### Q20: "If the factory says their ingredient names changed (e.g., 'Metformin HCl' is now called 'Metformin 500'), what happens to old schedules that used the old name?"
> Because of how relational databases work, the old schedules still point to the `ingredient_id` as a Foreign Key. If we change the `ingredient_name` in the master data, the name updates globally across the app. The integrity of the history remains intact because we link by an immutable numerical ID, not by a fragile text string.

### Q21: "If the factory expands to having 50 distinct machines next year, how does your algorithm currently prevent two drugs from being scheduled on the same machine at the same time?"
> Right now, the algorithm is **unconstrained**, meaning it doesn't assign specific machine IDs. It just creates a sequenced "Plan". To solve this scale, I would add a `Machine` model, and apply an algorithm like **Job-Shop Scheduling** or the **Greedy Algorithm**. We would have to map `Product` -> `Allowed_Machines`, and check time-slot availability before inserting a `ScheduleEntry`.

### Q22: "Explain the Time Complexity (Big-O) of your scheduling calculation engine."
> Let `O` be the number of pending orders, and `C` be the number of ingredients inside the product's Composition (BOM). The aggregation loops through all orders `O(O)`. Then, for each unique product, it loops through its composition `O(C)`. So the overall time complexity is roughly **`O(O) + O(P * C)`** where `P` is unique products. Because we use `defaultdict` (O(1) lookups), it's highly linear and very fast.

### Q23: "What happens if someone deletes an 'Ingredient' from the database while a 'Composition' still requires it?"
> Django protects against this with the `on_delete` attribute on Foreign Keys. In a production setting, I would set it to `on_delete=models.RESTRICT` (to block the deletion) or `on_delete=models.PROTECT`. If we just used `CASCADE`, deleting "Water" might accidentally delete half the medicines in our database, which would be disastrous for a pharmacy schedule.

### Q24: "How exactly do your frontend Template checkboxes securely pass the selected orders to the backend view?"
> The frontend wraps the DataTable in an HTML `<form>` using the `POST` method. Each checkbox has a specific `name="order_ids"` and its `value` is set to the actual `order_id` in the database. When the user clicks "Generate Schedule", the browser sends a list of these IDs to the backend. The Django View retrieves them via `request.POST.getlist('order_ids')`.

### Q25: "Is your app safe from SQL Injection attacks inside the `inventory` search or the `upload` file processing?"
> Yes. I deliberately avoided writing raw SQL queries. By strictly using **Django's ORM** (Object-Relational Mapper) to evaluate data and save models, Django automatically escapes the parameters and sanitizes inputs behind the scenes, effectively defending against SQL injection.

---

## 10. Quick Glossary for Interview

| Term | Meaning |
|------|---------|
| **BOM (Bill of Materials)** | The [Composition](file:///d:/Engineering/My_Projects%28All%29/pharmascheduler-main/pharmascheduler-main/upload/models.py#23-34) table — lists what ingredients make up each product |
| **Idempotent** | Re-running the same upload produces the same result (no duplicates) |
| **N+1 Problem** | Making N extra DB queries inside a loop; solved with `select_related` |
| **`@login_required`** | Django decorator that redirects to login page if user isn't authenticated |
| **`formset_factory`** | Creates multiple forms of the same type for editing compositions |
| **Phase 1 / Phase 2** | Different manufacturing stages of the same drug (different ingredients) |
