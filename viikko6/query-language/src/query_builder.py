from matchers import All, And, HasAtLeast, HasFewerThan, Not, PlaysIn, Or


class QueryBuilder:
    def __init__(self, matcher=None):
        self._matcher = All() if matcher is None else matcher

    def _and(self, matcher):
        return QueryBuilder(And(self._matcher, matcher))

    def and_(self, query):
        return self._and(query.build())

    def not_(self, query):
        return self._and(Not(query.build()))

    def plays_in(self, team):
        return self._and(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._and(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._and(HasFewerThan(value, attr))

    def one_of(self, *queries):
        return self._and(Or(*(query._matcher for query in queries)))

    def build(self):
        return self._matcher
