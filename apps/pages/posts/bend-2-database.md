---
title: "Bend 2 Databases: SQLite, Postgres and Key-Value Tested"
description: "Which database can you use from Bend 2? We ran seven projects for SQLite, Postgres, DuckDB and key-value data, and wrote a small app you can copy."
published_at: 2026-12-30
author: Built with Bend
keywords: [Bend 2 database, Bend 2 SQLite, Bend 2 Postgres, Bend 2 SQL, Bend key-value store]
topics: [Bend 2, Databases, Libraries]
---

**To use a database from Bend 2, start with [Typed SQL](/projects/typed-sql-for-bend/). It works with SQLite and PostgreSQL, and it checks your queries against your tables before you build.** Bend 2 has no database library of its own, so every option is a community project, and all of them are young.

We ran seven of them on December 30, 2026. Most got the same small job: save the text `O'Brien's café`, read it back, and look up something that isn't there.

| You want | Use | What we found |
| --- | --- | --- |
| SQLite or Postgres in an app | [Typed SQL](/projects/typed-sql-for-bend/) | Same program worked on both; caught a renamed column before the build |
| A few SQLite calls, no extra tool | [bend-kit](/projects/bend-kit/) sqlite | Works, but its number functions stop at 0 and 4,294,967,295 |
| Direct control of Postgres | [bend-kit](/projects/bend-kit/) postgres | Fast; you must encode text yourself |
| Postgres scripts run through `psql` | [bend-pg](/projects/bend-pg/) | Quotes values correctly; slow for many small queries |
| SQL for Cloudflare D1 | [bend-orm](/projects/bend-orm/) | Builds the SQL; it does not open a local SQLite file |
| Questions about CSV or Parquet files | [bend-data](/projects/bend-data/) | Reads a CSV with one query, through DuckDB |
| Saved keys and values, no SQL | [MyLSM](/projects/mylsm/) | Needs Bend 2.0.40; kept every confirmed write when we killed it |
| A Redis-style server | [BendKV](/projects/bendkv/) | Works, but builds only with its own patched Bend |

We used the official Bend **2.0.41** Linux x64 release, clang 19.1.7, SQLite 3.46.1 and PostgreSQL 17.12, except where we say otherwise.

## Build a small app with SQLite

This app saves a note and finds it again. You need Bend, clang, git and the SQLite library (`libsqlite3`, 3.35 or newer).

### 1. Build the Typed SQL command

```bash
git clone https://github.com/Cameron-Lyons/typed-sql
cd typed-sql
bend main.bend -o typed-sql
```

This took about three minutes on our server. You do it once. Put the `typed-sql` program somewhere on your `PATH`.

### 2. Write the table and the queries as SQL files

In a new folder for your app, create `migrations/001_notes.sql`:

```sql
CREATE TABLE notes (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  tag TEXT
);
```

Create `queries/add_note.sql`:

```sql
INSERT INTO notes (id, title, tag) VALUES (:id, :title, :tag);
```

And `queries/find_note.sql`:

```sql
SELECT title, tag FROM notes WHERE id = :id;
```

### 3. Turn the queries into Bend functions

```bash
typed-sql generate --package cameron-lyons-typed-sql@1.0.0.0 migrations queries queries.bend
typed-sql migrate sqlite notes.db migrations
```

The first command writes `queries.bend`, with one function for each query file. The second creates `notes.db` and its table.

The `tag` column can be empty, so its Bend type is `Maybe<&2, String>`. `title` is `NOT NULL`, so it is a plain `String`.

### 4. Call them

Save this as `notes.bend`. Each query returns an `R.Outcome`, which is `Good`, `Bad` or `Disconnected`, and `<-` runs a step and names its result:

