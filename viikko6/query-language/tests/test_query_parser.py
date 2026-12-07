import unittest

from player import Player
from query_parser import parse
from statistics import Statistics


class PlayerReaderStub:
    def __init__(self, players):
        self._players = players

    def get_players(self):
        return self._players


class TestQueryParser(unittest.TestCase):
    def setUp(self):
        self.player = Player("Test Player", "NYR", 10, 20)

    def test_team_condition(self):
        self.assertTrue(parse("team = NYR").test(self.player))
        self.assertFalse(parse("team = EDM").test(self.player))

    def test_at_least_condition(self):
        self.assertTrue(parse("goals >= 10").test(self.player))
        self.assertFalse(parse("goals >= 11").test(self.player))

    def test_fewer_than_condition(self):
        self.assertTrue(parse("goals < 11").test(self.player))
        self.assertFalse(parse("goals < 10").test(self.player))

    def test_and_binds_more_tightly_than_or(self):
        query = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )
        players = [
            Player("PHI match", "PHI", 9, 10),
            Player("PHI goals too high", "PHI", 10, 10),
            Player("EDM match", "EDM", 30, 20),
            Player("EDM points too low", "EDM", 20, 20),
        ]

        matches = [player.name for player in players if query.test(player)]

        self.assertEqual(matches, ["PHI match", "EDM match"])

    def test_requested_nyr_query(self):
        query = parse("team = NYR and goals >= 10 and goals < 20")
        players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Excluded player", "NYR", 20, 0),
            Player("Other team", "EDM", 17, 28),
        ]

        stats = Statistics(PlayerReaderStub(players))
        results = [str(player) for player in stats.matches(query)]

        self.assertEqual(
            results,
            [
                "Alexis Lafrenière    NYR          17 + 28 = 45",
                "Jonny Brodzinski     NYR          12 + 7  = 19",
                "Adam Fox             NYR          10 + 51 = 61",
            ],
        )

    def test_not_negates_one_condition(self):
        not_team = parse("not team = NYR")
        not_goals = parse("not goals >= 10")

        self.assertFalse(not_team.test(self.player))
        self.assertTrue(not_team.test(Player("Other", "EDM", 3, 5)))
        self.assertFalse(not_goals.test(self.player))
        self.assertTrue(not_goals.test(Player("Other", "EDM", 9, 5)))

    def test_not_binds_more_tightly_than_and(self):
        query = parse("not team = NYR and goals >= 10 or team = EDM")
        players = [
            Player("PHI match", "PHI", 10, 0),
            Player("NYR excluded", "NYR", 10, 0),
            Player("EDM match", "EDM", 0, 0),
            Player("PHI goals too low", "PHI", 9, 0),
        ]

        matches = [player.name for player in players if query.test(player)]

        self.assertEqual(matches, ["PHI match", "EDM match"])

    def test_invalid_queries_raise_value_error(self):
        for query in (
            "",
            "goals = 10",
            "team =",
            "team = NYR and",
            "team = NYR @",
        ):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()
