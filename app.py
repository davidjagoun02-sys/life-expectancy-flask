import os
import re

import numpy as np
import pandas as pd
from flask import Flask, abort, jsonify, render_template, request
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


DATA_URL = (
    "https://raw.githubusercontent.com/datasciencescoop/Data-Visualization/"
    "master/Plotly/Datasets/Life%20Expectancy%20Data.csv"
)
TARGET = "Life expectancy"


def train_model():
    data = pd.read_csv(DATA_URL)
    data.columns = data.columns.astype(str).str.strip()

    required = {TARGET, "Country", "Status"}
    if not required.issubset(data.columns):
        raise ValueError(f"Dataset missing required columns: {sorted(required - set(data.columns))}")

    for column in data.columns.difference(["Country", "Status"]):
        data[column] = pd.to_numeric(data[column], errors="coerce")

    features = [column for column in data.columns if column != TARGET]
    categorical = ["Country", "Status"]
    numeric = [column for column in features if column not in categorical]
    target = data[TARGET]
    valid_rows = target.notna()
    X = data.loc[valid_rows, features].copy()
    y = target.loc[valid_rows]

    preprocessor = ColumnTransformer(
        [
            ("numeric", SimpleImputer(strategy="median"), numeric),
            (
                "categorical",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )
    model = Pipeline(
        [
            ("preprocessor", preprocessor),
            (
                "regressor",
                RandomForestRegressor(
                    n_estimators=300,
                    max_depth=20,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    model.fit(X, y)

    medians = data[numeric].median()
    defaults = {column: float(medians[column]) for column in numeric}
    countries = sorted(data["Country"].dropna().astype(str).unique())
    statuses = sorted(data["Status"].dropna().astype(str).unique())
    if not countries or not statuses:
        raise ValueError("Dataset must include at least one country and status.")

    return model, features, numeric, defaults, countries, statuses


model, FEATURES, NUMERIC_FEATURES, DEFAULTS, COUNTRIES, STATUSES = train_model()
DEFAULT_COUNTRY = "Afghanistan" if "Afghanistan" in COUNTRIES else COUNTRIES[0]
DEFAULT_STATUS = "Developing" if "Developing" in STATUSES else STATUSES[0]
FIELDS = [
    {
        "name": column,
        "label": re.sub(r"\s+", " ", column.replace("_", " ")),
    }
    for column in NUMERIC_FEATURES
]

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/", methods=["GET", "POST"])
def home():
    values = {
        "Country": DEFAULT_COUNTRY,
        "Status": DEFAULT_STATUS,
        **DEFAULTS,
    }
    prediction = None
    error = None

    if request.method == "POST":
        values["Country"] = request.form.get("Country", "")
        values["Status"] = request.form.get("Status", "")
        parsed = {
            column: pd.to_numeric(request.form.get(column), errors="coerce")
            for column in NUMERIC_FEATURES
        }
        values.update(parsed)

        valid = (
            values["Country"] in COUNTRIES
            and values["Status"] in STATUSES
            and all(np.isfinite(value) for value in parsed.values())
        )
        if not valid:
            error = "Vérifiez le pays, le statut et les valeurs numériques."
        else:
            row = {column: values[column] for column in FEATURES}
            prediction = float(model.predict(pd.DataFrame([row], columns=FEATURES))[0])

    status_code = 400 if error else 200
    return (
        render_template(
            "index.html",
            countries=COUNTRIES,
            statuses=STATUSES,
            fields=FIELDS,
            values=values,
            prediction=prediction,
            error=error,
        ),
        status_code,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
