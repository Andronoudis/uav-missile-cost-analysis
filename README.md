# uav-missile-cost-analysis
An Exploratory Data Analysis (EDA) using Python and Pandas on the cost asymmetry between UAVs and traditional missiles in the Ukraine conflict (2022-2026).
# 🚁 Ukraine Air Strikes Analysis: The Cost Asymmetry of Modern Warfare

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458)
![Seaborn](https://img.shields.io/badge/Seaborn-Data%20Visualization-388E3C)

## 📌 Project Overview
This data science project analyzes the evolution of aerial warfare during the Ukraine-Russia conflict (2022–2026). By integrating daily strike logs with weapons cost databases, this analysis explores a pivotal shift in modern military doctrine: the transition from expensive, traditional missiles to mass-produced, low-cost Unmanned Aerial Vehicles (UAVs/Drones). 

The primary objective is to mathematically and visually demonstrate the **"Cost Asymmetry"** of modern warfare—how cheap drones are changing the economic sustainability of air defense.

## 📊 Key Insights & Findings

Based on the temporal analysis of over 100,000 recorded launches, three major trends emerge:

1. **The Swarm Effect (Attack Frequency):** Missile strikes have remained relatively flat and constrained throughout the conflict. In stark contrast, UAV deployment has grown exponentially, reaching nearly 10,000 launches per month by mid-2026.
2. **The Economic Asymmetry (Total Cost):** Despite their low frequency, traditional missiles completely dominate the financial burden of the war, regularly costing hundreds of millions of dollars per month (peaking at ~$700M). Meanwhile, swarms of thousands of UAVs cost a mere fraction of that amount, proving highly cost-effective for the attacker.
3. **Air Defense Saturation (Interception Rates):** UAVs generally face high interception rates, but their sheer volume forces the defender to deplete expensive anti-air ammunition. Missile interception rates are much more volatile and generally lower, reflecting the difficulty of stopping hypersonic and ballistic targets.

## 🛠️ Data Engineering Challenges Solved
* **Missing Data Imputation:** Implemented logic to identify and categorize "Unknown" weapons as UAVs based on naming conventions (e.g., "Shahed", "drone") when explicit category data was missing.
* **Cost Averaging:** Calculated weighted average costs dynamically using minimum and maximum estimated unit costs from open-source intelligence.
* **String Parsing for Combined Strikes:** Engineered a custom function to parse daily log cells containing multiple weapon types (e.g., `"Iskander-M and Shahed-136"`), calculate the average strike cost, and accurately classify the strike category.
* **Bilingual Output Engine:** The script automatically generates presentation-ready visualizations in both **English** and **Greek**.

## 🚀 How to Run the Project

### Prerequisites
Make sure you have Python installed, along with the following libraries:
```bash
pip install pandas numpy matplotlib seaborn
