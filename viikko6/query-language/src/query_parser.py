import re

from query_builder import QueryBuilder


_TOKEN_PATTERN = re.compile(
    r"\s*(>=|<=|!=|=|<|>|[A-Za-z_][A-Za-z0-9_]*|\d+)"
)


def _tokenize(query):
    tokens = []
    position = 0

    while position < len(query):
        if query[position:].isspace():
            break

        match = _TOKEN_PATTERN.match(query, position)
        if match is None:
            raise ValueError(f"Invalid query syntax at position {position}")

        tokens.append(match.group(1))
        position = match.end()

    if not tokens:
        raise ValueError("Query cannot be empty")

    return tokens


class _Parser:
    def __init__(self, query):
        self._tokens = _tokenize(query)
        self._position = 0

    def parse(self):
        matcher = self._parse_or()
        if self._position != len(self._tokens):
            raise ValueError(f"Unexpected token: {self._tokens[self._position]}")
        return matcher

    def _parse_or(self):
        groups = [self._parse_and()]

        while self._accept("or"):
            groups.append(self._parse_and())

        if len(groups) == 1:
            return groups[0]
        return QueryBuilder().one_of(*groups)

    def _parse_and(self):
        group = self._parse_unary()

        while self._accept("and"):
            group = group.and_(self._parse_unary())

        return group

    def _parse_unary(self):
        if self._accept("not"):
            return QueryBuilder().not_(self._parse_condition())
        return self._parse_condition()

    def _parse_condition(self):
        attribute = self._consume_identifier()
        operator = self._consume()

        if attribute == "team":
            if operator != "=":
                raise ValueError("team only supports the '=' operator")
            return QueryBuilder().plays_in(self._consume_identifier())

        if operator == ">=":
            return QueryBuilder().has_at_least(
                self._consume_number(),
                attribute
            )

        if operator == "<":
            return QueryBuilder().has_fewer_than(
                self._consume_number(),
                attribute
            )

        raise ValueError(f"Unsupported operator for {attribute}: {operator}")

    def _accept(self, expected):
        if (
            self._position < len(self._tokens)
            and self._tokens[self._position] == expected
        ):
            self._position += 1
            return True

        return False

    def _consume_identifier(self):
        token = self._consume()
        if not token.isidentifier():
            raise ValueError(f"Expected an identifier, got: {token}")
        return token

    def _consume_number(self):
        token = self._consume()
        if not token.isdecimal():
            raise ValueError(f"Expected a number, got: {token}")
        return int(token)

    def _consume(self):
        if self._position >= len(self._tokens):
            raise ValueError("Unexpected end of query")

        token = self._tokens[self._position]
        self._position += 1
        return token


def parse(query):
    return _Parser(query).parse().build()
