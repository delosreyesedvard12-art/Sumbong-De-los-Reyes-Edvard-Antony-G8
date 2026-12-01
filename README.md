Sumbong: A Safe and Secure Way to Report School Incidents
​Sumbong is a web-based school incident reporting and campus safety platform built with Django and PostgreSQL (Supabase). It provides students with a confidential, structured way to report bullying, harassment, safety hazards, and campus incidents, while giving authorized Faculty/Staff, Security Personnel, and System Administrators an auditable workflow to review, track, and resolve reports.
​Implemented Features
​Increment 1: Account & Role-Based Access Control (Standard Features)
​User Registration & Authentication: Custom user model (accounts.CustomUser) supporting institutional ID numbers, email validation, login, and logout.
​Role-Based Access Control (RBAC): Dedicated role routing and permission enforcement for Student, Faculty / Staff, Security Personnel, and System Administrator.
​Role-Based Dashboards & Profile Management: Tailored dashboards per role and editable user profiles.
​Increment 2: Incident Reporting & Review Management (Core Feature Vertical Slice)
​Incident Submission (Create): Students can file detailed incident reports specifying title, active category, campus location, date/time, urgency level (Low, Medium, High, Critical), a detailed narrative (minimum 20 characters), an optional anonymous reporting toggle, and optional evidence file uploads (JPG, JPEG, PNG, or PDF up to 10 MB).
​Report Tracking & Review Queue (Read): Students can view and track the status of their own filed reports (Submitted, Under Review, Escalated, Resolved, Dismissed). Faculty, Security, and Admin roles access a centralized review queue with status and urgency filters.
​Report Editing & Staff Review Updates (Update): Students can edit their own reports while they are still active (not locked as Resolved or Dismissed). Reviewers can update report status, urgency, assigned staff member, and response notes.
​Report Withdrawal / Deletion (Delete): Students can withdraw/delete their own reports while still in Submitted status; System Administrators retain full administrative management.
​Privacy & Business Rule Enforcement: Masks reporter identities as Anonymous in non-admin review views when anonymous reporting is selected, while preserving database audit links.
​Tech Stack
​Backend: Python 3, Django 5.x
​Database: PostgreSQL (Supabase)
​Frontend: Django Templates, Bootstrap 5 (CDN)
​Media / File Handling: Django FileField (Pillow for image handling)
