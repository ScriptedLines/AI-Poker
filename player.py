from enum import Enum
from typing import List, Tuple
from dataclasses import dataclass
from card import Card

class PlayerAction(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    BET = "bet"
    RAISE = "raise"
    ALL_IN = "all-in"

class PlayerStatus(Enum):
    ACTIVE = "active"
    FOLDED = "folded"
    ALL_IN = "all-in"
    OUT = "out"

@dataclass
class Player:
    name: str
    stack: int
    uuid: int = 0
    status: PlayerStatus = PlayerStatus.ACTIVE
    hole_cards: List[Card] = None
    bet_amount: int = 0

    def __post_init__(self):
        if self.hole_cards is None:
            self.hole_cards = []

    def reset_for_new_hand(self):
        self.hole_cards = []
        self.status = PlayerStatus.ACTIVE if self.stack > 0 else PlayerStatus.OUT
        self.bet_amount = 0

    def can_make_action(self) -> bool:
        return self.status == PlayerStatus.ACTIVE

    def take_action(self, action: PlayerAction, amount: int = 0) -> Tuple[PlayerAction, int]:
        if action == PlayerAction.FOLD:
            self.status = PlayerStatus.FOLDED
            return action, 0

        if action == PlayerAction.CALL:
            max_bet = min(amount, self.stack)
            self.stack -= max_bet
            self.bet_amount += max_bet
            if self.stack == 0:
                self.status = PlayerStatus.ALL_IN
                return PlayerAction.ALL_IN, max_bet
            return PlayerAction.CALL, max_bet

        if action in [PlayerAction.BET, PlayerAction.RAISE]:
            max_bet = min(amount, self.stack)
            delta = max_bet - self.bet_amount

            if action == PlayerAction.RAISE:
                max_bet = min(amount - self.bet_amount, self.stack)

            self.stack -= delta
            self.bet_amount += delta

            if self.stack == 0:
                self.status = PlayerStatus.ALL_IN
                return PlayerAction.ALL_IN, max_bet

            return action, delta

        if action == PlayerAction.ALL_IN:
            actual = self.stack
            self.bet_amount += self.stack
            self.stack = 0
            self.status = PlayerStatus.ALL_IN
            return PlayerAction.ALL_IN, actual

        return action, 0

    def action(self, game_state: list[int], action_history: list) -> Tuple[PlayerAction, int]:
        # Default behavior: fold.
        return PlayerAction.FOLD, 0
