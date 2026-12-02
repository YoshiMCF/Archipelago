from random import Random
from typing import TypeVar, Generic

T = TypeVar('T')

class RandomBag(Generic[T]):
    """
    Represents a list of items. One item can be removed at a time, at random, until none are left.
    At that point the bag will refill from the initial list again.
    """

    initial_state: list[T]
    current_state: list[T] = []
    random: Random

    def __init__(self, initial_state: list[T], random: Random) -> None:
        assert initial_state, "Initial state must not be empty"
        assert random, "Random must be set"
        self.initial_state = initial_state
        self.random = random


    def take(self) -> T:
        if not self.current_state:
            self.current_state = self.initial_state.copy()

        index: int = self.random.randrange(0, len(self.current_state))
        return self.current_state.pop(index)
