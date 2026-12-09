'''
Shared helpers used by both the admin portal and the reservation page.
'''

# Set to 1 if the team stores rows/seats starting at 1 in the database.
# Leave at 0 if they are stored starting at 0.
INDEX_OFFSET = 0

ROWS = 12
SEATS_PER_ROW = 4


'''
Function to generate cost matrix for flights
Input: none
Output: Returns a 12 x 4 matrix of prices
'''
def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix


def build_seating_chart(reservations):
    """Return a 12 x 4 grid: 'O' = open, 'X' = taken."""
    chart = [["O"] * SEATS_PER_ROW for _ in range(ROWS)]
    for r in reservations:
        row = r.seatRow - INDEX_OFFSET
        col = r.seatColumn - INDEX_OFFSET
        if 0 <= row < ROWS and 0 <= col < SEATS_PER_ROW:
            chart[row][col] = "X"
    return chart


def calculate_total_sales(reservations):
    """Add up the price of every reserved seat using the cost matrix."""
    costs = get_cost_matrix()
    total = 0
    for r in reservations:
        row = r.seatRow - INDEX_OFFSET
        col = r.seatColumn - INDEX_OFFSET
        if 0 <= row < ROWS and 0 <= col < SEATS_PER_ROW:
            total += costs[row][col]
    return total
