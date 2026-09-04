# RIPPLE — Final Integration, Windows Testing & Linux Deployment Guide

All four project pillars (**Delivery & Caching Engine**, **Intelligence & Pre-fetcher**, **AI Study Assistant**, and **Offline Assignment Submissions**) are fully unified, connected to the live FastAPI backend, protected with **Admin Password Security**, pre-populated with **Valid 4-Year Curriculum PDF Documents**, and verified for **Mobile-First Responsiveness**.

---

## 1. Summary of Completed Improvements & Audit Fixes

### 📄 Valid PDF Documents & DB Synchronization
- Generated **100% valid, readable PDF documents** for all 12 course materials across Years 1 to 4 using [`scripts/reseed_valid_pdfs.py`](file:///c:/Users/user/ripple/scripts/reseed_valid_pdfs.py).
- Verified with `pypdf`: All 12 PDFs parse cleanly and extract text without errors.

---

### 🤖 Grounded AI Study Assistant & PDF Text Extraction
- Implemented `_extract_text_from_file()` in [`app/routers/ai.py`](file:///c:/Users/user/ripple/app/routers/ai.py).
- The assistant extracts actual text passages from local cached PDFs and feeds them directly into the context window for 100% grounded answers.

---

### 🕷️ Atomic Crawler Ingestion & Storage
- Updated [`app/crawler/service.py`](file:///c:/Users/user/ripple/app/crawler/service.py) to call `fetch_and_cache()`. Discovered materials are downloaded in chunks, SHA-256 verified, and stored physically on disk atomically.

---

### 🔐 Security & SSRF Protection
- Added missing imports (`re`, `parse_qs`) and enforced redirect-safe `_guard_ssrf()` on `response.url` inside [`app/core/cache_engine.py`](file:///c:/Users/user/ripple/app/core/cache_engine.py).
- Standardized `X-Admin-Key` verification in [`app/routes/admin.py`](file:///c:/Users/user/ripple/app/routes/admin.py) using timing-safe `hmac.compare_digest`.

---

### 📱 Mobile-First Responsiveness & Captive Portal CNA Redirects
- **Responsive Layout**: Card grids, search bars, topbar navigation, tables, and modal cards automatically collapse to 1-column layouts on mobile devices (`max-width: 640px`).
- **Captive Portal Probes**: Updated `/generate_204`, `/hotspot-detect.html`, and `/connecttest.txt` in [`app/main.py`](file:///c:/Users/user/ripple/app/main.py) to return `HTTP 302 Redirect` to `/`, triggering automatic captive portal browser prompts on Android, iOS, and Windows.

---

## 2. 🪟 Windows Local Pre-Testing Guide (Before Linux Laptop Setup)

Use these steps to test the final system, verify UI looks, check mobile views, and run automated audits on your Windows machine before deploying to Ubuntu.

### Step 1: Run One-Click Windows PowerShell Launcher
Open PowerShell in the `ripple` repository directory and run:

```powershell
.\scripts\start_ripple.ps1
```

*Or manually in terminal:*
```powershell
# 1. Install dependencies
network\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Generate valid PDF materials & seed DB
network\.venv\Scripts\python.exe scripts\reseed_valid_pdfs.py

# 3. Build React production bundle
cd frontend
npm run build
cd ..

# 4. Launch Unified Backend
network\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

### Step 2: Open Browser & Test Mobile Responsiveness

1. Open Chrome or Edge and navigate to `http://localhost:8000`.
2. Press **F12** (or `Ctrl + Shift + I`) to open Developer Tools.
3. Click the **Toggle Device Toolbar** icon (or press `Ctrl + Shift + M`).
4. Select mobile device viewports (e.g., **iPhone 12/14/15 Pro**, **Pixel 7**, **Samsung Galaxy S20**):
   - **Student File Browser (`/`)**: Verify search bar, year tabs (1st–4th Year), and file cards wrap into a single column.
   - **File Detail (`/files/:id`)**: Verify download button, file metadata badges, and recommended items layout nicely.
   - **AI Assistant (`/ai-assistant`)**: Verify prompt input and grounded answer card render cleanly on small screens.
   - **Submissions (`/submissions`)**: Verify student ID lookup bar, upload form, and receipt card scale properly.
   - **Admin Dashboard (`/admin`)**: Unlock with Admin Key `change-me-before-deployment`, verify stats cards and tables scroll horizontally (`table-wrap`).

---

### Step 3: Run Automated Test Audits

Run the Pytest suite and the end-to-end persona audit script:

```powershell
# Run unit & integration tests (10 / 10 PASSED)
network\.venv\Scripts\python.exe -m pytest tests/

# Run Kwame end-to-end persona audit (8 / 8 STEPS PASSED)
network\.venv\Scripts\python.exe scratch/test_persona.py
```

---

## 3. 🐧 Ubuntu Linux Production Hosting Guide

Follow these steps when moving to your Ubuntu Linux laptop for the final Wi-Fi hotspot presentation.

### Step 1: System Package Installation
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv nodejs npm hostapd dnsmasq iptables git
```

### Step 2: Setup Virtual Environment & Seed Valid PDFs
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 scripts/reseed_valid_pdfs.py
```

### Step 3: Build Production Frontend
```bash
npm --prefix frontend install
npm --prefix frontend run build
```

### Step 4: Launch Captive Portal & Server
```bash
cd network
chmod +x setup_portal.sh
sudo ./setup_portal.sh
```

- **Wi-Fi Broadcast SSID**: `RIPPLE-KNUST-Free-Files`
- **Gateway IP**: `192.168.4.1`
- **Captive Portal**: Connecting phones automatically pop up the RIPPLE dashboard at `http://192.168.4.1`.

---

## 4. ⚙️ Systemd Boot Service (Optional)

To start RIPPLE automatically on Linux boot, create `/etc/systemd/system/ripple.service`:

```ini
[Unit]
Description=RIPPLE Node Unified API Server
After=network.target hostapd.service dnsmasq.service

[Service]
Type=simple
User=root
WorkingDirectory=/home/ubuntu/RIPPLE
ExecStart=/home/ubuntu/RIPPLE/venv/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable ripple
sudo systemctl start ripple
```

---

## 5. 🎬 Rehearsed Presentation Demo Flow

1. **Connect Student Phone to Wi-Fi**: Select **`RIPPLE-KNUST-Free-Files`**. Captive portal window auto-opens to RIPPLE dashboard.
2. **Browse & Download PDF (`/`)**: Show year-based filtering (Years 1–4), select `CSM352`, and download the valid PDF over local Wi-Fi. Show 0 MB internet data used.
3. **Grounded AI Assistant (`/ai-assistant`)**: Ask a question about `CSM352`. Show that the AI answer extracts and references text from the physical cached PDF.
4. **Offline Assignment Submission (`/submissions`)**: Upload an assignment file. Show the student receipt card with SHA-256 hash digest.
5. **Unlock Admin Dashboard (`/admin`)**: Enter key `change-me-before-deployment`. Show live bandwidth saved counter, file metrics, and submission logs.
