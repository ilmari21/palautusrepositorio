class TennisGame:
    POINTS_TO_SCORE = {0: "Love", 1: "Fifteen", 2: "Thirty", 3: "Forty"}
    WINNING_SCORE = 4
    DEUCE_SCORE = 3
    WINNING_POINT_DIFFERENCE = 2

    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.player1_points = 0
        self.player2_points = 0

    def won_point(self, player_name):
        if player_name == self.player1_name:
            self.player1_points += 1
        else:
            self.player2_points += 1

    def get_score(self):
        score = ""

        if self.player1_points == self.player2_points:
            score = self._get_score_when_tied()
        elif self.player1_points >= self.WINNING_SCORE or self.player2_points >= self.WINNING_SCORE:
            score = self._get_score_advantage()
        else:
            score = self._get_score_regular()

        return score

    def _get_score_regular(self):
        player1_score = self.POINTS_TO_SCORE[self.player1_points]
        player2_score = self.POINTS_TO_SCORE[self.player2_points]

        return f"{player1_score}-{player2_score}"

    def _get_score_advantage(self):
        score_difference = self.player1_points - self.player2_points
        if score_difference == 1:
            score = f"Advantage {self.player1_name}"
        elif score_difference == -1:
            score = f"Advantage {self.player2_name}"
        elif score_difference >= self.WINNING_POINT_DIFFERENCE:
            score = f"Win for {self.player1_name}"
        else:
            score = f"Win for {self.player2_name}"

        return score

    def _get_score_when_tied(self):
        if self.player1_points < self.DEUCE_SCORE:
            return self.POINTS_TO_SCORE[self.player1_points] + "-All"
        else:
            return "Deuce"
