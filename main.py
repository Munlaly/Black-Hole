from run import run
from views.main_window import MainWindow
from model import GameModel
from persistence import JsonPersistence

if __name__ == "__main__":

    class App(MainWindow):
        def __init__(self):
            test_model = GameModel()
            test_persistence = JsonPersistence()
            super().__init__(model=test_model, persistence=test_persistence)

    run(App)
