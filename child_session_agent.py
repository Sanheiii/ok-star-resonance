"""Run ok-script's agent with relative camera input on the child desktop."""

from src.interaction.relative_mouse import send_relative_mouse_input
from src.ok_script_runtime import configure_ok_script_runtime


def move_relative(self, hwnd, dx, dy):
    self._front(hwnd)
    send_relative_mouse_input(dx, dy)


def run_agent():
    configure_ok_script_runtime()
    from ok.child_session import agent_input
    from ok.child_session.agent import main

    agent_input.Input.move_relative = move_relative
    return main()


if __name__ == "__main__":
    raise SystemExit(run_agent())
