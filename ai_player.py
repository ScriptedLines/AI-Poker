import random
from typing import List, Dict, Tuple
from player import Player, PlayerAction, PlayerStatus
from card import Card, Deck
from hand_evaluator import HandEvaluator, HandRank, HandResult

class AIPlayer(Player):
    def __init__(self, name: str, stack: int):
        super().__init__(name, stack)
        self.opponent_profiles: Dict[str, Dict] = {}  # Example: {"opponent_name": {"aggressiveness": count, "actions": total}}
        self.dynamic_threshold = 0.5  # initial threshold; will be adjusted based on opponents

    def update_opponent_profile(self, opponent_name: str, action: PlayerAction, amount: int):
        # Simple heuristic: count raises/bets as aggressive, folds as passive.
        profile = self.opponent_profiles.get(opponent_name, {"aggressiveness": 0, "passiveness": 0, "actions": 0})
        profile["actions"] += 1
        if action in [PlayerAction.RAISE, PlayerAction.BET, PlayerAction.ALL_IN]:
            profile["aggressiveness"] += 1
        elif action == PlayerAction.FOLD:
            profile["passiveness"] += 1
        self.opponent_profiles[opponent_name] = profile

    def classify_opponent(self, opponent_name: str) -> str:
        profile = self.opponent_profiles.get(opponent_name)
        if not profile or profile["actions"] == 0:
            return "unknown"
        aggressiveness = profile["aggressiveness"] / profile["actions"]
        if aggressiveness > 0.6:
            return "aggressive"
        elif aggressiveness < 0.3:
            return "passive"
        else:
            return "balanced"

    def compute_hand_probabilities(self, community_cards: List[Card], simulations: int = 1000) -> Dict[HandRank, float]:
        """
        Uses Monte Carlo simulation to estimate the probability of achieving each hand rank
        given the player's hole cards and the current community cards.
        """
        # Create a new deck and remove known cards
        remaining_deck = Deck().cards  
        known_cards = self.hole_cards + community_cards
        remaining_deck = [card for card in remaining_deck if card not in known_cards]

        outcomes = {rank: 0 for rank in HandRank}
        needed_cards = 5 - len(community_cards)
        if needed_cards < 0:
            needed_cards = 0

        for _ in range(simulations):
            sample = random.sample(remaining_deck, needed_cards)
            full_community = community_cards + sample
            result: HandResult = HandEvaluator.evaluate_hand(self.hole_cards, full_community)
            outcomes[result.hand_rank] += 1

        probabilities = {rank: outcomes[rank] / simulations for rank in HandRank}
        return probabilities

    def adjust_threshold_based_on_opponents(self):
        """
        Adjusts the dynamic betting threshold based on the opponents' play styles.
        Aggressive opponents push the threshold up, whereas passive opponents lower it.
        """
        aggressiveness_list = []
        for opponent in self.opponent_profiles:
            classification = self.classify_opponent(opponent)
            if classification == "aggressive":
                aggressiveness_list.append(1)
            elif classification == "passive":
                aggressiveness_list.append(-1)
            else:
                aggressiveness_list.append(0)
        if aggressiveness_list:
            avg = sum(aggressiveness_list) / len(aggressiveness_list)
            # Adjust threshold in the range [0.3, 0.7]
            self.dynamic_threshold = 0.5 + avg * 0.2
        else:
            self.dynamic_threshold = 0.5

    def decide_action(self, game_state: list[int], hand_probs: Dict[HandRank, float]) -> Tuple[PlayerAction, int]:
        """
        Makes a decision based on the estimated hand probabilities and dynamic threshold.
        The decision logic is:
          - If the chance to have at least a pair (or better) is above threshold, then bet/raise.
          - Otherwise, if close to threshold, call; else fold.
        """
        prob = 0
        # Sum probabilities for all hands from PAIR upwards
        for rank in HandRank:
            if rank.value >= HandRank.PAIR.value:
                prob += hand_probs.get(rank, 0)
        if prob >= self.dynamic_threshold:
            current_bet = game_state[8]
            # Calculate raise amount based on how much the probability exceeds the threshold.
            bet_amount = current_bet + int((self.stack * (prob - self.dynamic_threshold)) * 0.1)
            if bet_amount < current_bet:
                bet_amount = current_bet
            if self.stack > bet_amount:
                return PlayerAction.RAISE, bet_amount
            else:
                return PlayerAction.ALL_IN, self.stack
        else:
            call_amount = game_state[8] - self.bet_amount
            if prob >= self.dynamic_threshold * 0.8 and call_amount <= self.stack:
                return PlayerAction.CALL, call_amount
            else:
                return PlayerAction.FOLD, 0

    def action(self, game_state: list[int], action_history: list) -> Tuple[PlayerAction, int]:
        # Update threshold based on opponent profiles
        self.adjust_threshold_based_on_opponents()

        # For demonstration purposes, assume community cards are not provided in game_state.
        # In a full implementation, the community cards should be passed in the game state.
        community_cards = []  
        hand_probs = self.compute_hand_probabilities(community_cards)
        return self.decide_action(game_state, hand_probs)