```text
import Base
import bend-kit-int@0.2.0.0/int.bend as Int
import cameron-lyons-typed-sql@1.0.0.0/runtime.bend as R
import ./queries.bend as Q

def show(rows: List<&2, Q.Row_find_note>) -> String:
  match rows:
    case Nil{}:
      "no note with that id"
    case Q.Row_find_note{title, tag} <> _:
      title ++ " / tag: " ++ Maybe.default(&2, String, tag, "none")

def added(result: R.Outcome<Unit>) -> IO(R.Db):
  match result:
    case R.Good{db, _}:
      do IO<R.Db>:
        IO.print("added")
        return db
    case R.Bad{db, why}:
      do IO<R.Db>:
        IO.print("not added: " ++ why)
        return db
    case R.Disconnected{why}:
      IO.die(R.Db, 1, why)

def found(result: R.Outcome<List<&2, Q.Row_find_note>>) -> IO(Unit):
  match result:
    case R.Good{db, rows}:
      do IO<Unit>:
        R.close(db)
        IO.print("found: " ++ show(rows))
    case R.Bad{db, why}:
      do IO<Unit>:
        R.close(db)
        IO.die(Unit, 1, why)
    case R.Disconnected{why}:
      IO.die(Unit, 1, why)

def use(opened: Result<&1, &1, String, R.Db>) -> IO(Unit):
  match opened:
    case Fail{why}:
      IO.die(Unit, 1, why)
    case Done{db}:
      do IO<Unit>:
        add : R.Outcome<Unit> <- Q.q_add_note(db, Int.I64.from_u32(1), "O'Brien's café", None{})
        next : R.Db <- added(add)
        find : R.Outcome<List<&2, Q.Row_find_note>> <- Q.q_find_note(next, Int.I64.from_u32(1))
        found(find)

def main() -> IO(Unit):
  do IO<Unit>:
    opened : Result<&1, &1, String, R.Db> <- R.open_sqlite("notes.db")
    use(opened)
```

Run it twice with `bend notes.bend`. The first run prints:

```text
added
found: O'Brien's café / tag: none
```

The second run shows what a database error looks like, because id 1 is taken:

```text
not added: add_note: SQLite 19: UNIQUE constraint failed: notes.id
found: O'Brien's café / tag: none
```

Every call gives the database back as `db`, and you pass that one to the next call. Bend lets you use a connection only once, so passing the old one again stops the build with `consumed more than once`. For a native program, run `bend notes.bend -o notes`. Ours took 28 seconds to build and was 800 KB.

**Run the migration first.** `open_sqlite` creates an empty file when the path is wrong or new, and doesn't complain. You then see `SQLite 1: no such table: notes`.

### 5. Let it catch a mistake

This is the reason to pick Typed SQL. Say someone adds a second migration, `002_label.sql`:

```sql
ALTER TABLE notes RENAME COLUMN tag TO label;
```

Now `typed-sql check migrations queries` stops with exit code 1:

```text
queries/add_note.sql: unknown column: tag
```

It reads only the SQL files, so it needs no running database. A misspelled column name in a query gives the same kind of error. Run `check` in your tests, and `generate --check` with the same arguments as before to be told when `queries.bend` is out of date.

**Before you go on, delete `002_label.sql`.** The rest of this guide uses the `tag` column. In a real app you would keep the migration, change the queries to `label`, and run `generate` again.

