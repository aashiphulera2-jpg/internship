# Myntra E-Commerce Data Cleaning & Analysis Pipeline

This repository contains a Python-based data cleaning, preprocessing, and analysis pipeline for processing large-scale e-commerce product catalogs (such as Myntra datasets). The codebase identifies missing metrics, handles schema variations, filters low-quality entries, and generates engineered statistical variables to output a downstream-ready analysis artifact.

## 📊 Dataset Breakdown

The pipeline processes an e-commerce catalog featuring **24 original feature attributes**, covering metadata, pricing variations, customer engagement metrics, and seller structures:

| Feature Category | Description / Specific Columns |
| :--- | :--- |
| **Identifiers & Categories** | `product_id`, `title`, `product_description`, `category`, `breadcrumbs` |
| **Pricing & Marketplace** | `initial_price`, `discount`, `final_price`, `currency`, `seller_name`, `seller_information` |
| **Customer Engagement** | `rating`, `ratings_count`, `amount_of_stars`, `what_customers_said` |
| **Product Attributes** | `sizes`, `images`, `videos`, `variations`, `product_details`, `product_specifications` |
| **Offers & Logistics** | `delivery_options`, `best_offer`, `more_offers` |

---

## ⚙️ Data Pipeline Architecture

The implementation performs a comprehensive end-to-end extraction and cleanup pipeline across the following stages:

1. **Ingestion & Structural Validation**: Loads raw dataset records from local archival storage (`archive/Combined_dataset.csv`) into memory using Pandas, validating schema integrity, dimensionality traits, and underlying numeric distributions.
2. **Imputation & Data Scrubbing**:
   * Scans for incomplete elements across sparse properties.
   * Leverages numerical column averages (means) to fill target gaps dynamically.
   * Aggressively prunes lingering invalid cells to yield 100% data completion across features.
3. **Deduplication Defenses**: Validates primary transaction layers and strips redundant duplicate rows to preserve mathematical uniqueness.
4. **Feature Engineering**: Calculates custom data properties (e.g., compounding engineered elements like `total_amount` derived from data feature matrix arrays) to aid downstream calculations.
5. **Reporting**: Generates a runtime audit log tracking modifications, structural column counts, and summary statistics before writing clean records to storage.

---

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.8+ installed along with the required core analysis libraries:
```bash
pip install pandas numpy jupyter