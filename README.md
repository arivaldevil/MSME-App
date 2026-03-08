## MSME GST Compliance Tracker (Streamlit)

This is a small Streamlit app to help MSMEs track GST compliance by storing monthly revenue and GST paid, and visualising the data with a simple bar chart.

### Features

- **Form inputs**: Business Name, Monthly Revenue, GST Paid.
- **SQLite storage**: All entries are saved into a local `msme.db` file.
- **Dashboard view**: Summary metrics and a **bar chart** (Revenue vs GST by business).
- **Raw data table**: Expandable view of all saved entries.

### Setup & Run

1. **Install dependencies** (ideally in a virtual environment):

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Streamlit app** from this directory (`/Users/beautyjain/Downloads/W`):

   ```bash
   streamlit run app.py
   ```

3. **Use the app**:

   - Fill out the form on the left: Business Name, Monthly Revenue (₹), GST Paid (₹).
   - Click **Save Entry**.
   - The bar chart and metrics on the right update based on the saved data.

