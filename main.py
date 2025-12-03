import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

class MeterReading:
    def __init__(self, timestamp, kwh):
        self.timestamp = timestamp
        self.kwh = kwh

class Building:
    def __init__(self, name):
        self.name = name
        self.meter_readings = []

    def add_reading(self, reading):
        self.meter_readings.append(reading)

    def calculate_total_consumption(self):
        return sum(r.kwh for r in self.meter_readings)

class BuildingManager:
    def __init__(self):
        self.buildings = {}

    def add_building(self, building):
        self.buildings[building.name] = building

    def get_highest_consuming_building(self):
        return max(self.buildings.values(), key=lambda b: b.calculate_total_consumption())

data_path = Path("data")
all_files = data_path.glob("*.csv")

df_list = []

for file in all_files:
    try:
        df = pd.read_csv(file)
        df["Building"] = file.stem
        df_list.append(df)
    except Exception as e:
        print("Error loading file:", file.name)

df_combined = pd.concat(df_list, ignore_index=True)

df_combined["Timestamp"] = pd.to_datetime(df_combined["Timestamp"])

df_combined.dropna(inplace=True)


df_daily = (
    df_combined
    .set_index("Timestamp")
    .groupby("Building", group_keys=False)
    .resample("D")["kWh"]
    .sum()
    .reset_index()
)


summary = df_combined.groupby("Building")["kWh"].agg(["mean", "min", "max", "sum"])


fig, axs = plt.subplots(3, 1, figsize=(10, 12))

for building, temp_df in df_daily.groupby("Building"):
    axs[0].plot(temp_df["Timestamp"], temp_df["kWh"], label=building)


axs[0].set_title("Daily Energy Consumption")
axs[0].legend()

summary["mean"].plot(kind="bar", ax=axs[1], title="Average Consumption per Building")

axs[2].scatter(df_combined["Timestamp"], df_combined["kWh"])
axs[2].set_title("Peak Load Scatter")

plt.tight_layout()
plt.savefig("output/dashboard.png")
plt.close()


df_combined.to_csv("output/cleaned_energy_data.csv", index=False)
summary.to_csv("output/building_summary.csv")

total_consumption = df_combined["kWh"].sum()
highest_building = summary["sum"].idxmax()
peak_time = df_combined.loc[df_combined["kWh"].idxmax()]["Timestamp"]

with open("output/summary.txt", "w") as f:
    f.write("Campus Energy Report\n\n")
    f.write(f"Total Campus Consumption: {total_consumption}\n")
    f.write(f"Highest Consuming Building: {highest_building}\n")
    f.write(f"Peak Load Time: {peak_time}\n")

print("Project executed successfully.")
