from abc import abstractmethod
import sys
import random
import time
from typing import Union
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QGridLayout,
    QSizePolicy,
    QApplication,
    QHBoxLayout,
    QRadioButton,
    QCheckBox,
    QSlider,
    QGraphicsScene,
    QGraphicsView,
)
from PyQt6.QtGui import QPen, QBrush, QColor
from PyQt6.QtCore import Qt, QTimer

from enum import Enum
from grid2d import Grid2D

Debug = False


class Content(Enum):
    Empty = 0
    Sand = 1
    Rock = 2


class Action(Enum):
    Sand = 0
    Rock = 1
    Erase = 2
    BigErase = 3


class Sand_Base:
    def __init__(self, width: int = 50, height: int = 50, side: int = 14):
        super().__init__()

        self.__grid__ = Grid2D(width, height, Content.Empty)
        self.__width__ = width
        self.__height__ = height
        self.__side__ = side

    def get_cell(self, x: int, y: int) -> Content:
        """
        Add helpers to get and set cell values in the tic tac toe grid.
        """
        return self.__grid__.get(x, y)

    def set_cell(self, x: int, y: int, value: Content):
        """
        Add helpers to get and set cell values in the tic tac toe grid.
        """
        self.__grid__.set(x, y, value)

    def replay_game(self):
        """
        Clear the game board.
        """
        self.__grid__.clear_all()

    def in_bounds(self, x, y):
        return self.__grid__.in_bounds(x, y)
    
    def randrange(self, x):
        return random.randrange(x)

    def get_height(self):
        return self.__height__
    
    def get_width(self):
        return self.__width__
    
    @abstractmethod
    def is_move_ok(self, x_from, y_from, x_to, y_to) -> bool:
        pass

    @abstractmethod
    def do_move(self, x_from: int, y_from: int, x_to: int, y_to: int):
        pass

    @abstractmethod
    def do_gravity(self, x: int, y: int):
        pass

    @abstractmethod
    def do_whole_grid(self, brownian: int):
        pass

    @abstractmethod
    def do_brownian(self, x: int, y: int, brownian: int):
        pass


