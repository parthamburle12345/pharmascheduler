# PharmaScheduler Elevator Pitch (Read Aloud Script)

*Pro-Tip: Take a deep breath before you start. Read at a measured pace. When you hit bold words, emphasize them slightly.*

***

**"My project is called PharmaScheduler.** It is a Django web application that automates production planning for a pharmaceutical factory, essentially eliminating human error and automating raw material calculations.

Imagine a pharmaceutical company that manufactures various medicine products. To make these medicines, they depend on many different types of raw materials arriving at the factory. They usually have a very limited manufacturing setup, like 2 or 3 kinds of machines that actually produce the medicine. 

Currently, managers set up production plans **manually**, and this introduces a massive amount of human error where calculations easily go wrong. Another major challenge is efficiency — they need to keep all the machines running without stopping. However, scheduling them manually leads to machine conflicts, idle time, and material shortages.

To solve this, we built a system powered by a **custom scheduling algorithm**. 

The factory managers simply upload their master data files — the raw materials, the medicine compositions, and the pending orders. By updating these files in our system, the algorithm automatically generates an **optimized production schedule**. It tells them exactly **which machine to run**, **which ingredients to use**, and analyzes the requirements against the current inventory to ensure production never has to stop unexpectedly.

**The timeline of our project had five distinct phases:**
1. We started with the database design and setup.
2. We built a data ingestion module using Pandas to process CSV data securely.
3. We built out the inventory CRUD system.
4. We developed the core scheduling algorithm.
5. And finally, we integrated the frontend UI.

**Here is the exact logic our core scheduling algorithm uses (The Core Concept):**
For the backend engine, we built an **Aggregation and Mapping Algorithm**. 
First, because order files are usually massive and unorganized, the algorithm uses a **Python `defaultdict`** to instantly group all identical pending orders together into one block. 
Second, once grouped, it calculates the raw materials using a **linear scaling formula**: where it takes the exact BOM (Bill of Materials) quantity per unit, and dynamically multiplies it by the total aggregated order quantity.

For the frontend, we utilized **jQuery DataTables** for client-side sorting and filtering. So, instead of querying the database every time the user searches, the server loads the table once, and the browser handles the DOM manipulation, which drastically reduces server load.

The final dashboard gives the managers two distinct sections:
1. A **Production Schedule** telling them exactly what sequence of drugs to run.
2. A **Material Requirement Plan** telling them exactly what raw materials to instantly pull from inventory."

***
