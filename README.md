# 🛒 Multi-Page E-Commerce Catalog Scraper

A modular Python web scraping pipeline built to extract product listings across paginated e-commerce storefronts, normalize pricing and stock availability, deduplicate entries, and export structured CSV datasets.

## ✨ Key Features
- **Automated Pagination Traversal:** Automatically follows `Next` page links up to a configurable page limit.
- **Retry & Backoff Handling:** Recovers gracefully from transient network drops or HTTP timeouts.
- **Data Normalization & Deduplication:** Cleans currency strings into typed floats, maps star ratings to integers, resolves relative URLs, and filters duplicate SKUs in memory.
- **Clean CSV Export:** Outputs UTF-8 encoded, analysis-ready CSV files compatible with Excel, Pandas, and SQL imports.

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
