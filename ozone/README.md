# CDMX Ozone Forecast

![Predict next-day ozone in Mexico City](docs/img/cover.png)

Predicts the next day's average ozone in Mexico City with scikit-learn, stores the result in Amazon S3 and asks Claude on Amazon Bedrock to explain it in plain language.

This is a student project with historical data, not an official forecast.

## Results

Trained on 2,452 days (2015 to 2021) and tested on the next 614 days (2021 to 2023).

| Method | Average error (ppb) |
| --- | --- |
| Baseline: tomorrow = today | 4.86 |
| Linear regression | 4.33 |
| Random forest | 4.28 |

![Measured vs predicted ozone](docs/img/results.png)

The model beats the baseline by 12%, but it misses sudden changes because it doesn't use a weather forecast.

## Status

- [x] Trained on Windows with Python 3.14, with the results shown above (December 2026)
- [ ] Upload to Amazon S3, tested only against a simulated AWS so far
- [ ] Explanation from Claude on Amazon Bedrock, tested only against a simulated AWS so far

## Architecture

![Architecture](docs/img/architecture.png)

## Run it

You need Python 3.11 or later. For the AWS steps you also need AWS CLI 2.32.0 or later and an AWS account.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

python download_data.py
python train.py                # writes the model, the prediction and a chart to out/
```

Then, with your own bucket name:

```bash
aws login
aws s3 mb s3://YOUR-BUCKET --region us-east-1
python upload.py YOUR-BUCKET
python explain.py YOUR-BUCKET  # Bedrock bills this call per token
```

To delete everything in AWS: `aws s3 rb s3://YOUR-BUCKET --force`

Step-by-step account setup, in Spanish: [docs/guia-aws.md](docs/guia-aws.md)

## Data

Daily city averages from Mexico City's RAMA (pollutants) and REDMET (weather) networks, January 2015 to May 2023. The files come from [jamc88/Analisis-datos-atmosfericos](https://github.com/jamc88/Analisis-datos-atmosfericos). The official source is the [Mexico City open data portal](https://datos.cdmx.gob.mx/dataset/red-automatica-de-monitoreo-atmosferico).
