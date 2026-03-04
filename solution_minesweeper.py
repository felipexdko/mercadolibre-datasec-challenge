# Python 3.11+
"""
Minesweeper Neighbouring Mines Counter.
Secure by Design: validación estricta de inputs, programación defensiva.
"""

from typing import List


def count_neighbouring_mines(board: list) -> list:
    """
    Counts neighbouring mines for each cell in a Minesweeper board.

    Parameters:
        board (list): A 2D list where 0 represents an empty space and 1
            represents a mine

    Returns:
        list: A 2D list where each cell contains the count of neighbouring
            mines, or 9 if the cell contains a mine

    Raises:
        ValueError: If board is invalid (empty, non-rectangular, invalid cells).
    """
    _validate_board(board)
    # Trabajar sobre copia para no modificar el input (inmutabilidad defensiva)
    result = _build_result_board(board)
    return result


def _validate_board(board: list) -> None:
    """Valida que board sea una matriz rectangular de 0s y 1s. Fail-safe defaults."""
    if not isinstance(board, list):
        raise ValueError("board must be a list")
    if len(board) == 0:
        raise ValueError("board cannot be empty")
    if not isinstance(board[0], list):
        raise ValueError("board must be a 2D list (matrix)")

    num_cols = len(board[0])
    if num_cols == 0:
        raise ValueError("board rows cannot be empty")

    for i, row in enumerate(board):
        if not isinstance(row, list):
            raise ValueError(f"board row {i} must be a list")
        if len(row) != num_cols:
            raise ValueError("board must be rectangular (same number of columns per row)")
        for j, cell in enumerate(row):
            if cell not in (0, 1):
                raise ValueError(
                    f"board cell ({i},{j}) must be 0 or 1, got {type(cell).__name__}"
                )


def _build_result_board(board: List[List[int]]) -> List[List[int]]:
    """
    Construye la matriz de salida con conteo de minas adyacentes.
    Complejidad O(n*m). No modifica board.
    """
    rows = len(board)
    cols = len(board[0])
    result = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        for j in range(cols):
            if board[i][j] == 1:
                result[i][j] = 9
            else:
                result[i][j] = _count_adjacent_mines(board, rows, cols, i, j)
    return result


def _count_adjacent_mines(
    board: List[List[int]], rows: int, cols: int, i: int, j: int
) -> int:
    """Cuenta minas en las 8 celdas adyacentes. Evita IndexError con límites explícitos."""
    count = 0
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == 0 and dj == 0:
                continue
            ni, nj = i + di, j + dj
            if 0 <= ni < rows and 0 <= nj < cols and board[ni][nj] == 1:
                count += 1
    return count


def format_output(result: List[List[int]]) -> str:
    
    lines = ["["]
    for row in result:
        lines.append("    " + str(row) + ",")
    if lines:
        # quitar la coma de la última fila (opcional según enunciado; se deja por consistencia)
        lines[-1] = lines[-1].rstrip(",")
    lines.append("]")
    return "\n".join(lines)


if __name__ == "__main__":
    # Prueba con el ejemplo del enunciado (formato solicitado)
    ejemplo = [
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 1, 0, 1],
        [1, 1, 0, 0],
    ]
    result = count_neighbouring_mines(ejemplo)
    print(format_output(result))