Rust developers face [a similar choice](https://shiprust.com/blog/sqlx-vs-diesel-vs-seaorm) between checking SQL you wrote and building queries in code. Typed SQL takes the first path. bend-orm, below, takes the second.

## Switch the app to Postgres

Change `main` to read the address from the environment. The queries and the rest of the program stay the same:

```text
def main() -> IO(Unit):
  do IO<Unit>:
    url : String <- IO.try(String, IO.get_env("DATABASE_URL"))
    opened : Result<&1, &1, String, R.Db> <- R.open_postgres_url(url)
    use(opened)
```

Create an empty database, set `DATABASE_URL`, create the table and run it. Change the user, password and port to match your server:

```bash
createdb -h 127.0.0.1 -U postgres notes
export DATABASE_URL="postgres://postgres@127.0.0.1:5432/notes?sslmode=disable"
typed-sql migrate postgres migrations
bend notes.bend
```

Our output matched SQLite's, except for the text of the duplicate error: `Postgres 23505: duplicate key value violates unique constraint "notes_pkey"`.

Two messages may puzzle you:

- **`Postgres server refused TLS`**: Typed SQL asks for an encrypted connection unless you say otherwise. A Postgres on your own machine often has none. Add `?sslmode=disable` for local work only. For a remote database use `sslmode=verify-full`, which is the only other value it accepts; `require` is refused.
- **`No such file or directory`**: `DATABASE_URL` isn't set. The message is about the variable, not a file.

## When a plain driver is enough

Typed SQL is built on two packages from [bend-kit](/projects/bend-kit/). You can use them directly and skip the extra command. You then write SQL as text, and mistakes appear when the program runs. Both passed our test after we worked around one surprise each.

**SQLite: large and negative numbers fail.** `stmt.bind.int` and `stmt.column.int` (version 0.1.1.0) handle only 0 to 4,294,967,295. For -5 it returned `integer outside U32`. Its README says to read such a number as text, but `stmt.column.text` then failed too, with `column kind mismatch`. Convert the number in the query instead. This worked for -5, 4,294,967,296 and 1.5:

```sql
SELECT CAST(amount AS TEXT) FROM payments;
```

To save such a number, bind it as text and write `CAST(?1 AS INTEGER)` in the query.

**Postgres: accents need encoding.** `Pg.text("café")` (version 0.5.3.0) sends one byte per character, and the server refused it with `invalid byte sequence for encoding "UTF8"`. Plain English text hides this problem. Encode on the way in and decode on the way out:

```text
import bend-kit-encoding@0.6.3.0/encoding.bend as Enc

# a parameter for Pg.query
Some{Enc.utf8.encode("café")}

# a column that came back as bytes
Enc.utf8.decode(bytes)
```

Typed SQL does both for you. Like Typed SQL, this client expects TLS by default. `Pg.config` stopped with `NoTls` on our local server until we built the `Pg.Config` value with `tls` set to `False{}`.

## Postgres through psql

[bend-pg](/projects/bend-pg/) takes another route: it starts PostgreSQL's own `psql` program for each script. That gives you a well-known client, and several statements can share one transaction. Its live test passed on our server, including quotes, backslashes and an emoji in the values.

Starting a program for every query costs time. We sent 200 tiny queries several times:

| | 200 queries |
| --- | --- |
| bend-pg, one `psql` per query | about 7 to 12 seconds |
| bend-kit, one open connection | under 0.1 seconds |

The database was on the same busy, shared machine, so your numbers will differ. Starting `psql` each time will always cost something, though. Use bend-pg for scripts and reports, or put many statements in one script.

**Don't pass secrets through `pg.Q` on a shared machine.** Its values, and the database URL, go on `psql`'s command line, where other users may see them. Keep the password in a `PGPASSFILE`. The project's `Conn.bend` prepares that file's line for you, and its `Script.bend` sends values through standard input instead.

It isn't on the package hub. Clone it next to [bend-json](https://github.com/hhefesto/bend-json), [bend-text](https://github.com/hhefesto/bend-text) and [bend-wire](https://github.com/hhefesto/bend-wire), and import it by path.

## SQL for Cloudflare D1

[bend-orm](/projects/bend-orm/) lets you describe a table in Bend and writes the SQL for you. From a three-column table, version 0.4.0.0 gave us this, with every value kept apart as a parameter:

```sql
INSERT INTO "notes" ("id", "title", "tag") VALUES (?1, ?2, ?3)
  ON CONFLICT("id") DO UPDATE SET "title" = excluded."title"
```

It sends queries to Cloudflare D1 over HTTP and has no driver for a local file. We checked the SQL it writes and ran its proofs, which pass the ordinary check (`--check-only`) on 2.0.41. One of them says that the placeholder numbers always match the number of values. We did not connect it to D1.

## Query a CSV file

[bend-data](/projects/bend-data/) calls DuckDB, a database made for analysis. You don't need to load anything first:

```text
D.query_text(":memory:", "SELECT city, sum(sales)::VARCHAR FROM read_csv('sales.csv') GROUP BY city ORDER BY city")
```

This gave the right totals from our three-row file. Install DuckDB's library yourself and set `DUCKDB_LIB` to its path if Bend can't find it. We used DuckDB 1.5.6. On most Linux systems you want the download without `musl` in its name; the other one didn't load for us.

## Keys and values without SQL

**[MyLSM](/projects/mylsm/) stores data in a folder, from inside your program.** Version 0.6.0.2 didn't build on Bend 2.0.41, because a proof in a package it imports [breaks on that version](/blog/bend-2-formal-verification#nat-div-fix). On Bend 2.0.40, the version its authors use, all three of its examples ran.

Its main promise is that a confirmed write is safe. We wrote keys one by one, killed the program without warning, and opened the folder again:

| Writes confirmed before the kill | Keys found afterwards |
| --- | --- |
| 3 | 4 |
| 45 | 46 |
| 52 | 53 |

We repeated it six more times, with up to 144 confirmed writes, and the result was the same. Nothing confirmed was lost. The one extra key each time had been saved, but the program died before it could say so. Your code should expect that: after a crash, look before you write again. This was a killed program, not a power cut, which is a harder test.

**[BendKV](/projects/bendkv/) is a separate server that speaks the Redis protocol.** Any Redis client can talk to it. It answered our set, get and missing-key requests correctly, and with `--appendonly yes` it still had the value after we killed and restarted it.

You can't add it to a normal Bend project, though. It builds with Bun and a copy of Bend 2.0.35 with 39 patches, and that took over ten minutes. Its authors call it a research prototype and say not to use it for data you can't lose.

## Projects we did not run

- [Stiff](/projects/stiff/) has a small SQLite store inside a web framework. Its build script refuses any Bend except 2.0.36.
- [BWF](/projects/bwf-bend-web-framework/) is a web framework that checks PostgreSQL queries at build time, using a real database.
- [JayDB2](/projects/jaydb2/) is an experimental database that runs Bend programs only when they come with proofs.
- [Bend DB](/projects/bend-db/) is a project for learning how databases work. It keeps everything in memory.

## Before you trust one with real data

We tested one user, tiny tables and one Linux machine. We didn't test many users at once, transactions, large tables, macOS, or Postgres over an encrypted connection. Try these on a copy of your own data:

1. Save text with an accent, a quote and an emoji, then read it with another tool such as `sqlite3` or `psql`.
2. Save a negative number and one above 4,294,967,295.
3. Look up a key that doesn't exist, and save the same key twice.
4. Kill the program while it is writing. Open the data again and count.
5. Write down the exact Bend version and package versions that passed.

Built or found another one? [Submit it to the directory](/submit/). You can also browse [all Bend 2 libraries](/category/libraries/), or read how to [handle JSON](/blog/bend-2-json) and [run an HTTP server](/blog/bend-2-http-server) in front of your data.

**Sources.** The commits we tested: [Typed SQL](https://github.com/Cameron-Lyons/typed-sql/tree/c369210), [bend-kit](https://github.com/paymog/bend-kit/tree/dcece6e), [bend-pg](https://github.com/hhefesto/bend-pg/tree/a64e108), [bend-orm](https://github.com/tryapparent/bend-orm/tree/b07c5a1), [bend-data](https://github.com/robinmarin/bend-data/tree/2938be9), [MyLSM](https://github.com/FabianVegaA/mylsm/tree/be7f906) and [BendKV](https://github.com/littleBro/BendKV/tree/157ddfa).
