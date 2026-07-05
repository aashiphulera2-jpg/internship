# Superstore Sales Analysis

SQL analysis of the Superstore dataset using Subqueries, CTEs, and Window Functions.

## Files

- `superstore_analysis.sql` — Full SQL script (table setup, all queries, mini project)
- `results.txt` — Query output

## Setup

1. Imported the Superstore dataset (9,994 rows) into `superstore_raw`
2. Created three normalized tables from it: `customers`, `products`, `orders`
3. Populated each using `SELECT DISTINCT`

Final row counts: `customers` — 793, `products` — 1,862, `orders` — 9,993

## Queries

- Orders above average sales (Subquery)
- Highest sales order per customer (Subquery)
- Total sales per customer (CTE)
- Customers with above-average total sales (CTE + Subquery)
- Rank customers by total sales (Window Function)
- Row numbers for each order within a customer (Window Function + PARTITION BY)
- Top 3 customers by total sales (Window Function)
- Final combined query: Customer Name, Total Sales, Rank (JOIN + CTE + Window Function)

## Mini Project

- Top 5 customers
- Bottom 5 customers
- Customers with only one order
- Customers with above-average sales
- Highest order value per customer

## Tools

MySQL 8.0, MySQL Workbench
