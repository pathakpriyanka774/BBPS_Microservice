# Biller CSV Upload - Complete Guide

## 🎯 Overview

The Biller Management system allows you to upload billers via CSV with automatic category management and is_active tracking.

## 📋 Features

✅ **CSV Upload** - Upload billers in bulk
✅ **Category Management** - Automatic category creation and association
✅ **Active Status Tracking** - Mark billers as active/inactive
✅ **Bulk Updates** - Update existing billers efficiently
✅ **Auto-Deactivation** - Deactivate billers not in CSV (optional)
✅ **Async Operations** - Ultra-fast processing with PostgreSQL
✅ **Error Handling** - Detailed error reporting

## 🗂️ New Database Schema

### Categories Table
```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    category_name VARCHAR(255) UNIQUE NOT NULL,
    category_code VARCHAR(50) UNIQUE,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE INDEX ix_category_name ON categories(category_name);
CREATE INDEX ix_category_active ON categories(is_active, category_name);
```

### Billers Table (Updated)
```sql
CREATE TABLE billers_v2 (
    id SERIAL PRIMARY KEY,
    blr_id VARCHAR(50) UNIQUE NOT NULL,
    blr_name VARCHAR(255) NOT NULL,
    category_id INTEGER REFERENCES categories(id),
    blr_coverage VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    last_synced_at TIMESTAMP
);

CREATE INDEX ix_biller_id ON billers_v2(blr_id);
CREATE INDEX ix_biller_category_active ON billers_v2(category_id, is_active, blr_name);
```

## 📄 CSV File Format

### Required Columns

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `blr_id` | String | ✅ Yes | Unique biller identifier |
| `blr_name` | String | ✅ Yes | Biller name |
| `blr_category_name` | String | ✅ Yes | Category name |
| `blr_coverage` | String | ❌ No | Coverage area |

### Sample CSV

```csv
blr_id,blr_name,blr_category_name,blr_coverage
BLR001,State Electricity Board,Electricity,Nationwide
BLR002,City Water Supply,Water,State-wide
BLR003,Gas Distribution Company,Gas,Regional
BLR004,Telecom Provider A,Telecom,Nationwide
BLR005,Cable TV Services,DTH,State-wide
```

### CSV Rules

✅ **Header Row Required** - First row must contain column names
✅ **UTF-8 Encoding** - File must be UTF-8 encoded
✅ **No Empty Rows** - Skip empty rows
✅ **Unique IDs** - `blr_id` must be unique across the CSV
✅ **Trim Whitespace** - Leading/trailing spaces are automatically trimmed

## 🚀 API Endpoints

### 1. Upload Billers CSV

**Endpoint**: `POST /api/v1/biller-management/upload-csv`

**Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/biller-management/upload-csv?deactivate_missing=true" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@billers.csv"
```

**Parameters**:
- `file` (required): CSV file
- `deactivate_missing` (optional, default: true): Deactivate billers not in CSV

**Response**:
```json
{
  "success": true,
  "message": "Successfully processed 15 billers from CSV",
  "statistics": {
    "total_rows_in_csv": 15,
    "valid_rows": 15,
    "invalid_rows": 0,
    "unique_categories": 8
  },
  "categories_processed": [
    "Electricity",
    "Water",
    "Gas",
    "Telecom",
    "DTH",
    "Education",
    "Healthcare",
    "Insurance"
  ],
  "billers_added": 10,
  "billers_updated": 5,
  "billers_deactivated": 3,
  "total_active_billers": 15,
  "errors": null,
  "processing_time": 0.456
}
```

### 2. Get All Billers

**Endpoint**: `GET /api/v1/biller-management/billers`

**Request**:
```bash
curl "http://localhost:8000/api/v1/biller-management/billers?active_only=true&skip=0&limit=50"
```

**Parameters**:
- `active_only` (optional, default: true): Show only active billers
- `category_id` (optional): Filter by category ID
- `skip` (optional, default: 0): Pagination offset
- `limit` (optional, default: 100): Results per page

**Response**:
```json
{
  "success": true,
  "total": 100,
  "active": 95,
  "inactive": 5,
  "billers": [
    {
      "id": 1,
      "blr_id": "BLR001",
      "blr_name": "State Electricity Board",
      "category_id": 1,
      "category_name": "Electricity",
      "blr_coverage": "Nationwide",
      "is_active": true,
      "created_at": "2025-01-19T10:30:00",
      "updated_at": "2025-01-19T10:30:00"
    }
  ]
}
```

### 3. Get All Categories

**Endpoint**: `GET /api/v1/biller-management/categories`

**Request**:
```bash
curl "http://localhost:8000/api/v1/biller-management/categories?active_only=true"
```

**Response**:
```json
[
  {
    "id": 1,
    "category_name": "Electricity",
    "category_code": "ELECTRICITY",
    "description": null,
    "is_active": true,
    "created_at": "2025-01-19T10:30:00",
    "updated_at": "2025-01-19T10:30:00"
  }
]
```

### 4. Toggle Biller Active Status

**Endpoint**: `POST /api/v1/biller-management/billers/{blr_id}/toggle-active`

**Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/biller-management/billers/BLR001/toggle-active"
```

**Response**:
```json
{
  "success": true,
  "blr_id": "BLR001",
  "is_active": false,
  "message": "Biller deactivated"
}
```

