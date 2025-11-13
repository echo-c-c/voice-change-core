# RVC Index File Support - Quick Reference

## What's New

This update adds complete support for **RVC Index files** (`.index`) in the Voice Changer system:

- ✅ Admin backend can upload index files
- ✅ License server can serve index files
- ✅ Client automatically syncs and downloads index files
- ✅ RVC Pipeline automatically loads and uses index files

## Files Modified

### 1. Database Migration
- `database_migration_add_index_field.sql` - Adds `index_filename` column to `models` table

### 2. Admin Backend (`admin_server111/`)
- `app.py`:
  - `/admin/api/models/upload` - Accepts optional `indexFile` upload
  - `/admin/api/models/index/{slot_index}` - Download index file
  - `/admin/api/models` - Returns `index_filename` and `index_url`

### 3. License Server (`licence_server/`)
- `core/model_api.py`:
  - `/api/v1/models/list` - Includes `index_filename` in response
  - `/api/v1/models/download/{slot_index}?file_type=index` - Download index file
  - `/api/v1/models/info/{slot_index}` - Includes `index_filename`

### 4. Core Server (`server/`)
- `model_sync.py`:
  - `_download_model()` - Downloads index files if available
  - Displays progress during index file download

## Deployment Steps

### Step 1: Database Migration
```bash
mysql -u root -p voice_changer_license < database_migration_add_index_field.sql
```

### Step 2: Update License Server
```bash
# Upload modified files to server
scp licence_server/core/model_api.py root@server:/path/to/licence_server/core/
# Restart service
systemctl restart licence_server
```

### Step 3: Update Admin Backend
```bash
# Upload modified files to server
scp admin_server111/app.py root@server:/path/to/admin_server111/
# Restart service
systemctl restart admin_server
```

### Step 4: Client Auto-Update
Clients will automatically sync index files on next startup. No manual action required.

## Usage

### Upload Model with Index (Admin)

Via Web UI:
1. Login to admin backend
2. Go to Model Management
3. Fill form and select:
   - Model file (`.onnx` or `.pth`)
   - **Index file** (`.index`) ← NEW!
   - Thumbnail (optional)
4. Click Upload

### Auto-Sync (Client)

Client will automatically:
1. Fetch remote model list (includes `index_filename`)
2. Download index files for new/updated models
3. Save to `model_dir/{slot_index}/xxx.index`
4. Load via RVC Pipeline using FAISS

Check logs:
```
Downloading index file: added_IVF512_Flat_nprobe_1_v2.index
Index progress: 100.0%
✓ Index file downloaded
```

## Technical Details

### File Structure
```
models/
├── 1/
│   ├── model.onnx              (Model file)
│   ├── added_IVF512.index      (Index file) ← NEW!
│   ├── thumbnail.png           (Thumbnail)
│   └── params.json             (Config)
```

### params.json Format
```json
{
    "slotIndex": 1,
    "voiceChangerType": "RVC",
    "name": "Model Name",
    "modelFile": "model.onnx",
    "indexFile": "added_IVF512.index",  ← NEW!
    "iconFile": "thumbnail.png"
}
```

### Database Schema
```sql
ALTER TABLE models
ADD COLUMN index_filename VARCHAR(255) DEFAULT NULL
COMMENT 'Index file for RVC feature retrieval'
AFTER model_filename;
```

## Benefits

### For Admins
- Easy index file management via web UI
- Optional feature (backward compatible)
- Automatic distribution to clients

### For Users
- Better voice quality and similarity
- Automatic sync on startup
- Adjustable index ratio (0-1) via UI
- No manual configuration needed

## What is an Index File?

In RVC (Retrieval-based Voice Conversion), index files:
- Use FAISS vector search for similar voice features
- Significantly improve voice quality and similarity
- Controlled by `indexRatio` parameter (0=off, 1=max)

**Simply put**: Models with index files sound better!

## Troubleshooting

### Index file not downloaded
```bash
# Check remote model list
curl "http://server:8000/api/v1/models/list?machine_id=xxx"

# Manual sync
python server/model_sync.py http://server:8000 machine_id
```

### Index load failed
```bash
# Install faiss
pip install faiss-cpu

# Re-download
rm model_dir/1/*.index
python server/model_sync.py http://server:8000 machine_id
```

## Documentation

See `INDEX_FILE_FEATURE_DEPLOYMENT_GUIDE.md` for complete documentation (Chinese).

---

**Version**: v1.0
**Date**: 2025-11-07
**Author**: Claude Code
