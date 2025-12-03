# Ultra-Fast Biller Search API Documentation

## Overview
This document describes the optimized biller search endpoints that provide instant search results using database indexing, caching, and query optimization techniques.

---

## Search Endpoints

### 1. **Fast Multi-Mode Search** (Recommended)
**Endpoint:** `GET /billers/search/fast`

**Description:** Most versatile search endpoint with multiple search modes.

**Query Parameters:**
- `q` (required): Search query (min 1 character)
- `search_field` (optional): Specific field to search
  - `id` - Search by biller ID only (fastest)
  - `name` - Search by biller name
  - `alias` - Search by alias name
  - `category` - Search by category
  - `coverage` - Search by coverage area
  - Leave empty for **universal search** (searches all fields)
- `category` (optional): Filter results by category
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Results per page (default: 50, max: 500)

**Examples:**
```bash
# Universal search
GET /billers/search/fast?q=Electricity

# Search by ID only (fastest)
GET /billers/search/fast?q=BBPS001&search_field=id

# Search by name
GET /billers/search/fast?q=Electric&search_field=name

# Search by category with filter
GET /billers/search/fast?q=Electricity&search_field=category&category=Electricity

# Search with pagination
GET /billers/search/fast?q=Water&skip=0&limit=20
```

**Response:**
```json
{
  "count": 5,
  "search_field": "universal",
  "results": [
    {
      "blr_id": "BBPS001",
      "blr_name": "Electricity Board",
      "blr_alias_name": "EB",
      "blr_category_name": "Electricity",
      "blr_coverage": "IND"
    }
  ]
}
```

---

### 2. **Exact ID Lookup** (Fastest - O(1))
**Endpoint:** `GET /billers/search/exact/{biller_id}`

**Description:** Ultra-fast exact biller ID lookup using primary key index. **Fastest possible query.**

**Path Parameters:**
- `biller_id` (required): Exact biller ID

**Performance:** O(1) complexity, cached for 10 minutes

**Example:**
```bash
GET /billers/search/exact/BBPS001
```

**Response:**
```json
{
  "blr_id": "BBPS001",
  "blr_name": "Electricity Board",
  "blr_alias_name": "EB",
  "blr_category_name": "Electricity",
  "blr_coverage": "IND"
}
```

---

### 3. **Autocomplete** (Lightning Fast)
**Endpoint:** `GET /billers/search/autocomplete`

**Description:** Real-time search suggestions as users type. Optimized for instant response.

**Query Parameters:**
- `q` (required): Search query (min 2 characters)
- `field` (optional): Field to search - `name` (default) or `id`
- `limit` (optional): Max suggestions (default: 10, max: 50)

**Performance:** Sub-100ms response, cached for 5 minutes

**Examples:**
```bash
# Name autocomplete
GET /billers/search/autocomplete?q=Ele

# ID autocomplete
GET /billers/search/autocomplete?q=BBPS&field=id

# Limit suggestions
GET /billers/search/autocomplete?q=Water&limit=5
```

**Response:**
```json
{
  "count": 3,
  "suggestions": [
    {
      "blr_id": "BBPS001",
      "blr_name": "Electricity Board",
      "blr_category_name": "Electricity"
    }
  ]
}
```

---

### 4. **Bulk Search**
**Endpoint:** `POST /billers/search/bulk`

**Description:** Fetch multiple billers in a single optimized query.

**Request Body:**
```json
{
  "biller_ids": ["BBPS001", "BBPS002", "BBPS003"]
}
```

**Limits:** Maximum 100 biller IDs per request

**Performance:** Single database query using IN clause with primary key index

**Example:**
```bash
POST /billers/search/bulk
Content-Type: application/json

{
  "biller_ids": ["BBPS001", "BBPS002", "BBPS003"]
}
```

**Response:**
```json
{
  "requested": 3,
  "found": 3,
  "results": [
    {
      "blr_id": "BBPS001",
      "blr_name": "Electricity Board",
      "blr_alias_name": "EB",
      "blr_category_name": "Electricity",
      "blr_coverage": "IND"
    }
  ]
}
```

---

