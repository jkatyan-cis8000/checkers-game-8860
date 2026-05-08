#!/usr/bin/env python3
"""
Checkers (Draughts) Game
An 8x8 board game with turn alternation, capture, and kinging rules.
"""

import sys


class CheckersGame:
    def __init__(self):
        """Initialize the game with a standard 8x8 board."""
        self.board_size = 8
        self.current_player = 'X'  # Player X starts (bottom of board)
        self.game_over = False
        self.board = self.create_board()

    def create_board(self):
        """Create an 8x8 board with pieces in starting positions."""
        board = []
        for row in range(self.board_size):
            row_pieces = []
            for col in range(self.board_size):
                # Only dark squares (where row+col is odd) have pieces
                if (row + col) % 2 == 1:
                    # Player O pieces (top 3 rows)
                    if row < 3:
                        row_pieces.append('O')
                    # Player X pieces (bottom 3 rows)
                    elif row > 4:
                        row_pieces.append('X')
                    else:
                        row_pieces.append('.')
                else:
                    row_pieces.append('.')
            board.append(row_pieces)
        return board

    def display_board(self):
        """Display the current board state with coordinates."""
        print("\n  ", end="")
        for col in range(self.board_size):
            print(f" {chr(ord('a') + col)} ", end="")
        print()

        for row in range(self.board_size):
            print(f"{row + 1} ", end="")
            for col in range(self.board_size):
                print(f" {self.board[row][col]} ", end="")
            print()
        print()

    def parse_position(self, pos_str):
        """Parse position string like 'e6' to (row, col) tuple."""
        if len(pos_str) != 2:
            return None
        try:
            col = ord(pos_str[0].lower()) - ord('a')
            row = int(pos_str[1]) - 1
            if 0 <= row < self.board_size and 0 <= col < self.board_size:
                return (row, col)
        except ValueError:
            pass
        return None

    def is_valid_move(self, start, end, player):
        """Check if a move is valid for the given player."""
        start_row, start_col = start
        end_row, end_col = end

        # Check if positions are valid
        if not (0 <= start_row < self.board_size and 0 <= start_col < self.board_size and
                0 <= end_row < self.board_size and 0 <= end_col < self.board_size):
            return False, "Invalid position"

        # Check if start has player's piece
        if self.board[start_row][start_col] not in [player, player.lower()]:
            return False, "No your piece at start position"

        # Check if end is empty
        if self.board[end_row][end_col] != '.':
            return False, "End position not empty"

        piece = self.board[start_row][start_col]
        is_king = piece == player.lower()
        row_diff = end_row - start_row
        col_diff = end_col - start_col

        # Check direction (X moves up = negative row diff, O moves down = positive row diff)
        # Kings can move in both directions
        if not is_king:
            if player == 'X' and row_diff > 0:
                return False, "X pieces can only move up"
            if player == 'O' and row_diff < 0:
                return False, "O pieces can only move down"

        # Check if it's a valid move (1 or 2 squares diagonally)
        abs_row_diff = abs(row_diff)
        abs_col_diff = abs(col_diff)

        if abs_row_diff == 1 and abs_col_diff == 1:
            # Regular move
            return True, "Valid move"
        elif abs_row_diff == 2 and abs_col_diff == 2:
            # Capture move
            mid_row = (start_row + end_row) // 2
            mid_col = (start_col + end_col) // 2
            mid_piece = self.board[mid_row][mid_col]
            # Check if there's an opponent's piece to capture
            if mid_piece == '.' or mid_piece == player or mid_piece == player.lower():
                return False, "No piece to capture"
            return True, "Valid capture"
        else:
            return False, "Invalid move distance"

    def execute_move(self, start, end):
        """Execute a move and return if it was a capture."""
        start_row, start_col = start
        end_row, end_col = end

        piece = self.board[start_row][start_col]
        self.board[start_row][start_col] = '.'
        self.board[end_row][end_col] = piece

        # Check if capture occurred
        row_diff = end_row - start_row
        col_diff = end_col - start_col

        if abs(row_diff) == 2 and abs(col_diff) == 2:
            mid_row = (start_row + end_row) // 2
            mid_col = (start_col + end_col) // 2
            self.board[mid_row][mid_col] = '.'
            return True  # Was a capture

        return False  # Was not a capture

    def check_kinging(self, row, col):
        """Check if a piece should be kinged and upgrade if needed."""
        piece = self.board[row][col]
        if self.current_player == 'X' and row == 0 and piece == 'X':
            self.board[row][col] = 'x'
            print("X piece kinged!")
            return True
        elif self.current_player == 'O' and row == self.board_size - 1 and piece == 'O':
            self.board[row][col] = 'o'
            print("O piece kinged!")
            return True
        return False

    def check_win(self):
        """Check if there's a winner."""
        player_x_count = 0
        player_o_count = 0

        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row][col] in ['X', 'x']:
                    player_x_count += 1
                elif self.board[row][col] in ['O', 'o']:
                    player_o_count += 1

        if player_x_count == 0:
            self.game_over = True
            return 'O'
        elif player_o_count == 0:
            self.game_over = True
            return 'X'

        return None

    def get_valid_moves_for_piece(self, start):
        """Get all valid moves for a piece at start position."""
        start_row, start_col = start
        moves = []

        piece = self.board[start_row][start_col]
        is_king = piece == self.current_player.lower()

        # Check all 4 diagonal directions
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for dr, dc in directions:
            # Check regular move (1 square)
            end_row = start_row + dr
            end_col = start_col + dc
            if 0 <= end_row < self.board_size and 0 <= end_col < self.board_size:
                if self.board[end_row][end_col] == '.':
                    if is_king or (dr < 0 and self.current_player == 'X') or (dr > 0 and self.current_player == 'O'):
                        moves.append((end_row, end_col))

            # Check capture move (2 squares)
            end_row = start_row + 2 * dr
            end_col = start_col + 2 * dc
            if 0 <= end_row < self.board_size and 0 <= end_col < self.board_size:
                if self.board[end_row][end_col] == '.':
                    mid_row = start_row + dr
                    mid_col = start_col + dc
                    mid_piece = self.board[mid_row][mid_col]
                    if mid_piece != '.' and mid_piece not in [self.current_player, self.current_player.lower()]:
                        moves.append((end_row, end_col))

        return moves

    def has_any_valid_moves(self, player):
        """Check if the given player has any valid moves."""
        for row in range(self.board_size):
            for col in range(self.board_size):
                piece = self.board[row][col]
                if piece in [player, player.lower()]:
                    moves = self.get_valid_moves_for_piece((row, col))
                    if moves:
                        return True
        return False

    def play(self):
        """Main game loop."""
        print("=" * 50)
        print("       CHECKERS GAME")
        print("=" * 50)
        print("\nPlayers:")
        print("  Player X: Bottom of board (moves up)")
        print("  Player O: Top of board (moves down)")
        print("\nNotation: Use letters a-h for columns, 1-8 for rows")
        print("  Example: 'e6-d5' moves piece from e6 to d5")
        print("  Captures: 'e6-c4' jumps over a piece to capture it")
        print("  Kings: Reach the opposite side to become king (lowercase)")
        print("\nType 'quit' to exit the game\n")

        self.display_board()

        while not self.game_over:
            print(f"\n--- Player {self.current_player}'s Turn ---")

            # Check if current player has any valid moves
            if not self.has_any_valid_moves(self.current_player):
                winner = 'O' if self.current_player == 'X' else 'X'
                print(f"\nPlayer {self.current_player} has no valid moves!")
                print(f"Player {winner} wins!")
                self.game_over = True
                break

            # Get player's move
            move_str = input(f"Player {self.current_player}, enter your move (e.g., e6-d5): ").strip()

            if move_str.lower() == 'quit':
                print("Game ended by player.")
                break

            # Parse the move
            if '-' not in move_str:
                print("Invalid format! Use 'start-end' notation (e.g., e6-d5)")
                continue

            parts = move_str.split('-')
            if len(parts) != 2:
                print("Invalid format! Use 'start-end' notation (e.g., e6-d5)")
                continue

            start_pos = self.parse_position(parts[0])
            end_pos = self.parse_position(parts[1])

            if start_pos is None or end_pos is None:
                print("Invalid position! Use format like e6, a1, h8")
                continue

            # Validate the move
            valid, message = self.is_valid_move(start_pos, end_pos, self.current_player)

            if not valid:
                print(f"Invalid move: {message}")
                continue

            # Execute the move
            was_capture = self.execute_move(start_pos, end_pos)

            # Check for kinging
            self.check_kinging(end_pos[0], end_pos[1])

            self.display_board()

            # Check for win
            winner = self.check_win()
            if winner:
                print(f"\n{'=' * 50}")
                print(f"       PLAYER {winner} WINS!")
                print(f"{'=' * 50}")
                break

            # Switch turns
            if was_capture:
                print(f"Capture! Player {self.current_player} captured a piece.")
                # Note: Simple version doesn't enforce multi-jump
                # In standard rules, you must continue jumping if another capture is available
                # This would require implementing a multi-jump mechanic

            self.current_player = 'O' if self.current_player == 'X' else 'X'

        print("\nThanks for playing!")


def main():
    """Main entry point."""
    game = CheckersGame()
    game.play()


if __name__ == "__main__":
    main()
