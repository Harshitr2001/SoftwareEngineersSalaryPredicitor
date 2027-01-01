# Software Engineers Salary Predictor

A Streamlit app that estimates what a full-time developer earned in 2020 from their country, education,
experience and programming language, and shows the survey data behind it in charts.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-F7931E?logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.69-FF4B4B?logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-3.1-150458?logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-notebook-F37626?logo=jupyter&logoColor=white)

![Predicted salary for a developer in India](screenshots/predict.png)

## Features

- Salary estimate in US dollars and in the country's currency, with the average error for that country
- Charts of answers and mean salary by country, experience and language, with the numbers in a table
- One training script with a fair test on answers the model has not seen
- A notebook that explains each step with the same code

## Screenshots

| Answers by country | Salary by experience |
| --- | --- |
| ![Answers by country](screenshots/explore.png) | ![Salary by experience](screenshots/explore-experience.png) |

| Salary by language | Empty form |
| --- | --- |
| ![Salary by language](screenshots/explore-language.png) | ![Empty form](screenshots/predict-form.png) |

| Predict on a phone | Explore on a phone |
| --- | --- |
| ![Predict on a phone](screenshots/predict-mobile.png) | ![Explore on a phone](screenshots/explore-mobile.png) |

## How good is the model?

The model is a random forest trained on 80% of 26,053 cleaned answers. Five-fold cross-validation on that part
chose the tree depth (8). The scores below come from the other 20%, which played no part in training or tuning.

| Model | Mean error (USD) | RMSE (USD) | R² |
| --- | --- | --- | --- |
| Overall median, for everyone | 36,704 | 49,254 | -0.053 |
| Median of the person's country | 24,159 | 35,669 | 0.448 |
| Linear regression | 29,961 | 38,495 | 0.357 |
| Decision tree | 24,099 | 35,465 | 0.454 |
| **Random forest (used in the app)** | **21,167** | **30,923** | **0.585** |

The forest's mean error is about 12% lower than simply quoting the country's median. That is useful but far from exact:
treat the result as a rough figure, not as salary advice. Earlier versions of this project measured the error on the
training data itself, which made the model look better than it was.

## Run it locally

You need Git and Python 3.12. Check yours with `python3.12 --version`. The download is about 100 MB because the survey
file is included. There are no accounts, keys or environment variables to set up, so there is no `.env` file.

1. Get the code

   ```bash
   git clone https://github.com/Harshitr2001/SoftwareEngineersSalaryPredicitor.git
   cd SoftwareEngineersSalaryPredicitor
   ```

2. Create a virtual environment and install the packages

   ```bash
   python3.12 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   ```

   Without Python 3.12 but with [uv](https://docs.astral.sh/uv/), use `uv venv --python 3.12 --seed .venv` for the first
   line.

3. Start the app

   ```bash
   .venv/bin/python -m streamlit run app.py
   ```

Open http://localhost:4151. A trained model is included, so training is optional.

The commands name the virtual environment's Python in full, so they work without activating it and ignore any shell
alias. On Windows use `.venv\Scripts\python`.

### Train the model again

```bash
.venv/bin/python train.py
```

This takes under a minute on a recent laptop, prints the table above and replaces `salary_model.joblib`. Do it after
changing the scikit-learn version: the app refuses a model made with a different one.

## Development commands

Install the extra tools first: `.venv/bin/python -m pip install -r requirements-dev.txt`

| Command | What it does |
| --- | --- |
| `.venv/bin/python -m pytest` | Tests the cleaning rules, unknown inputs, the baselines and the app |
| `.venv/bin/ruff check .` | Lints the code and the notebook |
| `.venv/bin/ruff format .` | Formats the code and the notebook |
| `.venv/bin/python -m nbconvert --to notebook --execute --inplace salary_prediction.ipynb` | Runs the notebook from top to bottom |

`requirements.in` lists the direct dependencies. `requirements.txt` pins everything and is made with
`uv pip compile requirements.in -o requirements.txt`.

## Project layout

```text
app.py                     page setup and navigation
views/                     Predict and Explore pages
salary/data.py             reads and cleans the survey, derives exchange rates
salary/model.py            trains, scores, saves and uses the model
train.py                   training script
salary_prediction.ipynb    the same steps, explained
salary_model.joblib        trained model used by the app
survey_results_public.csv  survey data
tests/
```

## Data

`survey_results_public.csv` is the public data of the
[Stack Overflow Developer Survey 2020](https://survey.stackoverflow.co/2020). Stack Overflow publishes it under the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), with its contents under the
[Database Contents License (DbCL) 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). If you share the data or a
changed version of it, keep this notice and the same licence.

## Known limits

- The data is from February 2020. Salaries and exchange rates have changed since.
- The survey is not a random sample of developers, and the salaries are self-reported.
- Only salaries up to USD 250,000 are used, so high earners are underestimated.
- Countries with fewer than 400 usable answers share one "Other" group, shown in US dollars.
- People could choose several languages they want to work with; only the first one listed is used. It says little about
  the language they are paid for.