### 5. **Legacy Search** (Backward Compatible)
**Endpoint:** `GET /billers/search`

**Description:** Original search endpoint (kept for backward compatibility).

**Query Parameters:**
- `q` (required): Search query (min 2 characters)
- `category` (optional): Filter by category
- `skip` (optional): Pagination offset
- `limit` (optional): Results per page

---

## Performance Optimization Techniques

### 1. **Database Indexing**
- **Primary Key Index** on `blr_id` → O(1) lookups
- **Index** on `blr_name` (ix_biller_name_search) → Fast name searches
- **Composite Index** on `(blr_category_name, blr_name)` → Fast category queries

### 2. **Query Optimization**
- Prefix matching (`ILIKE 'term%'`) leverages indexes
- Direct primary key lookups for exact matches
- Limited result sets (LIMIT clause) for instant response
- Optimized ORDER BY using indexed columns

### 3. **Caching Strategy**
- Autocomplete: **5 minutes** cache
- Exact ID lookup: **10 minutes** cache
- Category lists: **10 minutes** cache
- Full biller lists: **5 minutes** cache

### 4. **Async Operations**
- Non-blocking database queries using AsyncSession
- Multiple concurrent requests handled efficiently

---

## Performance Benchmarks (Expected)

| Endpoint | Avg Response Time | Use Case |
|----------|------------------|----------|
| Exact ID Lookup | < 10ms | Known biller ID |
| Autocomplete | < 50ms | Real-time suggestions |
| Fast Search (field-specific) | < 100ms | Targeted search |
| Fast Search (universal) | < 200ms | General search |
| Bulk Search (100 IDs) | < 150ms | Batch operations |

---

## Additional Optimization Recommendations

### PostgreSQL Full-Text Search (Optional)
For even faster text searches, add GIN indexes:

```sql
-- Full-text search index
CREATE INDEX idx_biller_name_gin ON billers
USING gin(to_tsvector('english', blr_name));

-- Trigram index for fuzzy matching
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_biller_name_trgm ON billers
USING gin(blr_name gin_trgm_ops);
```

### Query Performance Monitoring
```sql
-- Enable slow query logging
SET log_min_duration_statement = 100;  -- Log queries > 100ms

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM billers WHERE blr_name ILIKE 'Elect%';
```

---

## Best Practices

### When to Use Each Endpoint

1. **Use `/search/exact/{id}`** when:
   - You know the exact biller ID
   - Need instant lookup (fastest)

2. **Use `/search/autocomplete`** when:
   - Building search-as-you-type UI
   - Need quick suggestions (< 50ms)

3. **Use `/search/fast`** when:
   - Need flexible search across fields
   - Want to search specific fields only
   - Building advanced search UI

4. **Use `/search/bulk`** when:
   - Need to fetch multiple billers
   - Batch processing operations

5. **Use `/search`** (legacy) when:
   - Maintaining backward compatibility
   - Simple name-based searches

---

## Error Handling

### 404 Not Found
```json
{
  "detail": "Biller BBPS999 not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Maximum 100 biller IDs allowed per bulk search"
}
```

---

## Testing the API

### Quick Test Script (using curl)

```bash
# Test autocomplete
curl "http://localhost:8000/billers/search/autocomplete?q=Ele"

# Test exact lookup
curl "http://localhost:8000/billers/search/exact/BBPS001"

# Test fast search
curl "http://localhost:8000/billers/search/fast?q=Electricity&search_field=name"

# Test bulk search
curl -X POST "http://localhost:8000/billers/search/bulk" \
  -H "Content-Type: application/json" \
  -d '{"biller_ids": ["BBPS001", "BBPS002"]}'
```

---

## Summary

The new search endpoints provide:
- ✅ **Instant results** (< 100ms for most queries)
- ✅ **Multiple search modes** (universal, field-specific, exact, bulk)
- ✅ **Smart caching** (reduces database load)
- ✅ **Database optimization** (leverages indexes)
- ✅ **Scalable** (async operations)
- ✅ **Flexible** (pagination, filtering, sorting)

Choose the appropriate endpoint based on your use case for optimal performance!
