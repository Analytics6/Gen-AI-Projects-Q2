"""Small PostgreSQL adapter for the fixed, parameterized SQL used in this demo."""


class Row(dict):
    def __getitem__(self, key):
        return (
            tuple(self.values())[key]
            if isinstance(key, int)
            else super().__getitem__(key)
        )


def row_factory(cur):
    names = [d.name for d in cur.description or []]
    return lambda values: Row(zip(names, values))


class Postgres:
    def __init__(self, url):
        import psycopg

        self.conn = psycopg.connect(url, row_factory=row_factory)

    def execute(self, sql, args=()):
        if sql == "BEGIN IMMEDIATE":
            return self.conn.execute("SELECT pg_advisory_xact_lock(876201)")
        return self.conn.execute(sql.replace("?", "%s"), args)

    def executescript(self, script):
        for stmt in script.split(";"):
            if stmt.strip() and not stmt.strip().startswith("PRAGMA"):
                self.execute(
                    stmt.replace(
                        "id INTEGER PRIMARY KEY", "id BIGSERIAL PRIMARY KEY"
                    ).replace(" REAL", " DOUBLE PRECISION")
                )

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        if typ:
            self.conn.rollback()
        else:
            self.conn.commit()

    def close(self):
        self.conn.close()