class GameOfSand_Window(QMainWindow):
    def __init__(self, game: Sand_Base):
        super().__init__()
        self.__game__ = game

        self.__gridWidth__ = self.__game__.__width__
        self.__gridHeight__ = self.__game__.__height__
        self.__sideLength__ = self.__game__.__side__

        self.__mouseDown__ = False
        self.__gravityEnabled__ = True
        self.__brownianEnabled__ = True
        self.__brownianValue__ = 20

        self.__lastFrameTime__ = time.time() * 1000
        self.__fpsCount__ = 0
        self.__fpsEnabled__ = True

        self.__action__ = Action.Sand  # Set a default value
        self.__lastMousePos__ = None

        self.__initUi__()

    def __initUi__(self):
        self.setWindowTitle("Game of Sand")
        self.setGeometry(100, 100, self.__gridWidth__ * self.__sideLength__ + 100, self.__gridHeight__ * self.__sideLength__ + 170)

        self.__timer__ = QTimer(self)
        self.__timer__.timeout.connect(self.__sandAction__)
        self.__timerInterval__ = 1000 // 60  # milliseconds
        self.__timer__.start(self.__timerInterval__)

        centralWidget = QWidget(self)
        self.setCentralWidget(centralWidget)

        gLayout = QGridLayout(centralWidget)
        self.__toolbarWidget__ = QWidget(centralWidget)
        self.__hToolbarLayout__ = QHBoxLayout(self.__toolbarWidget__)

        self.__gravityCheckbox__ = QCheckBox("Gravity")
        self.__gravityCheckbox__.setChecked(self.__gravityEnabled__)
        self.__gravityCheckbox__.stateChanged.connect(self.__toggle_gravity__)
        self.__hToolbarLayout__.addWidget(self.__gravityCheckbox__)

        self.__brownianCheckbox__ = QCheckBox("Brownian")
        self.__brownianCheckbox__.setChecked(self.__brownianEnabled__)
        self.__brownianCheckbox__.stateChanged.connect(self.__toggle_brownian__)
        self.__hToolbarLayout__.addWidget(self.__brownianCheckbox__)

        self.__brownianSlider__ = QSlider()
        self.__brownianSlider__.setMinimum(0)
        self.__brownianSlider__.setMaximum(100)
        self.__brownianSlider__.setValue(self.__brownianValue__)
        self.__brownianSlider__.setOrientation(Qt.Orientation.Horizontal)
        self.__brownianSlider__.valueChanged.connect(self.__update_brownian_value__)
        self.__hToolbarLayout__.addWidget(self.__brownianSlider__)

        self.__sandRadio__ = QRadioButton("Sand")
        self.__sandRadio__.setChecked(True)
        self.__sandRadio__.toggled.connect(self.__update_content__)
        self.__hToolbarLayout__.addWidget(self.__sandRadio__)

        self.__rockRadio__ = QRadioButton("Rock")
        self.__rockRadio__.toggled.connect(self.__update_content__)
        self.__hToolbarLayout__.addWidget(self.__rockRadio__)

        self.__eraseRadio__ = QRadioButton("Erase")
        self.__eraseRadio__.toggled.connect(self.__update_content__)
        self.__hToolbarLayout__.addWidget(self.__eraseRadio__)

        self.__bigeraseRadio__ = QRadioButton("BigErase")
        self.__bigeraseRadio__.toggled.connect(self.__update_content__)
        self.__hToolbarLayout__.addWidget(self.__bigeraseRadio__)

        self.__fpsLabel__ = QLabel("0", self.__toolbarWidget__)
        self.__fpsLabel__.setFixedWidth(50)
        self.__hToolbarLayout__.addWidget(self.__fpsLabel__)

        gLayout.addWidget(self.__toolbarWidget__, 0, 0)

        canvasWidget = QWidget(centralWidget)
        canvasLayout = QGridLayout(canvasWidget)

        self.__scene__ = QGraphicsScene(centralWidget)
        self.__view__ = QGraphicsView(self.__scene__, centralWidget)
        self.__view__.setGeometry(
            10,
            10,
            self.__gridWidth__ * self.__sideLength__,
            self.__gridHeight__ * self.__sideLength__,
        )
        self.__view__.setSceneRect(0, 0, self.__gridWidth__ * self.__sideLength__, self.__gridHeight__ * self.__sideLength__)

        self.__view__.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.__view__.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Connect mouse events to the scene
        self.__view__.mousePressEvent = self.__sceneMousePressEvent__
        self.__view__.mouseMoveEvent = self.__sceneMouseMoveEvent__
        self.__view__.mouseReleaseEvent = self.__sceneMouseReleaseEvent__
        
        self.__view__.setStyleSheet("border: 2px solid black; background-color: white;")

        canvasLayout.addWidget(self.__view__, 0, 1)

        canvasLayout.setColumnStretch(0, 1)  # Set stretch factor to 1
        canvasLayout.setColumnStretch(1, 0)  # Set stretch factor to 0
        canvasLayout.setColumnStretch(2, 1)  # Set stretch factor to 1

        gLayout.addWidget(canvasWidget, 2, 0)
        # Set the first row (row 0) to autosize
        gLayout.setRowMinimumHeight(0, 0)

        gLayout.setRowStretch(0, 0)  # Set stretch factor to 0
        gLayout.setRowStretch(1, 1)  # Set stretch factor to 1
        gLayout.setRowStretch(2, 0)  # Set stretch factor to 0
        gLayout.setRowStretch(3, 1)  # Set stretch factor to 1
        gLayout.setRowStretch(4, 0)  # Set stretch factor to 0

        if self.__sandRadio__.isChecked():
            self.__action__ = Action.Sand
        elif self.__rockRadio__.isChecked():
            self.__action__ = Action.Rock
        elif self.__eraseRadio__.isChecked():
            self.__action__ = Action.Erase
        elif self.__bigeraseRadio__.isChecked():
            self.__action__ = Action.BigErase
        
        # At the button add two buttons, play again and exit that are equally spaced at the bottom
        playAgainButton = QPushButton("Play Again")
        playAgainButton.clicked.connect(self.__replay_game__)
        playAgainButton.setFixedHeight(50)
        playAgainButton.setFixedWidth(100)
        playAgainButton.setStyleSheet("color : green; font-size: 16px;")

        exitButton = QPushButton("Exit")
        exitButton.clicked.connect(self.close)
        exitButton.setFixedHeight(50)
        exitButton.setFixedWidth(100)
        exitButton.setStyleSheet("color : blue; font-size: 16px;")

        # Add them at the bottom and not in the current toolbar. Create another layout at the bottom
        self.__bottomToolbarWidget__ = QWidget(centralWidget)
        self.__hBottomToolbarLayout__ = QHBoxLayout(self.__bottomToolbarWidget__)
        self.__hBottomToolbarLayout__.addWidget(playAgainButton)
        self.__hBottomToolbarLayout__.addWidget(exitButton)
        
        gLayout.addWidget(self.__bottomToolbarWidget__, 4, 0)


    def __toggle_gravity__(self):
        self.__gravityEnabled__ = not self.__gravityEnabled__

    def __toggle_brownian__(self):
        self.__brownianEnabled__ = not self.__brownianEnabled__

    def __update_brownian_value__(self, value):
        self.__brownianValue__ = value

    def __update_content__(self):
        sender = self.sender()
        if sender.isChecked():
            content = sender.text()
            if content == "Sand":
                self.__action__ = Action.Sand
            elif content == "Rock":
                self.__action__ = Action.Rock
            elif content == "Erase":
                self.__action__ = Action.Erase
            elif content == "BigErase":
                self.__action__ = Action.BigErase

    def __big_erase__(self, x, y):
        rad = 4
        x1 = x - rad
        y1 = y - rad
        x2 = x + rad
        y2 = y + rad

        for ey in range(y1, y2 + 1):
            for ex in range(x1, x2 + 1):
                if self.__in_bounds__(ex, ey) and (x - ex) ** 2 + (y - ey) ** 2 <= rad**2:
                    self.__set_cell__(ex, ey, Content.Empty)

    def __sceneMousePressEvent__(self, event):
        if Debug:
            print("mousePressEvent", event)
        self.__mouseDown__ = True
        self.__handleMouse__(event)

    def __sceneMouseMoveEvent__(self, event):
        if self.__mouseDown__:
            if Debug:
                print("mouseMoveEvent", event)
            self.__handleMouse__(event)

    def __sceneMouseReleaseEvent__(self, event):
        if Debug:
            print("mouseReleaseEvent", event)
        self.__mouseDown__ = False
        self.__lastMousePos__ = None

    def __handleMouse__(self, event):
        scenePos = event.pos()

        if Debug:
            print("do_mouse", scenePos)
        x = scenePos.x() // self.__sideLength__
        y = scenePos.y() // self.__sideLength__

        self.__lastMousePos__ = (x, y)
        self.__handleContent__()

    def __handleContent__(self):
        if self.__lastMousePos__ is None:
            return

        (x, y) = self.__lastMousePos__

        if Debug:
            print("x:", x, "y:", y)

        if self.__in_bounds__(x, y):
            if self.__action__ == Action.Sand:
                self.__set_cell__(x, y, Content.Sand)
            elif self.__action__ == Action.Rock:
                self.__set_cell__(x, y, Content.Rock)
            elif self.__action__ == Action.Erase:
                self.__set_cell__(x, y, Content.Empty)
            elif self.__action__ == Action.BigErase:
                self.__big_erase__(x, y)
        else:
            if Debug:
                print("out of bounds", self.__lastMousePos__)

    def __sandAction__(self):
        self.__handleContent__()
        if self.__gravityEnabled__:
            val = self.__brownianValue__ if self.__brownianEnabled__ else 0
            self.__do_whole_grid__(val)
        self.__updateGridCanvas__()

    def __updateGridCanvas__(self):
        self.__scene__.clear()
        for y in range(self.__gridHeight__):
            for x in range(self.__gridWidth__):
                val = self.__get_cell__(x, y)
                if val != Content.Empty:
                    if val == Content.Rock:
                        color = "black"
                    elif val == Content.Sand:
                        color = "yellow"
                    else:
                        color = "orange"  # For debugging

                    self.__scene__.addRect(
                        x * self.__sideLength__,
                        y * self.__sideLength__,
                        self.__sideLength__,
                        self.__sideLength__,
                        pen=QPen(Qt.GlobalColor.black),
                        brush=QBrush(QColor(color)),
                    )
                    
        if self.__action__ == Action.BigErase and self.__mouseDown__ and self.__lastMousePos__:
            rad = 4
            diam = 2 * rad
            (x, y) = self.__lastMousePos__
            x1 = x - rad
            y1 = y - rad
            self.__scene__.addEllipse(
                1 + x1 * self.__sideLength__,
                1 + y1 * self.__sideLength__,
                1 + diam * self.__sideLength__,
                1 + diam * self.__sideLength__,
                brush=QBrush(QColor("red")),
            )

        self.__update_fps__()

    def __update_fps__(self):
        self.__fpsCount__ += 1
        if self.__fpsCount__ >= 40:
            currentTime = time.time() * 1000
            deltaTime = currentTime - self.__lastFrameTime__
            fps = int(1000 / (deltaTime / self.__fpsCount__)) if deltaTime > 0 else 0
            self.__lastFrameTime__ = currentTime
            self.__fpsCount__ = 0

            if self.__fpsEnabled__:
                self.__fpsLabel__.setText(str(fps))

    def __do_move__(self, x_from: int, y_from: int, x_to: int, y_to: int) -> None:
        self.__game__.do_move(x_from, y_from, x_to, y_to)

    def __is_move_ok__(self, x_from, y_from, x_to, y_to):
        ret = self.__game__.is_move_ok(x_from, y_from, x_to, y_to)
        return False if ret is None else ret

    def __do_gravity__(self, x, y):
        self.__game__.do_gravity(x, y)

    def __do_whole_grid__(self, brownian):
        self.__game__.do_whole_grid(brownian)

    def __do_brownian__(self, x, y, brownian):
        self.__game__.do_brownian(x, y, brownian)

    def __set_cell__(self, row: int, col: int, value: Content):
        self.__game__.set_cell(row, col, value)

    def __get_cell__(self, row: int, col: int) -> Content:
        return self.__game__.get_cell(row, col)

    def __replay_game__(self):
        self.__game__.replay_game()

    def __in_bounds__(self, x, y):
        return self.__game__.in_bounds(x, y)


def main():
    app = QApplication(sys.argv)
    window = GameOfSand_Window(Sand_Base())
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    Debug = False

    main()
