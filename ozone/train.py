"""Train a model that predicts the next day's average ozone (ppb) in Mexico City."""
import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")  # save the chart to a file, no window
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

# One row per day: pollutants (RAMA) joined with weather (REDMET)
rama = pd.read_csv("data/rama_2023_05.csv", parse_dates=["fecha"], index_col="fecha")
redmet = pd.read_csv("data/redmet_2023_05.csv", parse_dates=["fecha"], index_col="fecha")
days = rama.join(redmet, how="inner").asfreq("D")

table = pd.DataFrame({
    "ozone_today": days["O3"],
    "ozone_yesterday": days["O3"].shift(1),
    "ozone_7_day_mean": days["O3"].rolling(7).mean(),
    "no2_today": days["NO2"],
    "temperature": days["TMP"],
    "humidity": days["RH"],
    "wind_speed": days["WSP"],
    "month": days.index.month,
})
FEATURES = list(table.columns)
table["ozone_next_day"] = days["O3"].shift(-1)  # this is what we want to predict

rows = table.dropna()
split = int(len(rows) * 0.8)  # oldest 80% to train, newest 20% to test
train, test = rows.iloc[:split], rows.iloc[split:]
real = test["ozone_next_day"]

forest = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, random_state=42)
forest.fit(train[FEATURES], train["ozone_next_day"])
linear = LinearRegression().fit(train[FEATURES], train["ozone_next_day"])

errors = {
    "Baseline (same as today)": mean_absolute_error(real, test["ozone_today"]),
    "Linear regression": mean_absolute_error(real, linear.predict(test[FEATURES])),
    "Random forest": mean_absolute_error(real, forest.predict(test[FEATURES])),
}
print(f"Train: {len(train)} days, {train.index[0].date()} to {train.index[-1].date()}")
print(f"Test:  {len(test)} days, {test.index[0].date()} to {test.index[-1].date()}\n")
for name, error in errors.items():
    print(f"{name:<26}{error:.2f} ppb average error")

importance = pd.Series(forest.feature_importances_, index=FEATURES).sort_values(ascending=False)
print("\nWhat the random forest looks at most:")
print(importance.round(2).to_string())

# Predict the day after the last day in the data
latest = table.dropna(subset=FEATURES).iloc[[-1]]
next_day = latest.index[0] + pd.Timedelta(days=1)
usual = days.loc[days.index.month == next_day.month, "O3"].mean()
prediction = {
    "city": "Mexico City",
    "date": str(next_day.date()),
    "predicted_average_ozone_ppb": round(float(forest.predict(latest[FEATURES])[0]), 1),
    "typical_error_ppb": round(errors["Random forest"], 1),
    "usual_average_for_this_month_ppb": round(float(usual), 1),
    "ozone_today_ppb": round(float(latest["ozone_today"].iloc[0]), 1),
    "most_important_inputs": importance.head(3).index.tolist(),
}
prediction["above_usual"] = (
    prediction["predicted_average_ozone_ppb"] > prediction["usual_average_for_this_month_ppb"]
)

Path("out").mkdir(exist_ok=True)
joblib.dump(forest, "out/model.joblib")
Path("out/prediction.json").write_text(json.dumps(prediction, indent=2))
print(f"\nPrediction for {prediction['date']}: {prediction['predicted_average_ozone_ppb']} ppb")

# Chart: what really happened vs what the model said, in the last 120 test days
last = test.tail(120)
when = last.index + pd.Timedelta(days=1)
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(when, last["ozone_next_day"], color="#1f2937", label="Measured")
ax.plot(when, forest.predict(last[FEATURES]), color="#ea7a0b", label="Predicted one day before")
ax.set_ylabel("Average ozone (ppb)")
ax.set_ylim(bottom=0)
ax.set_title("Daily average ozone in Mexico City: measured vs predicted")
ax.legend(frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("out/chart.png", dpi=150, bbox_inches="tight")
