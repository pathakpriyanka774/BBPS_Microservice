## 🚀 Biller CSV Upload - Quick Start

### 1. Prepare Your CSV File

Create `billers.csv`:
```csv
blr_id,blr_name,blr_category_name,blr_coverage
BLR001,Electric Company,Electricity,Nationwide
BLR002,Water Board,Water,State-wide
BLR003,Gas Provider,Gas,Regional
```

### 2. Upload via API

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/api/v1/biller-management/upload-csv" \
  -F "file=@billers.csv"
```

**Using Python:**
```python
import requests

url = "http://localhost:8000/api/v1/biller-management/upload-csv"
files = {'file': open('billers.csv', 'rb')}
response = requests.post(url, files=files)
print(response.json())
```

**Using Postman:**
1. Method: `POST`
2. URL: `http://localhost:8000/api/v1/biller-management/upload-csv`
3. Body: `form-data`
4. Key: `file` (type: File)
5. Value: Select your CSV file

### 3. Check Results

```bash
# Get uploaded billers
curl "http://localhost:8000/api/v1/biller-management/billers"

# Get categories
curl "http://localhost:8000/api/v1/biller-management/categories"

# Get statistics
curl "http://localhost:8000/api/v1/biller-management/stats"
```

### 4. What Happens?

✅ **New Billers** → Added with `is_active=TRUE`
✅ **Existing Billers** → Updated with `is_active=TRUE`
✅ **Missing Billers** → Set `is_active=FALSE`
✅ **Categories** → Auto-created if new

### 5. Response Example

```json
{
  "success": true,
  "message": "Successfully processed 3 billers from CSV",
  "billers_added": 2,
  "billers_updated": 1,
  "billers_deactivated": 0,
  "total_active_billers": 3,
  "processing_time": 0.123
}
```

### 6. Toggle Biller Status

```bash
# Deactivate a biller
curl -X POST "http://localhost:8000/api/v1/biller-management/billers/BLR001/toggle-active"

# Response
{
  "success": true,
  "blr_id": "BLR001",
  "is_active": false,
  "message": "Biller deactivated"
}
```

---

**That's it!** Your billers are now uploaded and managed automatically! 🎉

See [BILLER_CSV_UPLOAD_GUIDE.md](BILLER_CSV_UPLOAD_GUIDE.md) for complete documentation.
