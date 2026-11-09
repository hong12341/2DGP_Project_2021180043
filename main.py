import game_framework
import title_state
from game_config import SCREEN_HEIGHT, SCREEN_WIDTH


if __name__ == "__main__":
    game_framework.run(
        title_state,
        SCREEN_WIDTH,
        SCREEN_HEIGHT,
    )