# Construction Operations Automation Platform

End-to-end workflow system for construction and maintenance operations built on Airtable + n8n.

## Features
- **PDF Estimate Intake**: Automatically extract line items, contractor info, and amounts from PDF estimates
- **7-Stage Workflow Board**: Track deficiencies from identification through invoicing with drag-to-advance
- **Dashboard**: Real-time metrics -- open deficiencies, pending estimates, overdue items, aging alerts
- **Subcontractor Portal**: Photo uploads, completion notes, sign-off
- **Excel Reports**: Filtered exports by date range, stage, or contractor
- **Outlook Integration**: Pre-filled draft emails (never auto-sends)

## Architecture
```
Email (Outlook) --> n8n Webhook --> PDF Parser --> Airtable (records)
                                                       |
                                          7-Stage Workflow Board
                                                       |
                                    +------------------+------------------+
                                    |                  |                  |
                              Subcontractor       Outlook Drafts    Excel Reports
                              Photo Portal       (pre-filled)      (on-demand)
```

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tech Stack
- **UI**: Streamlit
- **Backend**: Airtable (database + views)
- **Automation**: n8n (email monitoring, PDF parsing, notifications)
- **Data Processing**: pandas, openpyxl
- **Visualization**: Plotly
