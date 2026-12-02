# Scholarship Eligibility Tracker

A reconstructed, runnable Django project based on the functionality and requirements discussed in the ChatGPT conversation.

## Included
- Student registration, login and logout
- Student profile with education level and education status
- Active scholarship listing and detail pages
- Eligibility checking with AJAX
- Data Science related-course matching for BCA, Computer Science and Data Science backgrounds
- Application submission with mandatory admission-proof upload
- PDF/JPG/JPEG/PNG upload validation (5 MB maximum)
- Student application tracking and additional supporting-document uploads
- Staff dashboard, application review, search/filter, pagination and CSV export
- Dashboard charts

## Run on Windows
Open a terminal in this folder, then run:

```powershell
py -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py makemigrations portal
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

Admin: http://127.0.0.1:8000/staff/dashboard/

## Important
This is a fresh reconstruction, not a copy of the local project folder. It does not contain your existing SQLite database, student accounts, scholarship records, uploaded documents, or any unshared custom styling/data. Create a superuser and add scholarship records through Django admin after migrating.

For Data Science scholarship records, set `Eligible course` to a value containing `Data Science` (for example, `MSc Data Science`). BCA, Bachelor of Computer Applications, Computer Science and Data Science course names are treated as related for Data Science-targeted scholarships only. All other eligibility criteria still apply.

Admission proof is uploaded at application submission and is reviewed by staff; the app does not automatically authenticate the document.


## Document upload flow (updated)

- Students upload identity proof in their Student Profile. The file can be retained and reused; students do not need to upload it again on each application.
- For Master's scholarships, the final application asks only for the Master's course admit card.
- For Bachelor's scholarships, the Bachelor's marks card and identity proof are taken from the saved profile; the final application page does not ask for additional uploads.
- Rejected applications remain visible in My Applications with the administrator's rejection remarks and do not block a new application.
