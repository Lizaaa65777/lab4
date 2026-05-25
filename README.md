# lab4
# CI/CD Pipeline для прогнозирования цены автомобилей

## Состав
- `download.py` – загрузка и очистка данных
- `train_model.py` – обучение модели (Pipeline + GridSearchCV + MLflow)
- `Jenkinsfile` – конвейер Jenkins
- `requirements.txt` – зависимости

## Результат
Развёрнут API-сервис на порту 5003, принимающий запросы с 8 признаками и возвращающий предсказанную цену.
