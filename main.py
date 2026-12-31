
import matplotlib

matplotlib.use("TkAgg")

from paths import ensure_directories
from gui import Application


def main():
    ensure_directories()

    app = Application()
    app.mainloop()


if __name__ == "__main__":
    main()
