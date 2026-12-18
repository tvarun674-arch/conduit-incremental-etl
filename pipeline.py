import os, json, sqlite3, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(os.getenv("DATA_DIR", "."))
db = sqlite3.connect("work.sqlite")


def save(df, name):
    df.to_sql(name, db, index=False, if_exists="replace", chunksize=5000)


def sql(query):
    return pd.read_sql_query(query, db)


def publish(frame):
    assert len(frame) and not frame.isna().any().any()
    save(frame, "report")
    Path("report.tmp").write_text(frame.to_json(orient="records", double_precision=3))
    Path("report.tmp").replace("report.json")
    print(frame.shape, frame.head(2))


import io

db.executescript("""
create table if not exists ledger(source text,seq integer,amount integer,primary key(source,seq)) without rowid;
create table if not exists progress(source text primary key,cursor integer);
""")
for source, limit in [("CSV", 2000000), ("JSONL", 1500000), ("SQL", 1500000)]:
    start = db.execute(
        "select cursor from progress where source=?", (source,)
    ).fetchone()
    for first in range(start[0] if start else 0, limit, 50000):
        seq = np.arange(first, min(first + 50000, limit))
        batch = pd.DataFrame(dict(seq=seq, amount=seq * 71 % 997))
        if source == "CSV":
            batch = pd.read_csv(io.StringIO(batch.to_csv(index=False)))
        elif source == "JSONL":
            batch = pd.read_json(
                io.StringIO(batch.to_json(orient="records", lines=True)), lines=True
            )
        else:
            save(batch, "staging")
            batch = sql("select * from staging order by seq")
        assert batch.seq.tolist() == seq.tolist()
        with db:
            db.executemany(
                "insert or ignore into ledger values(?,?,?)",
                ((source, i, v) for i, v in batch.itertuples(index=False, name=None)),
            )
            db.execute("replace into progress values(?,?)", (source, int(seq[-1]) + 1))
publish(
    sql(
        """select source,count(*) rows,cursor,sum(amount) cents from ledger join progress using(source) group by source"""
    )
)
