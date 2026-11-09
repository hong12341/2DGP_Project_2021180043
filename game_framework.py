from pico2d import close_canvas, delay, get_events, get_time, open_canvas, update_canvas
from pico2d import SDL_QUIT


_current_state = None
_running = False


def change_state(next_state):
    global _current_state

    if _current_state is next_state:
        return
    if _current_state is not None:
        _current_state.exit()
    _current_state = next_state
    if _current_state is not None:
        _current_state.enter()


def quit():
    global _running
    _running = False


def run(initial_state, width, height):
    global _current_state, _running

    open_canvas(width, height)
    _running = True
    try:
        change_state(initial_state)
        previous_time = get_time()

        while _running and _current_state is not None:
            for event in get_events():
                if event.type == SDL_QUIT:
                    quit()
                    break
                if _current_state is not None:
                    _current_state.handle_events(event)

            if not _running or _current_state is None:
                break

            now = get_time()
            delta_time = min(now - previous_time, 0.05)
            previous_time = now
            _current_state.update(delta_time)
            if _current_state is not None:
                _current_state.draw()
                update_canvas()
            delay(0.01)
    finally:
        if _current_state is not None:
            _current_state.exit()
        _current_state = None
        close_canvas()
        _running = False