import argparse

from src.model.config_repository import ConfigRepository
from src.hardware.dxl_controller import (
    DXLController,
    SimulatedDXLController
)
from src.view.console_view import ConsoleView
from src.presenter.main_presenter import MainPresenter


def main():

    parser = argparse.ArgumentParser(
        description="Dynamixel XL430-W250 MVP Controller"
    )

    parser.add_argument(
        "--hardware",
        action="store_true",
        help="Enable physical Dynamixel hardware mode"
    )

    parser.add_argument(
        "--confirm-hardware",
        action="store_true",
        help="Allow physical hardware connection"
    )

    parser.add_argument(
        "--port",
        default="COM4"
    )

    parser.add_argument(
        "--baudrate",
        type=int,
        default=9600
    )

    args = parser.parse_args()

    if args.baudrate <= 0:
        parser.error("Baudrate must be positive")

    if args.hardware:

        if not args.confirm_hardware:
            parser.error(
                "Hardware mode requires --confirm-hardware"
            )

        confirmation = input(
            "Physical hardware mode. Type ENABLE to continue: "
        )

        if confirmation != "ENABLE":
            print("Hardware connection cancelled.")
            return

        controller = DXLController(
            port_name=args.port,
            baudrate=args.baudrate
        )

        print("[WARNING] PHYSICAL HARDWARE MODE")

    else:

        controller = SimulatedDXLController()

        print("[SAFE MODE] SIMULATION")
        print("No physical devices will be controlled.")

    presenter = MainPresenter(
        repository=ConfigRepository(),
        controller=controller,
        view=ConsoleView()
    )

    try:

        while True:

            print("\n" + "=" * 50)
            print("       DYNAMIXEL XL430-W250")
            print("              MVP")
            print("=" * 50)

            print("1. List configurations")
            print("2. Add servo")
            print("3. Edit servo")
            print("4. Delete servo")
            print("5. Connect controller")
            print("6. Move one servo")
            print("7. Enable Torque")
            print("8. Disable Torque")
            print("9. Read present position")
            print("10. Move all servos")
            print("11. Scan configured servos")
            print("12. Change profile velocity")
            print("13. Disconnect controller")
            print("0. Exit")

            choice = input("\nSelect action: ").strip()

            try:

                if choice == "1":

                    presenter.list_configs()

                elif choice == "2":

                    servo_id = int(input("Servo ID: "))
                    name = input("Servo name: ")
                    position = int(input("Goal position 0..4095: "))
                    velocity = int(input("Profile velocity 0..32767: "))

                    presenter.add_config(
                        servo_id,
                        name,
                        position,
                        velocity
                    )

                elif choice == "3":

                    servo_id = int(input("Existing servo ID: "))
                    name = input("New name: ")
                    position = int(input("Goal position 0..4095: "))
                    velocity = int(input("Profile velocity 0..32767: "))

                    presenter.edit_config(
                        servo_id,
                        name,
                        position,
                        velocity
                    )

                elif choice == "4":

                    servo_id = int(input("Servo ID: "))

                    presenter.delete_config(servo_id)

                elif choice == "5":

                    presenter.connect_controller()

                elif choice == "6":

                    servo_id = int(input("Servo ID: "))
                    position = int(input("Target position 0..4095: "))

                    presenter.move_servo(
                        servo_id,
                        position
                    )

                elif choice == "7":

                    servo_id = int(input("Servo ID: "))

                    presenter.set_torque(
                        servo_id,
                        True
                    )

                elif choice == "8":

                    servo_id = int(input("Servo ID: "))

                    presenter.set_torque(
                        servo_id,
                        False
                    )

                elif choice == "9":

                    servo_id = int(input("Servo ID: "))

                    position = presenter.read_position(servo_id)

                    print(f"Present position: {position}")

                elif choice == "10":

                    position = int(input("Target position 0..4095: "))

                    presenter.move_all(position)

                elif choice == "11":

                    results = presenter.scan_servos()

                    for servo_id, online in results.items():

                        status = "ONLINE" if online else "OFFLINE"

                        print(f"Servo ID={servo_id}: {status}")

                elif choice == "12":

                    servo_id = int(input("Servo ID: "))
                    velocity = int(input("New velocity 0..32767: "))

                    presenter.update_velocity(
                        servo_id,
                        velocity
                    )

                elif choice == "13":

                    presenter.disconnect_controller()

                elif choice == "0":

                    break

                else:

                    print("Unknown command.")

            except (ValueError, RuntimeError) as error:

                print(f"\nError: {error}")

            except Exception as error:

                print(f"\nUnexpected error: {error}")

    except KeyboardInterrupt:

        print("\nProgram interrupted.")

    finally:

        presenter.disconnect_controller()

        print("Program finished.")


if __name__ == "__main__":
    main()