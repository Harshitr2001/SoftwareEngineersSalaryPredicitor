"""Trains the salary model on the survey and writes salary_model.joblib."""

from salary.data import read_survey
from salary.model import MODEL_PATH, save, train


def main() -> None:
    model = train(read_survey())
    save(model)
    print("Scores on the held-out 20% of answers (MAE and RMSE in US dollars):")
    print(model.metrics.round({"MAE": 0, "RMSE": 0, "R2": 3}).to_string())
    print(f"\nBest tree depth: {model.pipeline[-1].max_depth}. Saved {MODEL_PATH.name}.")


if __name__ == "__main__":
    main()
