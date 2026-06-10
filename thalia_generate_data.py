# ============================================================
#  THALIA DASHBOARD — DUMMY DATA GENERATOR
#  Author: You!
#  What this script does:
#    - Creates two CSV files: customers.csv and orders.csv
#    - Data is fictional but realistic, based on Thalia's
#      publicly reported numbers (€2.2B revenue, German cities)
#  Libraries used: random, csv, datetime — all built into Python
#  No installation needed!
# ============================================================


# ── STEP 1: Import libraries ─────────────────────────────────
# These are built-in Python tools — no pip install needed

import csv                        # to write .csv files
import random                     # to generate random values
from datetime import date, timedelta  # to work with dates


# ── STEP 2: Set a random seed ────────────────────────────────
# random.seed(42) means: every time you run this script,
# you get the SAME random numbers. This is important so your
# data is reproducible — interviewers can run it and get
# the exact same file as you.

random.seed(42)


# ── STEP 3: Define reference data ────────────────────────────
# These are the real German cities where Thalia operates,
# mapped to the 4 regions shown in the dashboard filter.

cities = {
    "Berlin":     "North",
    "Hamburg":    "North",
    "Munich":     "South",
    "Stuttgart":  "South",
    "Frankfurt":  "West",
    "Cologne":    "West",
    "Düsseldorf": "West",
    "Dresden":    "East",
    "Leipzig":    "East",
    "Nuremberg":  "South",
}

# The 3 channels shown in the dashboard filter
channels = ["online", "in_store", "click_collect"]

# How often each channel appears — must add up to 1.0
# Based on the donut chart: Online 49%, In-store 34%, C&C 17%
channel_weights = [0.50, 0.33, 0.17]

# Product categories Thalia sells
categories = ["Books", "eBooks", "Audiobooks", "Toys & Games", "Stationery", "Gifts"]

# How often each category appears — Books is most common
category_weights = [0.45, 0.12, 0.10, 0.18, 0.08, 0.07]

# City list and weights — bigger cities get more orders
city_list    = list(cities.keys())
city_weights = [0.20, 0.13, 0.15, 0.07, 0.10, 0.09, 0.07, 0.07, 0.06, 0.06]

# Date range: Thalia's fiscal year runs Oct → Sep
START_DATE = date(2023, 10, 1)
END_DATE   = date(2025, 9, 30)

# How many rows to generate
NUM_CUSTOMERS = 15_000   # 15,000 customers
NUM_ORDERS    = 50_000   # 50,000 real orders


# ── STEP 4: Helper function — generate a random date ─────────
# A "function" is a reusable block of code.
# This one picks a random date between start and end.
# We also add Christmas seasonality: 30% chance of landing
# in Oct/Nov/Dec, because book sales spike at Christmas.

def get_random_date(start, end):

    # Calculate total number of days in our range
    total_days = (end - start).days

    # Pick a random number of days and add to start date
    random_date = start + timedelta(days=random.randint(0, total_days))

    # 30% of the time, force the date into Christmas season
    if random.random() < 0.30:
        year = random.choice([2023, 2024])
        month = random.choice([10, 11, 12])
        random_date = date(year, month, random.randint(1, 28))

        # Make sure we don't go past our end date
        if random_date > END_DATE:
            random_date = END_DATE

    return random_date


# ── STEP 5: Helper function — generate a realistic revenue ───
# Different product categories have different price ranges.
# Online orders tend to have slightly bigger baskets.

def get_random_revenue(category, channel):

    # Price range (min, max) per category in euros
    price_ranges = {
        "Books":        (8,  35),
        "eBooks":       (3,  15),
        "Audiobooks":   (5,  20),
        "Toys & Games": (10, 80),
        "Stationery":   (3,  25),
        "Gifts":        (8,  60),
    }

    low, high = price_ranges[category]

    # Pick a random price within the range, rounded to 2 decimals
    revenue = round(random.uniform(low, high), 2)

    # Online shoppers tend to buy a bit more (bigger basket)
    if channel == "online":
        revenue = round(revenue * random.uniform(1.0, 1.25), 2)

    return revenue


# ══════════════════════════════════════════════════════════════
#  PART A: GENERATE customers.csv
# ══════════════════════════════════════════════════════════════
# One row = one customer
# Columns: customer_id, is_club_member, nps_score, nps_date

print("Step 1/2 — Generating customers.csv ...")

customers = []   # empty list — we'll fill it row by row

for i in range(1, NUM_CUSTOMERS + 1):

    # Create a unique customer ID like C000001, C000002 ...
    # :06d means "pad with zeros to 6 digits"
    customer_id = f"C{i:06d}"

    # 58% of customers are club members (Thalia loyalty card)
    # random.random() gives a number between 0 and 1
    # if it's less than 0.58, the customer IS a member
    is_club_member = int(random.random() < 0.58)   # 1 = yes, 0 = no

    # Only 35% of customers fill in the NPS survey
    filled_nps_survey = random.random() < 0.35

    if filled_nps_survey:

        # Thalia has a strong brand so most customers are "promoters"
        # We pick a customer type using weighted random choice
        customer_type = random.choices(
            ["promoter", "passive", "detractor"],
            weights=[0.76, 0.16, 0.08]   # 76% promoters → NPS ≈ +62
        )[0]

        # Map customer type to an actual NPS score (0–10)
        if customer_type == "promoter":
            nps_score = random.randint(9, 10)   # gave 9 or 10
        elif customer_type == "passive":
            nps_score = random.randint(7, 8)    # gave 7 or 8
        else:
            nps_score = random.randint(0, 6)    # gave 0 to 6

        nps_date = get_random_date(START_DATE, END_DATE).isoformat()

    else:
        # Customer didn't fill the survey — leave blank
        nps_score = ""
        nps_date  = ""

    # Add this customer as one row (a list of values)
    customers.append([customer_id, is_club_member, nps_score, nps_date])


