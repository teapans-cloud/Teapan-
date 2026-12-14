from pathlib import Path

import matplotlib
matplotlib.use("Agg")            
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
CHART_DIR = BASE_DIR / "task3_charts"
CHART_DIR.mkdir(exist_ok=True)

EMPLOYEES_CSV = """id,name,department,salary,city
1,Arun,Sales,30000,Chennai
2,Priya,HR,45000,Chennai
3,Rahul,IT,60000,Bangalore
4,Divya,IT,75000,Chennai
5,Karthik,Finance,90000,Mumbai
6,Meena,Sales,52000,Bangalore
7,Suresh,IT,68000,Chennai
8,Anitha,HR,48000,Mumbai
"""

DEPARTMENTS_CSV = """department,head,budget
Sales,Ravi,500000
HR,Lakshmi,300000
IT,Anand,1200000
Finance,Kavitha,400000
Marketing,Deepa,350000
"""

EMPLOYEES_DIRTY_CSV = """id,name,department,salary,city
1,Arun,Sales,30000,Chennai
2,Priya,HR,,Chennai
3,Rahul,IT,60000,Bangalore
4,Divya,IT,75000,Chennai
4,Divya,IT,75000,Chennai
5,Karthik,Finance,90000,Mumbai
6,Meena,Sales,52000,Bangalore
7,Suresh,IT,,Chennai
8,Anitha,HR,48000,Mumbai
"""


def write_if_missing(name, text):
    path = BASE_DIR / name
    if not path.exists():
        path.write_text(text, encoding="utf-8")
    return path


def section(title):
    print(f"\n{'=' * 8} {title} {'=' * 8}")

def numpy_part():
    section("NumPy")
    
    marks = np.array([[78, 85, 90],
                      [65, 70, 60],
                      [88, 92, 95],
                      [55, 62, 58]])
    print("Shape:", marks.shape)
    print("Student averages:", marks.mean(axis=1).round(2))      
    print("Subject averages:", marks.mean(axis=0).round(2))      

    graced = np.minimum(marks + 5, 100)
    print("After 5 grace marks:\n", graced)

    weights = np.array([0.5, 0.3, 0.2])                          
    print("Weighted scores:", np.dot(graced, weights).round(2))

def pandas_basics():
    section("Pandas basics")
    df = pd.read_csv(BASE_DIR / "employees.csv")
    df.info()
    print(df.describe())
    print("\nloc  (salary > 50000, name+salary):\n", df.loc[df["salary"] > 50000, ["name", "salary"]])
    print("\niloc (first 3 rows, first 3 columns):\n", df.iloc[:3, :3])
    print("\nFilter (Chennai and salary > 50000):\n", df[(df["city"] == "Chennai") & (df["salary"] > 50000)])

def clean_data():
    section("Cleaning")
    dirty = pd.read_csv(BASE_DIR / "employees_dirty.csv")
    print("Rows before:", len(dirty))
    print("Missing salaries:", int(dirty["salary"].isna().sum()),
          "| Duplicate rows:", int(dirty.duplicated().sum()))

    clean = dirty.drop_duplicates().copy()                    
    median = clean["salary"].median()
    clean["salary"] = clean["salary"].fillna(median)
    clean = clean.astype({"id": "int64", "salary": "int64", "department": "category"})  
    print(f"Median used to fill: {median:.0f} | Rows after: {len(clean)}")
    print(clean.dtypes)
    return clean

def group_and_merge(clean):
    section("groupby and merge")
    departments = pd.read_csv(BASE_DIR / "departments.csv")

    stats = (clean.groupby("department", observed=True)["salary"]
                  .agg(headcount="count", avg_salary="mean", max_salary="max")
                  .round(2))
    print(stats)

    order = ["Sales", "HR", "IT", "Finance"]
    print("Headcount: " + " | ".join(f"{d} {stats.loc[d, 'headcount']}" for d in order))

    clean_plain = clean.assign(department=clean["department"].astype(str))   # category -> str for merging
    for how in ["inner", "left", "outer"]:
        merged = pd.merge(clean_plain, departments, on="department", how=how)
        print(f"\n{how.upper()} join -> {merged.shape[0]} rows")
        if how == "outer":
            print(merged)
            empty = merged.loc[merged["name"].isna(), "department"].tolist()
            print("Outer join: department with no employees:", empty)
    return stats

def make_charts(clean, stats):
    section("Charts")
    insights = []
    clean = clean.assign(department=clean["department"].astype(str)).sort_values("id")

    # 1. Bar - average salary per department
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(stats.index.astype(str), stats["avg_salary"], color="#4C78A8", label="Average salary")
    ax.set(title="Average Salary by Department", xlabel="Department", ylabel="Salary (INR)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "1_bar_avg_salary.png", dpi=120)
    plt.close(fig)
    top = stats["avg_salary"].idxmax()
    insights.append(f"Bar: {top} has the highest average salary ({stats.loc[top, 'avg_salary']:.0f}).")


    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.hist(clean["salary"], bins=5, color="#F58518", edgecolor="black", label="Employees")
    ax.axvline(clean["salary"].mean(), color="red", linestyle="--", label="Mean salary")
    ax.set(title="Salary Distribution", xlabel="Salary (INR)", ylabel="Number of employees")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "2_hist_salary.png", dpi=120)
    plt.close(fig)
    insights.append(f"Histogram: most salaries sit between 45000 and 75000, mean is {clean['salary'].mean():.0f}.")

   
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for dept, grp in clean.groupby("department"):
        ax.scatter(grp["id"], grp["salary"], s=80, label=dept)
    ax.set(title="Salary by Employee ID", xlabel="Employee ID", ylabel="Salary (INR)")
    ax.legend(title="Department")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "3_scatter_salary.png", dpi=120)
    plt.close(fig)
    best = clean.loc[clean["salary"].idxmax()]
    insights.append(f"Scatter: {best['name']} ({best['department']}) earns the most at {best['salary']}.")

    
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(clean["id"], clean["salary"].cumsum(), marker="o", color="green", label="Cumulative payroll")
    ax.set(title="Cumulative Monthly Payroll", xlabel="Employee ID", ylabel="Total salary (INR)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHART_DIR / "4_line_cumulative_payroll.png", dpi=120)
    plt.close(fig)
    insights.append(f"Line: total monthly payroll for all employees is {clean['salary'].sum()}.")

    for line in insights:
        print(line)
    (CHART_DIR / "insights.txt").write_text("\n".join(insights), encoding="utf-8")
    print(f"\nCharts saved in: {CHART_DIR}")


def main():
    write_if_missing("employees.csv", EMPLOYEES_CSV)
    write_if_missing("departments.csv", DEPARTMENTS_CSV)
    write_if_missing("employees_dirty.csv", EMPLOYEES_DIRTY_CSV)

    numpy_part()
    pandas_basics()
    clean = clean_data()
    stats = group_and_merge(clean)
    make_charts(clean, stats)


if __name__ == "__main__":
    main()