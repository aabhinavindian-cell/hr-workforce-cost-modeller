import pandas as pd
import numpy as np
import os

np.random.seed(42)

departments = ["Finance", "HR", "Operations", "Technology", "Sales", "Legal", "Risk"]
grades = ["Analyst", "Senior Analyst", "Manager", "Senior Manager", "Director"]

salary_bands = {
    "Analyst":          (40000, 60000),
    "Senior Analyst":   (60000, 85000),
    "Manager":          (85000, 115000),
    "Senior Manager":   (115000, 150000),
    "Director":         (150000, 220000),
}

grade_weights = [0.30, 0.28, 0.22, 0.13, 0.07]

n = 200

data = {
    "employee_id":  [f"EMP{str(i).zfill(4)}" for i in range(1, n + 1)],
    "department":   np.random.choice(departments, size=n),
    "grade":        np.random.choice(grades, size=n, p=grade_weights),
}

df = pd.DataFrame(data)

df["base_salary"] = df["grade"].apply(
    lambda g: round(np.random.uniform(*salary_bands[g]), -2)
)

os.makedirs("data", exist_ok=True)
df.to_csv("data/headcount.csv", index=False)

print(f"Generated {n} employee records.")
print(df.head())