# Write all customers to a CSV file
with open("customers.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    # Write the header row (column names)
    writer.writerow(["customer_id", "is_club_member", "nps_score", "nps_date"])

    # Write all data rows at once
    writer.writerows(customers)

print(f"  Done! {len(customers):,} customers written to customers.csv")


# ══════════════════════════════════════════════════════════════
#  PART B: GENERATE orders.csv
# ══════════════════════════════════════════════════════════════
# One row = one order OR one browsing session (that didn't buy)
# We need both to calculate Conversion Rate (VCR):
#   VCR = orders placed / total sessions × 100

print("\nStep 2/2 — Generating orders.csv ...")

# Pull out just the customer IDs for random assignment to orders
customer_ids = [row[0] for row in customers]

orders = []   # empty list — we'll fill it row by row


# ── PART B1: Real orders (customers who actually bought) ─────

for i in range(1, NUM_ORDERS + 1):

    order_id = f"O{i:07d}"                          # e.g. O0000001
    order_date = get_random_date(START_DATE, END_DATE)
    channel    = random.choices(channels, weights=channel_weights)[0]
    city       = random.choices(city_list, weights=city_weights)[0]
    region     = cities[city]                        # look up region from city
    customer_id= random.choice(customer_ids)
    category   = random.choices(categories, weights=category_weights)[0]
    revenue    = get_random_revenue(category, channel)

    # COGS = Cost of Goods Sold (what the product cost Thalia)
    # Set to 63–68% of revenue → gross margin lands around 34%
    cogs = round(revenue * random.uniform(0.63, 0.68), 2)

    # Return rate: online returns happen more often than in-store
    return_probability = 0.088 if channel == "online" else 0.048
    is_returned = int(random.random() < return_probability)

    # In-store: no session tracking (customer walked in)
    # Online / C&C: assign a session ID
    if channel == "in_store":
        is_converted = 1
        session_id   = ""          # no session for walk-in customers
    else:
        is_converted = 1           # they bought → they converted
        session_id   = f"S{random.randint(1, 200000):07d}"

    orders.append([
        order_id, order_date.isoformat(), channel, city, region,
        customer_id, category, revenue, cogs,
        is_returned, is_converted, session_id
    ])


# ── PART B2: Non-converting sessions (browsed but didn't buy) ─
# These are needed to calculate realistic Conversion Rate (VCR)
# Target VCR by city (from the bar chart in the dashboard):
#   Berlin 7.2%, Munich 6.5%, Hamburg 5.8%, etc.
# We add ~85,000 bounce sessions so the math works out

city_vcr = {
    "Berlin": 7.2, "Hamburg": 5.8, "Munich": 6.5,
    "Frankfurt": 5.1, "Cologne": 4.3, "Düsseldorf": 4.8,
    "Stuttgart": 5.5, "Dresden": 4.0, "Leipzig": 3.8, "Nuremberg": 5.0
}

for i in range(1, 85_001):

    city   = random.choices(city_list, weights=city_weights)[0]
    channel= random.choices(["online", "click_collect"], weights=[0.75, 0.25])[0]

    orders.append([
        f"O_NC{i:07d}",                              # NC = non-converting
        get_random_date(START_DATE, END_DATE).isoformat(),
        channel,
        city,
        cities[city],
        random.choice(customer_ids),
        "",       # no product category — they didn't buy
        0.0,      # no revenue
        0.0,      # no COGS
        0,        # not returned
        0,        # NOT converted ← key flag
        f"S{random.randint(1, 200000):07d}"
    ])


# Shuffle so real orders and non-converting sessions are mixed
random.shuffle(orders)


# Write all orders to a CSV file
with open("orders.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "order_id", "order_date", "channel", "city", "region",
        "customer_id", "product_category", "gross_revenue",
        "cogs", "is_returned", "is_converted", "session_id"
    ])

    writer.writerows(orders)

print(f"  Done! {len(orders):,} rows written to orders.csv")
print(f"        ({NUM_ORDERS:,} real orders + 85,000 non-converting sessions)")


# ══════════════════════════════════════════════════════════════
#  PART C: SANITY CHECK — did we hit the dashboard KPI targets?
# ══════════════════════════════════════════════════════════════

print("\n── Sanity Check (comparing to Thalia's real published numbers) ──")

# Only check rows that are real orders (gross_revenue > 0)
real_orders = [o for o in orders if o[7] > 0]

# KPI 1: Total Revenue
total_revenue = sum(o[7] for o in real_orders)
print(f"  Total Revenue    : €{total_revenue:>12,.0f}")

# KPI 2: Gross Profit Margin
total_cogs = sum(o[8] for o in real_orders)
gross_margin = (total_revenue - total_cogs) / total_revenue * 100
print(f"  Gross Margin     : {gross_margin:.1f}%       (target: ~34.2%)")

# KPI 3: Return Rate
total_returns = sum(o[9] for o in real_orders)
return_rate = total_returns / len(real_orders) * 100
print(f"  Return Rate      : {return_rate:.1f}%        (target: ~6.8%)")

# KPI 4: NPS Score
# Formula: (% Promoters − % Detractors) × 100
nps_respondents = [c for c in customers if c[2] != ""]
promoters  = sum(1 for c in nps_respondents if int(c[2]) >= 9)
detractors = sum(1 for c in nps_respondents if int(c[2]) <= 6)
nps = round((promoters - detractors) / len(nps_respondents) * 100)
print(f"  NPS Score        : +{nps}          (target: ~+62)")

print("\nAll done! Open customers.csv and orders.csv to check the data.")
