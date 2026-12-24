"""Simple console View. Dynamixel Wizard remains the external GUI."""
class ConsoleView:
    def show_message(self, message: str):
        print(message)

    def show_configs(self, configs):
        if not configs:
            print("Configuration list is empty.")
            return
        print("\nID | Name | Goal Position | Profile Velocity")
        print("-" * 52)
        for c in configs:
            print(f"{c.servo_id:2} | {c.name} | {c.goal_position:4} | {c.profile_velocity}")
