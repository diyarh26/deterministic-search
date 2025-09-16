import copy
import functools
import search
import random
import math
import itertools
from functools import lru_cache



ids = ["214034621", "213932338"]


class HarryPotterProblem(search.Problem):
    """This class implements a medical problem according to problem description file"""
    def __init__(self, initial):
        #search.Problem._init_(self, initial_state)
        formatted_state = self.convert_input_state(initial)

        super().__init__(self.make_hashable_state(formatted_state))
        self.initial = self.make_hashable_state(formatted_state)

        self.map = formatted_state.get('map', [])
        self.original_horcruxes = initial.get("horcruxes", [])
        self.voldemort_position = self.find_voldemort_position(self.map)
        self.death_eaters_paths = {name: positions for name, positions in
                                   formatted_state.get("death_eaters", [])}

        self.passable_tiles = set()

    def convert_input_state(self, state):
        """
        Convert the input state into a standardized format:
        - Convert wizards from dictionary to a list of tuples.
        - Convert death_eaters from dictionary to a list of tuples.
        """
        return {
            "map": state.get("map", []),
            "wizards": [(name, details) for name, details in state.get("wizards", {}).items()],
            "death_eaters": [(name, positions) for name, positions in state.get("death_eaters", {}).items()],
            "horcruxes": state.get("horcruxes", [])
        }

    def make_hashable_state(self, state):
        return (
            tuple((name, (tuple(details[0]), details[1])) for name, details in state['wizards']),
            tuple(state['horcruxes']),
            tuple(de[1][0] for de in state['death_eaters']),
            False,
            0
        )

    def find_voldemort_position(self, map_data):
        for i, row in enumerate(map_data):
            for j, cell in enumerate(row):
                if cell == 'V':
                    return (i, j)
        return None

    def check_full_cycle(self, path, map_data):
        """Check if the death eater completes a full cycle and opens progress."""
        for x, y in path:
            if self.is_passable(x, y, map_data):
                return True
        return False


    def actions(self, state):
            """Return the valid actions that can be executed in the given state."""
            wizards = state[0]
            horcruxes = state[1]
            death_eaters_positions = state[2]
            voldemort_killed = state[3]
            turn = state[4]

            all_wizards_actions = []
            targeted_horcruxes = list()

            next_death_eater_positions = self.get_next_death_eater_positions(death_eaters_positions,
                                                                             turn + 1)

            for wizard_data in wizards:
                wizard_name = wizard_data[0]
                position, lives = wizard_data[1]
                x, y = position
                wizard_actions = []

                if not horcruxes and wizard_name != "Harry Potter":
                    next_death_eater_positions = self.get_next_death_eater_positions(death_eaters_positions, turn + 1)
                    if self.is_passable(x, y) and (x, y) not in next_death_eater_positions:
                        wizard_actions.append(('wait', wizard_name))
                        all_wizards_actions.append(wizard_actions)
                        continue

                can_destroy_horcrux = False
                current_horcruxes = list(horcruxes)

                if (x, y) in horcruxes and (x, y) not in targeted_horcruxes:
                    death_eaters_on_tile_after_destroy = next_death_eater_positions.count((x, y))

                    if death_eaters_on_tile_after_destroy < lives:
                        targeted_horcruxes.append((x, y))
                        original_count = self.original_horcruxes.count((x, y))
                        current_count = horcruxes.count((x, y))

                        if original_count == current_count:
                            original_index = self.original_horcruxes.index((x, y))

                        else:
                            first_index = self.original_horcruxes.index((x, y))
                            original_index = self.original_horcruxes.index((x, y), first_index + 1)

                        wizard_actions.append(('destroy', wizard_name, original_index))
                        can_destroy_horcrux = True

                if not can_destroy_horcrux:
                    if wizard_name == "Harry Potter" and not horcruxes and position == self.voldemort_position:
                        wizard_actions.append(('kill', wizard_name))
                        all_wizards_actions.append(wizard_actions)
                        continue

                    potential_moves = [
                        (x + 1, y),
                        (x - 1, y),
                        (x, y + 1),
                        (x, y - 1)
                    ]

                    for new_x, new_y in potential_moves:
                        if wizard_name == "Harry Potter" and not horcruxes:
                            if self.is_passable(new_x, new_y) and (new_x, new_y):
                                death_eaters_on_tile = next_death_eater_positions.count((new_x, new_y))
                                if (new_x, new_y) in next_death_eater_positions:
                                    if death_eaters_on_tile < lives:
                                        wizard_actions.append(('move', wizard_name, (new_x, new_y)))
                                    else:
                                        continue
                                else:
                                    wizard_actions.append(('move', wizard_name, (new_x, new_y)))
                        else:
                            if self.is_passable(new_x, new_y) and (new_x, new_y) != self.voldemort_position:
                                # Count Death Eaters on the potential move tile
                                death_eaters_on_tile = next_death_eater_positions.count((new_x, new_y))
                                if (new_x, new_y) in next_death_eater_positions:
                                    if death_eaters_on_tile < lives:
                                        wizard_actions.append(('move', wizard_name, (new_x, new_y)))
                                    else:
                                        continue
                                else:
                                    wizard_actions.append(('move', wizard_name, (new_x, new_y)))

                    if not wizard_actions:
                        wizard_actions.append(('wait', wizard_name))

                all_wizards_actions.append(wizard_actions)

            return tuple(itertools.product(*all_wizards_actions))


    def get_next_death_eater_positions(self, current_death_eater_positions, turn):
        next_positions = []
        for de_name, current_pos in zip(self.death_eaters_paths.keys(), current_death_eater_positions):
            path_len = len(self.death_eaters_paths[de_name])

            next_pos_index = turn % (2 * (path_len - 1))
            if next_pos_index >= path_len:
                next_pos_index = 2 * (path_len - 1) - next_pos_index

            next_positions.append(self.death_eaters_paths[de_name][next_pos_index])
        return tuple(next_positions)


    def is_passable(self, x, y):
        """Check if the position (x, y) is passable."""
        if 0 <= x < len(self.map) and 0 <= y < len(self.map[0]):
            return self.map[x][y] != 'I'  # Assuming 'I' represents an impassable cell
        return False

    def result(self, state, action):
            """Return the state that results from executing the given action in the given state."""
            wizards = state[0]
            horcruxes = state[1]
            death_eaters_positions = state[2]
            voldemort_killed = state[3]
            turn = state[4]

            new_wizards = list(wizards)
            new_horcruxes = list(horcruxes)
            new_death_eaters_positions = list(death_eaters_positions)
            new_voldemort_killed = voldemort_killed

            for atomic_action in action:
                action_type = atomic_action[0]
                wizard_name = atomic_action[1]
                target = atomic_action[2] if len(atomic_action) > 2 else None

                for i, (wiz_name, (wiz_pos, wiz_lives)) in enumerate(new_wizards):
                    if wiz_name == wizard_name:
                        if action_type == 'move':
                            new_wizards[i] = (wiz_name, (target, wiz_lives))  # Update wizard's position
                        elif action_type == 'destroy':
                            horcrux_to_remove = self.original_horcruxes[target]
                            if horcrux_to_remove in new_horcruxes:
                                new_horcruxes.remove(horcrux_to_remove)
                        elif action_type == 'wait':
                            pass
                        elif action_type == 'kill':
                            new_voldemort_killed = True
            next_death_eater_positions = self.get_next_death_eater_positions(death_eaters_positions, turn + 1)
            for i, (wiz_name, (wiz_pos, wiz_lives)) in enumerate(new_wizards):
                if wiz_pos in next_death_eater_positions:
                    new_wizards[i] = (wiz_name, (wiz_pos, wiz_lives - 1))  # Decrease wizard's lives

            new_state = (
                tuple(new_wizards),
                tuple(new_horcruxes),
                tuple(next_death_eater_positions),
                new_voldemort_killed,
                turn + 1
            )
            return new_state


    def goal_test(self, state):
            """Return True if the state is a goal state."""
            wizards = state[0]
            voldemort_killed = state[3]
            # Check if all wizards are alive
            for wizard_name, (position, lives) in wizards:
                if lives <= 0:
                    return False

            return voldemort_killed

    @lru_cache(maxsize=2024)
    def h(self, node):
            """
            Heuristic function for A* search.
            Estimates the minimum number of moves needed to reach the goal.
            """
            h1_value = self.h1(node)
            # h2_value = self.h2(node)
            h3_value = self.h3(node)

            weight_h1 = 0.1
            weight_h2 = 0.4
            weight_h3 = 0.3

            return max(h1_value, h3_value)
            # return combined_heuristic

    @lru_cache(maxsize=2024)
    def h1(self, node):
        horcruxes = node.state[1]
        wizards = node.state[0]
        num_of_horcruxes = len(horcruxes)
        num_of_wizards = len(wizards)
        return num_of_horcruxes / num_of_wizards if num_of_wizards else float('inf')  # Handle zero wizards

    @lru_cache(maxsize=2024)
    def h2(self, node):
        """Heuristic: Estimate minimum steps to reach the goal."""
        wizards = node.state[0]
        horcruxes = node.state[1]

        wizard_positions_and_lives = {wiz_name: (wiz_pos, wiz_lives) for wiz_name, (wiz_pos, wiz_lives) in wizards}
        horcrux_positions = list(horcruxes)

        goal_distance = 0

        unassigned_wizards = list(wizard_positions_and_lives.keys())  # Start with all wizards unassigned
        for horcrux_pos in horcrux_positions:
            min_distance = float('inf')
            closest_wizard = None

            for wiz_name in unassigned_wizards:
                wiz_pos, wiz_lives = wizard_positions_and_lives[wiz_name]
                distance = self.bfs_shortest_path(wiz_pos, horcrux_pos)
                if distance < min_distance:
                    min_distance = distance
                    closest_wizard = wiz_name

            if closest_wizard:
                goal_distance += min_distance
                unassigned_wizards.remove(closest_wizard)

        if not horcrux_positions:
            harry_pos, _ = wizard_positions_and_lives.get("Harry Potter", (None, None))
            if harry_pos:
                goal_distance += self.bfs_shortest_path(harry_pos, self.voldemort_position, True)

        goal_distance += 2 * len(horcruxes)

        return goal_distance

    @lru_cache(maxsize=2024)
    def h3(self, node):
        wizards, horcruxes, death_eaters_positions, _, turn = node.state

        wizard_positions_and_lives = {wiz_name: (wiz_pos, wiz_lives) for wiz_name, (wiz_pos, wiz_lives) in wizards}
        horcrux_positions = list(horcruxes)

        goal_distance = 0

        if horcrux_positions:
            unassigned_wizards = list(wizard_positions_and_lives.keys())
            for horcrux_pos in horcrux_positions:
                min_distance = float('inf')
                closest_wizard = None

                for wiz_name in unassigned_wizards:
                    wiz_pos, wiz_lives = wizard_positions_and_lives[wiz_name]
                    distance = self.manhattan_distance(wiz_pos, horcrux_pos)
                    if distance < min_distance:
                        min_distance = distance
                        closest_wizard = wiz_name

                if closest_wizard:
                    goal_distance += min_distance
                    unassigned_wizards.remove(closest_wizard)

        if not horcruxes:
            harry_pos, _ = next(((wiz_pos, wiz_lives)
                                 for wiz_name, (wiz_pos, wiz_lives) in wizards
                                 if wiz_name == "Harry Potter"), (None, None))
            if harry_pos:
                goal_distance += self.manhattan_distance(harry_pos, self.voldemort_position)

        goal_distance += 2 * len(horcruxes)
        return goal_distance

    def wizard_horcrux_assignment(self, wizards, horcruxes):
        """Assigns each wizard to the nearest horcrux."""
        assignment = {}

        for wiz_name, (wiz_pos, wiz_lives) in wizards:
            min_distance = float('inf')
            closest_horcrux = None
            for horcrux_pos in horcruxes:
                distance = self.manhattan_distance(wiz_pos, horcrux_pos)
                if distance < min_distance:
                    min_distance = distance
                    closest_horcrux = horcrux_pos
            assignment[wiz_name] = closest_horcrux
        return assignment

    # @lru_cache(maxsize=2024)
    # def h3(self, node):
    #     state = node.state
    #     wizards = state[0]  # Wizards are now at index 0
    #     death_eaters_positions = state[2]  # Current death eaters positions are at index 2
    #     horcruxes = state[1]  # Horcruxes are now at index 1
    #
    #     def calculate_penalty(wizard_x, wizard_y):
    #         return sum(abs((3 - abs(wizard_x - dex) - abs(wizard_y - dey)) * 6)
    #                    for dex, dey in death_eaters_positions  # Use death_eaters_positions directly
    #                    if abs(wizard_x - dex) + abs(wizard_y - dey) < 1.5)
    #
    #     if len(wizards) == 1:
    #         # Only Harry Potter is present
    #         harry_position = wizards[0][1][0]
    #         harry_x, harry_y = harry_position
    #
    #         if horcruxes:
    #             # Calculate Harry's distance to the nearest horcrux
    #             min_distance = float('inf')
    #             for horcrux in horcruxes:
    #                 horcrux_x, horcrux_y = horcrux
    #                 distance = abs(harry_x - horcrux_x) + abs(harry_y - horcrux_y)
    #                 if distance < min_distance:
    #                     min_distance = distance
    #             penalty = calculate_penalty(harry_x, harry_y)
    #             return min_distance
    #         else:
    #             # Calculate Harry's distance to Voldemort
    #             voldemort_x, voldemort_y = self.voldemort_position
    #             distance_to_voldemort = abs(harry_x - voldemort_x) + abs(harry_y - voldemort_y)
    #             penalty = calculate_penalty(harry_x, harry_y)
    #             return distance_to_voldemort
    #
    #     else:
    #         # Multiple wizards are present
    #         total_distance = 0
    #         harry_position = None
    #         other_wizards_positions = []
    #
    #         # Separate Harry's position from other wizards
    #         for wizard_data in wizards:
    #             wizard_name = wizard_data[0]
    #             position, lives = wizard_data[1]
    #             if wizard_name == "Harry Potter":
    #                 harry_position = position
    #             else:
    #                 other_wizards_positions.append(position)
    #
    #         if horcruxes:
    #             if harry_position:
    #                 harry_x, harry_y = harry_position
    #                 # Initialize variables for horcruxes and Voldemort distance
    #                 min_distance_to_horcrux = float('inf')
    #                 min_distance_to_voldemort_horcrux = float('inf')
    #
    #                 # Calculate distance to the nearest horcrux
    #                 for horcrux in horcruxes:
    #                     horcrux_x, horcrux_y = horcrux
    #                     distance_to_harry = abs(harry_x - horcrux_x) + abs(harry_y - horcrux_y)
    #                     min_distance_to_horcrux = min(min_distance_to_horcrux, distance_to_harry)
    #
    #                 # Focus more on horcrux destruction (increase weight of horcrux distance)
    #                 total_distance += min_distance_to_horcrux
    #
    #                 # Apply penalty for any existing death eaters (you can adjust this as needed)
    #                 penalty = calculate_penalty(harry_x, harry_y)
    #                 total_distance += penalty
    #
    #             # Calculate other wizards' distances to the remaining horcruxes
    #             for position in other_wizards_positions:
    #                 wizard_x, wizard_y = position
    #                 min_distance = float('inf')
    #                 for horcrux in horcruxes:
    #                     horcrux_x, horcrux_y = horcrux
    #                     distance = abs(wizard_x - horcrux_x) + abs(wizard_y - horcrux_y)
    #                     if distance < min_distance:
    #                         min_distance = distance
    #                 if min_distance != float('inf'):
    #                     total_distance += min_distance
    #                 penalty = calculate_penalty(wizard_x, wizard_y)
    #                 total_distance += penalty
    #         else:
    #             # Calculate Harry's distance to Voldemort
    #             if harry_position:
    #                 harry_x, harry_y = harry_position
    #                 voldemort_x, voldemort_y = self.voldemort_position
    #                 distance_to_voldemort = abs(harry_x - voldemort_x) + abs(harry_y - voldemort_y)
    #                 penalty = calculate_penalty(harry_x, harry_y)
    #                 total_distance += distance_to_voldemort + penalty
    #
    #         return total_distance

    def bfs_shortest_path(self, start, goal, voldemort_search=False):
        rows, cols = len(self.map), len(self.map[0])
        queue = [(start, 0)]
        visited = set()
        visited.add(start)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        while queue:
            (x, y), dist = queue.pop(0)

            if (x, y) == goal:
                return dist
            for dx, dy in directions:
                new_x, new_y = x + dx, y + dy

                if 0 <= new_x < rows and 0 <= new_y < cols and (new_x, new_y) not in visited:
                    if self.map[new_x][new_y] == 'P' or (self.map[new_x][new_y] == 'V' and voldemort_search):
                        queue.append(((new_x, new_y), dist + 1))  # Add to the end of the list
                        visited.add((new_x, new_y))

        return float('inf')

    # @lru_cache(maxsize=2024)
    # def h2(self, node):
    #     """Heuristic based on distances to horcruxes and Voldemort."""
    #     wizards = node.state[0]  # Wizards are now at index 0
    #     horcruxes = node.state[1]  # Horcruxes are now at index 1
    #     voldemort_position = self.voldemort_position
    #     horcrux_distances = []
    #     wizard_distances = []
    #
    #     # Distance from each wizard to the nearest horcrux using BFS
    #     for wizard_name, (wizard_position, lives) in wizards:
    #         min_distance = float('inf')
    #         for horcrux_position in horcruxes:
    #             distance = self.bfs_shortest_path(wizard_position, horcrux_position)
    #             if distance < min_distance:
    #                 min_distance = distance
    #         wizard_distances.append(min_distance)
    #
    #     # Distance from the base to each horcrux using BFS
    #     for horcrux_position in horcruxes:
    #         distance = self.bfs_shortest_path(horcrux_position, voldemort_position)
    #         horcrux_distances.append(distance)
    #
    #     return min(wizard_distances) + min(horcrux_distances) if horcrux_distances else 0

    def manhattan_distance(self, pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def create_harrypotter_problem(game):
    return HarryPotterProblem(game)