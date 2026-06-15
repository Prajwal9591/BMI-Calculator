from bmi_database import init_db
from bmi_ui import BmiApp


def main() -> None:
    init_db()
    app = BmiApp()
    app.run()


if __name__ == "__main__":
    main()
