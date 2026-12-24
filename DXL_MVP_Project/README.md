# DXL MVP Project

Учебный проект: программный модуль для конфигурирования и управления Dynamixel XL430-W250 с паттерном MVP. Dynamixel Wizard 2.0 используется как внешнее GUI для наблюдения и настройки оборудования. Консольная View проекта предназначена для демонстрации MVP и не заменяет Wizard.

## Стек
- Python 3.10+
- Dynamixel SDK
- pytest
- Git

## Запуск
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
pip install -r requirements.txt
python -m src.main
```

По умолчанию используется SimulatedDXLController — реальные команды на оборудование не отправляются.

## Тесты
```bash
pytest
```

## MVP
- Model: ServoConfig, ConfigRepository
- View: ConsoleView (GUI оборудования — Dynamixel Wizard 2.0)
- Presenter: MainPresenter
- Hardware abstraction: DXLController / SimulatedDXLController

## Ежедневный журнал (заполнять по факту)
- День 1: изучение Dynamixel Wizard 2.0, просмотр Control Table XL430-W250, анализ требований.
- День 2: проектирование MVP и структуры репозитория.
- День 3: реализация модели конфигурации и валидации.
- День 4: реализация JSON-хранилища конфигураций.
- День 5: реализация Presenter и операций CRUD.
- День 6: разработка интерфейса контроллера и симулятора.
- День 7: unit-тестирование Model и Presenter.
- День 8: инспектирование кода и рефакторинг.
- День 9: документация архитектуры и руководство программиста.
- День 10: подготовка отчёта, проверка GitHub-истории.

Не отмечать этапы как завершённые до фактического выполнения.
