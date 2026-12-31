# Hotel Booking Dashboard

## Install
    python -m pip install -r requirements.txt

## Run
    python -m streamlit run app.py

## Dataset
- File: data/hotel_bookings.csv
- Source: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
- Original paper: Antonio, de Almeida and Nunes, "Hotel booking demand datasets", Data in Brief, 2019
- License: CC BY 4.0

## Cleaning
- Missing values: children = 0, country = Unknown, agent/company = 0 (no agent or company recorded)
- Removed negative or extreme price (adr) rows and bookings with zero guests (119,390 -> 119,208 rows)
- arrival_date made from year, month and day
- Duplicate-looking rows (31,994 in raw data) are kept: there is no booking ID, so they may be separate bookings

## Main insights (cleaned data)
- City Hotel cancellation rate is 41.8%, Resort Hotel 27.8%
- Cancelled bookings had a longer average lead time (145 days) than others (80 days)
- Online travel agents are the largest market segment (47%)
- Average daily rate is highest in August (about 140)

## Project files
- app.py: dashboard layout and filters
- charts.py: chart functions
- filters.py: loading, cleaning and filtering
- notebooks/analysis.ipynb: exploratory analysis
