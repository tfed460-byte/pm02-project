# Архитектура

## MVP
Model (ServoConfig, ConfigRepository) хранит и валидирует конфигурации. Presenter (MainPresenter) выполняет сценарии добавления, изменения, удаления конфигураций и вызывает контроллер. View (ConsoleView) отображает данные и сообщения. Dynamixel Wizard 2.0 является внешним GUI, применяемым для работы с аппаратурой.

## Аппаратная абстракция
DXLController инкапсулирует SDK и операции Torque Enable, Goal Position, Profile Velocity, Present Position. SimulatedDXLController имитирует соединение и движение для тестов без платы. Реальный драйвер подключается только при наличии интерфейса, совместимого протокола и подтверждённого baud rate.

## Поток
Пользовательская команда -> Presenter -> Model/Repository или Hardware Controller -> результат -> View.