### 5. Get Statistics

**Endpoint**: `GET /api/v1/biller-management/stats`

**Request**:
```bash
curl "http://localhost:8000/api/v1/biller-management/stats"
```

**Response**:
```json
{
  "total_billers": 100,
  "active_billers": 95,
  "inactive_billers": 5,
  "active_percentage": 95.0,
  "by_category": [
    {
      "category": "Electricity",
      "count": 25
    },
    {
      "category": "Water",
      "count": 20
    }
  ]
}
```

## 🔄 Upload Process Flow

```
1. Upload CSV File
   ↓
2. Validate File Format
   ↓
3. Parse CSV Rows
   ↓
4. Extract Unique Categories
   ↓
5. Create/Get Category IDs
   ↓
6. Identify New vs Existing Billers
   ↓
7. Bulk Insert New Billers (is_active=TRUE)
   ↓
8. Bulk Update Existing Billers (is_active=TRUE)
   ↓
9. Deactivate Missing Billers (is_active=FALSE)
   ↓
10. Commit Transaction
    ↓
11. Return Statistics
```

## ⚡ Performance Optimizations

### 1. Bulk Operations
```python
# Bulk insert instead of individual inserts
stmt = insert(Biller).values(billers_to_insert)
# Processes 1000 billers in ~100ms instead of ~5000ms
```

### 2. Composite Indexes
```sql
-- Fast category + active filtering
CREATE INDEX ix_biller_category_active ON billers_v2(category_id, is_active, blr_name);
```

### 3. Async Operations
```python
# Non-blocking database operations
result = await db.execute(query)
```

### 4. Connection Pooling
- Pool size: 20 connections
- Max overflow: 40 connections
- Handles burst uploads efficiently

## 🎯 Use Cases

### Use Case 1: Initial Data Load
```bash
# Upload initial set of billers
curl -X POST "http://localhost:8000/api/v1/biller-management/upload-csv?deactivate_missing=false" \
  -F "file=@initial_billers.csv"
```

### Use Case 2: Daily Sync
```bash
# Daily sync - deactivate removed billers
curl -X POST "http://localhost:8000/api/v1/biller-management/upload-csv?deactivate_missing=true" \
  -F "file=@daily_billers.csv"
```

### Use Case 3: Partial Update
```bash
# Update specific billers without affecting others
curl -X POST "http://localhost:8000/api/v1/biller-management/upload-csv?deactivate_missing=false" \
  -F "file=@update_subset.csv"
```

## 🛡️ Error Handling

### Common Errors

**1. Invalid CSV Format**
```json
{
  "detail": "CSV must contain columns: blr_id, blr_name, blr_category_name"
}
```

**2. Duplicate IDs in CSV**
```json
{
  "success": true,
  "errors": [
    "Row 10: Duplicate blr_id 'BLR001'"
  ]
}
```

**3. Missing Required Fields**
```json
{
  "success": true,
  "errors": [
    "Row 5: Missing required fields"
  ]
}
```

## 🔧 Integration Example (Python)

```python
import requests

# Upload CSV
url = "http://localhost:8000/api/v1/biller-management/upload-csv"
files = {'file': open('billers.csv', 'rb')}
params = {'deactivate_missing': True}

response = requests.post(url, files=files, params=params)
result = response.json()

print(f"Added: {result['billers_added']}")
print(f"Updated: {result['billers_updated']}")
print(f"Deactivated: {result['billers_deactivated']}")
print(f"Processing time: {result['processing_time']}s")
```

## 📊 Database Queries

### Get Active Billers by Category
```sql
SELECT b.blr_id, b.blr_name, c.category_name
FROM billers_v2 b
JOIN categories c ON b.category_id = c.id
WHERE b.is_active = TRUE
  AND c.category_name = 'Electricity'
ORDER BY b.blr_name;
```

### Get Inactive Billers
```sql
SELECT blr_id, blr_name, category_id, last_synced_at
FROM billers_v2
WHERE is_active = FALSE
ORDER BY last_synced_at DESC;
```

### Category Statistics
```sql
SELECT
    c.category_name,
    COUNT(CASE WHEN b.is_active THEN 1 END) as active_count,
    COUNT(CASE WHEN NOT b.is_active THEN 1 END) as inactive_count,
    COUNT(*) as total_count
FROM categories c
LEFT JOIN billers_v2 b ON c.id = b.category_id
GROUP BY c.category_name
ORDER BY total_count DESC;
```

## 🎉 Benefits

✅ **Fast Bulk Operations** - Process 1000+ billers in < 1 second
✅ **Automatic Category Management** - No manual category creation needed
✅ **Data Integrity** - Foreign key constraints ensure consistency
✅ **Easy Synchronization** - Upload new CSV to sync data
✅ **Audit Trail** - created_at, updated_at, last_synced_at timestamps
✅ **Flexible Filtering** - Query by active status, category, etc.

## 📝 Best Practices

1. **Regular Syncs** - Upload updated CSV daily/weekly
2. **Keep History** - Set `deactivate_missing=true` to mark removed billers
3. **Validate CSV** - Check CSV format before uploading
4. **Monitor Stats** - Use `/stats` endpoint to track changes
5. **Handle Errors** - Check `errors` field in response

---

**Ready to upload billers!** 🚀

For questions or issues, check the API documentation at `/docs`
