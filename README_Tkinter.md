# Street Light Fault Reporting System (Tkinter + MySQL)

Minimal beginner-friendly app using **Tkinter only** for UI, connected to **MySQL** for storage and **Matplotlib** for analytics charts.

## 1) Install Dependencies
```powershell
pip install -r requirements_tkinter.txt
```

## 2) Configure MySQL Connection
Set environment variables in PowerShell (change values as needed):
```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="streetlight_db"
$env:DB_PORT="3306"
```

If you use the default MySQL settings (host `localhost`, user `root`), only set `DB_PASSWORD`.

## 3) Run the App
```powershell
python streetlight_tkinter.py
```

On startup, the app will:
1. Create `streetlight_db` (if missing)
2. Create tables (`users`, `admins`, `complaints`)
3. Insert sample dummy records if the tables are empty

## 4) Dummy Logins
- User: `demo.user@example.com` / `demo123`
- Admin: `admin@example.com` / `admin123`

## Screens
- Login (User/Admin)
- User Registration
- User Dashboard (submit complaint + view table)
- Admin Dashboard (view all + update status)
- Analytics (Pie: Pending vs Resolved, Bar: complaints per location)

