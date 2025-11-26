
# **📊 Expense Insights Dashboard**

A powerful Streamlit-based dashboard to track expenses, analyze spending patterns, monitor budgets, and export insights to Excel.
This app supports manual entries, CSV/Excel uploads, dynamic charts, category budgets, and summary reports.

---

## 🚀 Features

### **✔ Upload & Clean Expense Data**

* Supports **CSV & Excel** files
* Cleans inconsistent column names
* Handles missing data & invalid rows
* Auto-detects categories and descriptions

### **✔ Add Manual Expenses**

* Add expense with:

  * Date
  * Category
  * Payment method
  * Description
  * Amount

### **✔ Category & Monthly Insights**

* Total spend summary
* Spend by category
* Monthly trend chart

### **✔ Budget Monitoring**

* Preloaded budgets
* Edit budgets from sidebar
* Alerts when you're:

  * Over budget 🔴
  * Near budget ⚠
  * Safe 🟢

### **✔ Export Excel Report**

Generate a multi-sheet `.xlsx` file including:

* Raw data
* Category summary
* Monthly summary

---

## 🛠 Tech Stack

| Technology                | Purpose                      |
| ------------------------- | ---------------------------- |
| **Python**                | Core language                |
| **Streamlit**             | Web UI & forms               |
| **Pandas**                | Data cleaning & manipulation |
| **Matplotlib**            | Charts & visualizations      |
| **XlsxWriter / OpenPyXL** | Excel export                 |

---

## 📁 Project Structure

```
Expense-Tracker/
│── app.py
│── requirements.txt
│── data/
│    └── sample_expenses.csv
│── README.md
│── .gitignore
```

---

## ⚙️ Installation & Setup

### **1. Clone the Repository**

```bash
git clone https://github.com/yourusername/expense-dashboard.git
cd expense-dashboard
```

### **2. Create a Virtual Environment (optional)**

```bash
python -m venv venv
source venv/bin/activate       # Mac/Linux
venv\Scripts\activate          # Windows
```

### **3. Install Dependencies**

```bash
pip install -r requirements.txt
```

### **4. Run the App**

```bash
streamlit run app.py
```

---

## 📤 Using the App

### **Upload Data**

* CSV or Excel files
* Must include **date** and **amount** columns
* Auto-cleans and formats your data

### **Add Manual Expenses**

* Use the form to enter individual expenses
* Added to current session only

### **View Insights**

* Category pie chart
* Monthly bar chart
* Budget alerts

### **Download Excel Report**

Exports a multi-sheet Excel file with:

* Raw data
* Category totals
* Month totals

---

## 📦 Sample Data

A sample expense file is included at:

```
/data/sample_expenses.csv
```

Click **Load bundled sample** inside the app to test quickly.

---

## 🐞 Troubleshooting

### **"CRLF will be replaced by LF" warning**

This is normal on Windows.
It only means Git will convert line endings.
No action needed.

### **Excel export not downloading**

Ensure:

* Your dataset isn't empty
* Pandas is able to detect column types

---

## 🤝 Contributing

Pull requests are welcome!
For major changes, please open an issue first to discuss what you'd like to add.

---
