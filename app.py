"""Hotel Booking Dashboard. Chalane ke liye: python -m streamlit run app.py"""
import matplotlib.pyplot as plt
import streamlit as st

import charts
from filters import apply_filters, clean_data, column_types, load_data

st.set_page_config(page_title="Hotel Booking Dashboard", layout="wide")


@st.cache_data
def get_data():
    return clean_data(load_data())


def pick(wanted, options, position=0):
    """Pasandeeda column ho to wohi, warna list se koi aur (doosre dataset ke liye)."""
    if wanted in options:
        return wanted
    return options[min(position, len(options) - 1)]


def reset_filters():
    for key in list(st.session_state):
        if key.startswith("f_"):
            del st.session_state[key]


def show(fig, place):
    place.pyplot(fig)
    plt.close(fig)


df = get_data()
numbers, categories, dates = column_types(df)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
st.sidebar.button("Reset / Clear Filters", on_click=reset_filters)
args = {}

if dates:
    date_col = pick("arrival_date", dates)
    first, last = df[date_col].min().date(), df[date_col].max().date()
    args["date_col"] = date_col
    args["date_range"] = st.sidebar.date_input("Date range", (first, last), first, last, key="f_date")

cat_col = pick("hotel", categories)
args["cat_col"] = cat_col
args["cat_values"] = st.sidebar.multiselect(
    f"Category: {cat_col}", sorted(df[cat_col].astype(str).unique()), key="f_cat", placeholder="All")

num_col = st.sidebar.selectbox("Numeric column", numbers,
                               index=numbers.index(pick("lead_time", numbers)), key="f_numcol")
low, high = float(df[num_col].min()), float(df[num_col].max())
if low < high:
    args["num_col"] = num_col
    args["num_range"] = st.sidebar.slider(f"Range: {num_col}", low, high, (low, high), key=f"f_range_{num_col}")

multi_col = st.sidebar.selectbox("Multi-select column", categories,
                                 index=categories.index(pick("country", categories, 1)), key="f_multicol")
args["multi_col"] = multi_col
args["multi_values"] = st.sidebar.multiselect(
    f"Values: {multi_col}", sorted(df[multi_col].astype(str).unique()), key=f"f_multi_{multi_col}",
    placeholder="All")

args["search"] = st.sidebar.text_input("Search keyword", key="f_search")

data = apply_filters(df, **args)

# ---------- Title aur KPI cards ----------
st.title("Hotel Booking Dashboard")
st.write("City aur Resort hotel ki bookings: demand, price aur cancellations.")

if data.empty:
    st.warning("Is filter par koi record nahi mila. Filters change ya reset karein.")
    st.stop()

price = pick("adr", numbers)
lead = pick("lead_time", numbers, 1)
target = pick("is_canceled", numbers)

k = st.columns(5)
k[0].metric("Total records", f"{len(data):,}")
k[1].metric(f"Average {price}", f"{data[price].mean():,.2f}")
k[2].metric(f"Average {lead}", f"{data[lead].mean():,.1f}")
k[3].metric(f"Highest {price}", f"{data[price].max():,.2f}")
k[4].metric(f"Lowest {price}", f"{data[price].min():,.2f}")
if "is_canceled" in data.columns:
    st.metric("Cancellation rate", f"{data['is_canceled'].mean():.1%}")

# ---------- Charts ----------
st.header("Trends over time")
left, right = st.columns(2)
if dates:
    show(charts.line_chart(data, args["date_col"]), left)
    show(charts.area_chart(data, args["date_col"]), right)

st.header("Categories")
left, right = st.columns(2)
show(charts.pie_chart(data, pick("market_segment", categories)), left)
show(charts.count_plot(data, pick("meal", categories, 1)), right)
show(charts.bar_chart(data, cat_col, target), left)

st.header("Distributions")
left, right = st.columns(2)
show(charts.histogram(data, lead), left)
show(charts.box_plot(data, cat_col, price), right)
show(charts.violin_plot(data, pick("customer_type", categories, 1), lead), left)

st.header("Relationships")
show(charts.scatter_plot(data, lead, price, cat_col), st.columns(2)[0])
wanted = ["is_canceled", "lead_time", "adr", "stays_in_week_nights", "stays_in_weekend_nights",
          "adults", "previous_cancellations", "booking_changes", "total_of_special_requests"]
heat_cols = [c for c in wanted if c in numbers] if "is_canceled" in numbers else numbers[:10]
show(charts.heatmap(data, heat_cols), st)

st.header("Filtered data")
st.dataframe(data.head(100))
