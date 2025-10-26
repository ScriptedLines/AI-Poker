from enum import Enum
from card import Deck, Card
from player import PlayerAction
import random

class GamePhase(Enum):
    PRE_FLOP = 1
    FLOP = 2
    TURN = 3
    RIVER = 4
    SHOWDOWN = 5

class PokerGame:
    def __init__(self, players: list, big_blind: int = 20):
        self.players = players
        self.big_blind = big_blind
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_bet = big_blind
        self.phase = GamePhase.PRE_FLOP
        self.active_player_index = 0
        self.action_history = []

    def start_new_hand(self):
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_bet = self.big_blind
        self.phase = GamePhase.PRE_FLOP
        self.active_player_index = 0
        for player in self.players:
            player.reset_for_new_hand()
            player.hole_cards = self.deck.deal(2)
        # (Blind posting and other mechanics can be added here)

    def advance_game_phase(self):
        # Reset each player's bet amount for the new betting round
        for player in self.players:
            player.bet_amount = 0

        # Optionally, you can also reset the current bet to a baseline value if desired
        self.current_bet = self.big_blind  # or 0 if that fits your design

        if self.phase == GamePhase.PRE_FLOP:
            self.community_cards = self.deck.deal(3)
            self.phase = GamePhase.FLOP
        elif self.phase == GamePhase.FLOP:
            self.community_cards += self.deck.deal(1)
            self.phase = GamePhase.TURN
        elif self.phase == GamePhase.TURN:
            self.community_cards += self.deck.deal(1)
            self.phase = GamePhase.RIVER
        elif self.phase == GamePhase.RIVER:
            self.phase = GamePhase.SHOWDOWN

    def num_active_players(self) -> int:
        return sum(1 for player in self.players if player.status == "active" or player.status == "all-in")

    def player_action(self, action: PlayerAction, amount: int):
        player = self.players[self.active_player_index]
        executed_action, actual_amount = player.take_action(action, amount)
        self.action_history.append((player.name, executed_action, actual_amount))
        
        # Print the action taken by the current player (bot or human)
        print(f"{player.name} performed {executed_action.name} with amount {actual_amount}")
        
        if executed_action in [PlayerAction.BET, PlayerAction.RAISE]:
            self.current_bet = max(self.current_bet, actual_amount)
        self.pot = max(0, self.pot + actual_amount)
        
        self.active_player_index = (self.active_player_index + 1) % len(self.players)

    def get_player_input(self):
        active_player = self.players[self.active_player_index]
        action, amount = active_player.action(self._get_game_state(), [])
        self.player_action(action, amount)
        return True

    def _get_game_state(self):
        # Simplified game state representation.
        # For example: index 0: pot, index 1: number of community cards, index 8: current bet
        return [self.pot, len(self.community_cards), 0, 0, 0, 0, 0, 0, self.current_bet]

    def display_game_state(self):
        print("Community Cards:", [str(card) for card in self.community_cards])
        print("Pot:", self.pot)
        print("Current Bet:", self.current_bet)
        for player in self.players:
            print(f"{player.name}: ${player.stack} remaining.")


