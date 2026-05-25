import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import SGDRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import mlflow
from mlflow.models import infer_signature
import joblib

def eval_metrics(actual, pred):
    rmse = np.sqrt(mean_squared_error(actual, pred))
    mae = mean_absolute_error(actual, pred)
    r2 = r2_score(actual, pred)
    return rmse, mae, r2

if __name__ == "__main__":
    # Загрузка очищенных данных
    df = pd.read_csv("df_clear.csv")
    X = df.drop(columns=['Price(euro)'])
    y = df['Price(euro)']

    # Разделение на train/validation
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.3, random_state=42)

    # Pipeline: масштабирование + SGDRegressor
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('sgd', SGDRegressor(random_state=42))
    ])

    # Сетка гиперпараметров для SGDRegressor
    param_grid = {
        'sgd__alpha': [0.0001, 0.001, 0.01, 0.05, 0.1],
        'sgd__l1_ratio': [0.001, 0.05, 0.01, 0.2],
        'sgd__penalty': ['l1', 'l2', 'elasticnet'],
        'sgd__loss': ['squared_error', 'huber', 'epsilon_insensitive'],
        'sgd__fit_intercept': [False, True],
    }

    # Поиск лучших гиперпараметров
    grid_search = GridSearchCV(pipeline, param_grid, cv=3, n_jobs=2, scoring='r2')
    grid_search.fit(X_train, y_train)

    best_model = grid_search.best_estimator_
    print(f"Best parameters: {grid_search.best_params_}")

    # Предсказание и оценка
    y_pred = best_model.predict(X_val)
    rmse, mae, r2 = eval_metrics(y_val, y_pred)
    print(f"Validation RMSE: {rmse:.2f}, MAE: {mae:.2f}, R2: {r2:.4f}")

    # Логирование в MLflow
    mlflow.set_experiment("linear_model_cars")
    with mlflow.start_run() as run:
        # Логируем параметры
        for param, value in grid_search.best_params_.items():
            mlflow.log_param(param, value)
        mlflow.log_metric("rmse", rmse)
        mlflow.log_metric("mae", mae)
        mlflow.log_metric("r2", r2)

        # Сигнатура для модели
        signature = infer_signature(X_train, best_model.predict(X_train))
        mlflow.sklearn.log_model(best_model, "model", signature=signature)

        # Сохраняем URI лучшей модели в файл (нужно для deploy)
        model_uri = f"runs:/{run.info.run_id}/model"
        with open("best_model.txt", "w") as f:
            f.write(model_uri)
        print(f"Model URI saved to best_model.txt: {model_uri}")

    # Также сохраняем модель локально (опционально)
    joblib.dump(best_model, "best_model_pipeline.pkl")
    print("Training finished successfully.")
