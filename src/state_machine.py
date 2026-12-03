class State:
    is_overlay = False

    def __init__(self, game):
        self.game = game

    def enter(self, **kwargs):
        pass

    def exit(self):
        pass

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, surface):
        pass


class StateMachine:
    def __init__(self):
        self.states = {}
        self.stack = []

    def register(self, name, state):
        self.states[name] = state

    @property
    def current(self):
        return self.stack[-1] if self.stack else None

    @property
    def current_name(self):
        current = self.current
        for name, state in self.states.items():
            if state is current:
                return name
        return None

    def change(self, name, **kwargs):
        while self.stack:
            self.stack.pop().exit()
        self.push(name, **kwargs)

    def push(self, name, **kwargs):
        state = self.states[name]
        self.stack.append(state)
        state.enter(**kwargs)

    def pop(self):
        if len(self.stack) > 1:
            self.stack.pop().exit()

    def handle_event(self, event):
        if self.current:
            self.current.handle_event(event)

    def update(self):
        if self.current:
            self.current.update()

    def draw(self, surface):
        start = len(self.stack) - 1
        while start > 0 and self.stack[start].is_overlay:
            start -= 1
        for state in self.stack[start:]:
            state.draw(surface)
