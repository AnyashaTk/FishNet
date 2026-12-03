import pandas as pd

from fishnet.predict import load_model, predict
from fishnet.train import train


def test_train_and_predict(tmp_path):
    # Small synthetic fixture tests behaviour only, not real model quality.
    rows = []
    for ship in range(12):
        for label in (0, 1):
            for i in range(4):
                rows.append(
                    (
                        ship,
                        label,
                        f"00:00:0{i}",
                        float(i),
                        float(i * label),
                        i * 40 * label,
                        label + 1,
                        label,
                    )
                )
    df = pd.DataFrame(
        rows,
        columns=[
            "ship",
            "record",
            "time",
            "latitude",
            "longitude",
            "course",
            "velocity",
            "sure_tral",
        ],
    )
    data_path, model_path, metrics_path = (
        tmp_path / x for x in ["data.csv", "model.joblib", "metrics.json"]
    )
    df.to_csv(data_path, index=False)
    metrics = train(data_path, model_path, metrics_path, n_estimators=10)
    assert metrics["train_ships"] + metrics["test_ships"] == 12
    result = predict(df.drop(columns="sure_tral"), load_model(model_path), threshold=0.5)
    assert len(result) == 24
    assert result.score.between(0, 1).all()
    assert result.prediction.isin([0, 1]).all()
