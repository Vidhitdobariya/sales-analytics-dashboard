-- Step 1: Select our database (tells MySQL "work inside this folder")
USE thalia_dashboard;

-- Step 2: Create the customers table
-- Each line is one column with its data type and rules
CREATE TABLE customers (
    customer_id    VARCHAR(10)  PRIMARY KEY,  -- unique ID like C000001, cannot be empty
    is_club_member TINYINT      NOT NULL,      -- 1 = member, 0 = not member
    nps_score      TINYINT      NULL,          -- 0 to 10, NULL means didn't fill survey
    nps_date       DATE         NULL           -- date they filled survey, NULL if they didn't
);

-- Step 3: Create the orders table
CREATE TABLE orders (
    order_id         VARCHAR(15)    PRIMARY KEY,  -- unique ID like O0000001
    order_date       DATE           NOT NULL,      -- date of order
    channel          VARCHAR(15)    NOT NULL,      -- online / in_store / click_collect
    city             VARCHAR(20)    NOT NULL,      -- Berlin, Munich etc.
    region           VARCHAR(10)    NOT NULL,      -- North, South, East, West
    customer_id      VARCHAR(10)    NOT NULL,      -- links to customers table
    product_category VARCHAR(20)    NULL,          -- NULL for non-converting sessions
    gross_revenue    DECIMAL(10,2)  NOT NULL,      -- selling price in euros
    cogs             DECIMAL(10,2)  NOT NULL,      -- cost price in euros
    is_returned      TINYINT        NOT NULL,      -- 1 = returned, 0 = not returned
    is_converted     TINYINT        NOT NULL,      -- 1 = bought, 0 = just browsed
    session_id       VARCHAR(10)    NULL           -- NULL for in_store orders
);

-- Load customers data
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/customers.csv'
INTO TABLE customers
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS
(customer_id, is_club_member, @nps, @nps_date)
SET 
    nps_score = NULLIF(@nps, ''),
    nps_date  = NULLIF(@nps_date, '');
 
 -- Check how many duplicates exist
SELECT order_id, COUNT(*) as count
FROM orders
GROUP BY order_id
HAVING COUNT(*) > 1
LIMIT 10;
 
-- Clear the partially loaded data
TRUNCATE TABLE orders;

-- Now reload fresh
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/orders.csv'
INTO TABLE orders
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS
(order_id, order_date, channel, city, region, customer_id,
@category, gross_revenue, cogs, is_returned, is_converted, @session)
SET
    product_category = NULLIF(@category, ''),
    session_id       = NULLIF(@session, '');
    
    SELECT 'customers' as table_name, COUNT(*) as total_rows FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders;

-- Preview first 3 rows of each table
SELECT * FROM customers LIMIT 3;
SELECT * FROM orders LIMIT 3;

-- Quick KPI check
SELECT 
    ROUND(SUM(gross_revenue), 0)                              AS total_revenue,
    ROUND((SUM(gross_revenue) - SUM(cogs)) / SUM(gross_revenue) * 100, 1) AS gross_margin_pct,
    ROUND(SUM(is_returned) / COUNT(*) * 100, 1)               AS return_rate_pct
FROM orders
WHERE is_converted = 1;

-- Final check before Power BI
SELECT 'Total Customers'  AS check_name, COUNT(*) AS value FROM customers
UNION ALL
SELECT 'Club Members',     SUM(is_club_member) FROM customers
UNION ALL
SELECT 'NPS Respondents',  COUNT(*) FROM customers WHERE nps_score IS NOT NULL
UNION ALL
SELECT 'Total Orders',     COUNT(*) FROM orders
UNION ALL
SELECT 'Real Orders',      SUM(is_converted) FROM orders
UNION ALL
SELECT 'Non-Converting',   COUNT(*) FROM orders WHERE is_converted = 0
UNION ALL
SELECT 'Total Revenue',    ROUND(SUM(gross_revenue), 0) FROM orders
UNION ALL
SELECT 'Gross Margin %',   ROUND((SUM(gross_revenue)-SUM(cogs))/SUM(gross_revenue)*100,1) FROM orders WHERE is_converted=1
UNION ALL
SELECT 'Return Rate %',    ROUND(SUM(is_returned)/SUM(is_converted)*100,1) FROM orders;