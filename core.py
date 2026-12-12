# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import sqlite3
def run(d,db=":memory:"):
    now=num(d["as_of"]);age=num(d["max_age"],1,86400);c=sqlite3.connect(db,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.execute("CREATE TABLE IF NOT EXISTS registry(node TEXT,service TEXT,generation INTEGER,sequence INTEGER,at INTEGER,state TEXT,PRIMARY KEY(node,service))");c.commit()
        with c:
            c.execute("BEGIN IMMEDIATE")
            for x in rows(d["observations"],1000):
                n=ident(x["node"]);s=ident(x["service"]);g=num(x["generation"],1);seq=num(x["sequence"],1);at=num(x["at"],0,now);st=x["state"]
                if st not in ("active","standby","offline","unknown"):raise ValueError("invalid state")
                old=c.execute("SELECT * FROM registry WHERE node=? AND service=?",(n,s)).fetchone()
                if old and ((g,seq)<=(old["generation"],old["sequence"]) or at<old["at"]):raise ValueError("stale observation")
                c.execute("INSERT INTO registry VALUES(?,?,?,?,?,?) ON CONFLICT(node,service) DO UPDATE SET generation=excluded.generation,sequence=excluded.sequence,at=excluded.at,state=excluded.state",(n,s,g,seq,at,st))
            out=[dict(x) for x in c.execute("SELECT * FROM registry ORDER BY service,node LIMIT 1001")]
            if len(out)>1000 or any(x["at"]>now for x in out):raise ValueError("registry limit or clock reversal")
        active={}
        for x in out:
            x["fresh"]=now-x["at"]<=age
            if x["fresh"] and x["state"]=="active":active.setdefault(x["service"],[]).append(x["node"])
        return {"observations":out,"conflicts":[{"service":s,"nodes":ns} for s,ns in sorted(active.items()) if len(ns)>1]}
    finally:c.close()
