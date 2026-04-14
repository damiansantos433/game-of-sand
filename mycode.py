import sys
from typing import Union
from PyQt6.QtWidgets import QApplication

from game_base import Sand_Base, GameOfSand_Window, Content, Action


class Game_Of_Sand(Sand_Base):
    def __init__(self, width: int = 50, height: int = 50, side: int = 14):
        super().__init__(width, height, side)

    def is_move_ok(self, x_from: int, y_from: int, x_to: int, y_to: int) -> bool:
        """
        You will be given source (x_from, y_from) and destination (x_to, y_to) for one of the five possible moves.
        Assume (x_from, y_from) is in bounds and contains sand.
        Check if moving to (x_to, y_to) ok, Return True if the move is ok, or False otherwise.
        A move is ok if it meets the following criteria:
            1. The destintion is in bounds (hint use the self.in_bounds method)
            2. The to destination is empty (no sand and no rock)
            3. It does not violate the corner rule (see the website)
        Hint: You can access the grid using self.get_cell(x, y)
        """
        # TODO: Fill in method body
        # Replace pass with your code
        if not self.in_bounds(x_to, y_to):
            return False
        
        if self.get_cell(x_to, y_to) != Content.Empty:
            return False
        
        if x_to == x_from:
            return True
        
        if y_to == y_from:
            return True
        
        if self.get_cell(x_to, y_to - 1) != Content.Empty:
            return False
        
        return True


    def do_move(self, x_from: int, y_from: int, x_to: int, y_to: int):
        """
        Given (x_from, y_from) with a sand, and (x_to, y_to).
        Move the sand to (x_to, y_to)
        Assume that this is a legal move: all coordinates are in bounds, and (x_to, y_to) is empty.
        Steps:
            1. Set the from position to empty
            2. Set the to position to be sand
        Hint: You can use self.set_cell(x, y, Content.Sand) to set a cell to sand
        """
        # TODO: Fill in method body
        # Replace pass with your code
        self.set_cell(x_from, y_from, Content.Empty) 

        self.set_cell(x_to, y_to, Content.Sand)

    def do_gravity(self, x: int, y: int):
        """
        In order to apply gravity to a position in the grid, do the following.
            1. Check if position (x, y) is in bounds
            2. Check that there is sand at (x, y)
            3. Try to make one move and only one move, in the following order, if the move is valid:
                a. Move down
                b. Move down-left
                c. Move down-right
                d. Do nothing

        Hint: call is_move_ok() and only perform the move if it returns True using do_move()
        """
        # TODO: Fill in method body
        # Replace pass with your code
        if self.in_bounds(x, y):
            if self.get_cell(x, y) == Content.Sand:
                if self.is_move_ok(x, y, x, y + 1):
                    self.do_move(x, y, x, y + 1)

                elif self.is_move_ok(x, y, x - 1, y + 1):
                    self.do_move(x, y, x - 1, y + 1)

                elif self.is_move_ok(x, y, x + 1, y + 1):
                    self.do_move(x, y, x + 1, y + 1)

                


                

    def do_whole_grid(self, brownian: int):
        """
        Do one round of gravity and brownian over the whole grid.
        Remember to go from bottom to top for y and for every row go from left to right for x. This is critically important.
        Hint: Use range() and reversed() functions on the grid.width and grid.height.
        Hint: You should just call do_gravity() and do_brownian() on each cell in that order.
        Hint: Be sure to pass brownian parameter to do_brownian()
        """
        # TODO: Fill in method body
        # Replace pass with your code
        for y in reversed(range(self.get_height())):
            for x in range(self.get_width()):
                self.do_gravity(x, y)
                self.do_brownian(x, y, brownian)
            


    def do_brownian(self, x: int, y: int, brownian: int):
        """
        In order to apply brownian to a position in the grid, do the following.
            1. Check if position (x, y) is in bounds
            2. Check that there is sand at (x, y)
            3. Create a random number from 0 to 100 using: num = self.randrange(100)
            4. If num < brownian - do brownian - otherwise do nothing.
            5. Decide whether to move to the left or right by flipping a coin: coin = self.randrange(2)
            6. If coin == 0 move the sand left otherwise move the sand right. If the move is not ok, do not try the other direction.
        Hint: call is_move_ok() and only perform the move if it returns True using do_move()
        """
        # TODO: Fill in method body
        # Replace pass with your code
        

        if self.in_bounds(x, y):
            if self.get_cell(x, y) == Content.Sand:
                num = self.randrange(100)
                if num < brownian:
                    coin = self.randrange(2)
                    if coin == 0:
                        if self.is_move_ok(x, y, x - 1, y):
                            self.do_move(x, y, x - 1, y)
                    if coin == 1:
                        if self.is_move_ok(x, y, x + 1, y):
                            self.do_move(x, y, x + 1, y)


                


#
# DO NOT MODIFY ANYTHING BELOW THIS LINE
# --------------------------------------
#


def main():
    app = QApplication(sys.argv)
    window = GameOfSand_Window(Game_Of_Sand())
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
