# Lost & Found Portal

A web application built with Python Flask, SQLAlchemy, Flask-Login, and Bootstrap 5 designed to streamline lost and found item reporting, tracking, and claims.

---

## Key Features

- **Authentication & Security**: Secure user registration, password hashing using Werkzeug, login session management, and CSRF protection.
- **Lost & Found Reporting**: Create, edit, and delete lost/found reports with item image uploads.
- **Search & Filter**: Real-time filtering by category, location, status, and query matching.
- **Claim Processing Workflow**: Claim submission, owner review, notifications, and automated status updates (`Returned`).
- **Admin Management Panel**: Dashboard statistics, user administration, and content moderation capabilities.

---

## Project Structure

```text
LostFoundPortal/
├── app.py
├── config.py
├── extensions.py
├── models.py
├── forms.py
├── routes.py
├── requirements.txt
├── static/
│   ├── css/style.css
│   └── js/script.js
└── templates/
    ├── base.html
    ├── 404.html
    ├── 500.html
    ├── index.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── profile.html
    ├── items_list.html
    ├── item_detail.html
    ├── report_item.html
    ├── claim_requests.html
    └── admin/
        ├── admin_dashboard.html
        └── users.html