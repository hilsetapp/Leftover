"""Read-only process discovery and conservative, explicit termination."""
from dataclasses import dataclass, asdict
from pathlib import Path
import os, time, sqlite3, re
from collections import defaultdict, deque
import psutil

TOOLS = {"node", "python", "python3", "pythonw", "npm", "npx", "pnpm", "yarn",
         "bun", "deno", "code", "cursor", "claude", "codex", "docker",
         "com.docker.backend", "docker-compose", "vite", "uv", "uvicorn"}
MARKERS = (".git", "package.json", "pyproject.toml", "Cargo.toml", "go.mod", "compose.yaml", "docker-compose.yml")
def norm(name):
    value = name.lower().removesuffix(".exe")
    return "python" if re.fullmatch(r"pythonw?\d+(?:\.\d+)*", value) else value
def project_root(cwd, cache):
    if not cwd: return None
    if cwd in cache: return cache[cwd]
    try:
        p = Path(cwd).resolve()
        result = next((str(parent) for parent in (p, *p.parents) if any((parent/m).exists() for m in MARKERS)), None)
    except OSError:
        result = None
    cache[cwd] = result
    return result

@dataclass
class Entry:
    pid: int
    ppid: int
    name: str
    rss: int
    cpu: float | None
    born: float
    user: str
    cwd: str | None
    project: str | None = None
    evidence: str = "runtime"
    ports: tuple = ()
    candidate: bool = False
    can_stop: bool = False

def group(rows, previous, own_user, protected, active_pids):
    """Infer groups from working directories and parents. Never trust a reused PID."""
    by_pid = {r.pid:r for r in rows}
    previous_by_pid = {r.pid:r for r in previous}
    cache = {}
    for r in rows:
        if r.user == own_user and norm(r.name) in TOOLS and r.pid not in protected:
            r.project = project_root(r.cwd, cache)
    for r in rows:
        if r.user != own_user or r.pid in protected: continue
        if not r.project:
            parent = by_pid.get(r.ppid)
            seen = {r.pid}
            while parent and parent.pid not in seen and parent.user == own_user and parent.born <= r.born:
                if parent.project:
                    r.project, r.evidence = parent.project, "ancestor"
                    break
                seen.add(parent.pid)
                parent = by_pid.get(parent.ppid)
        old = previous_by_pid.get(r.pid)
        if old and old.born == r.born and old.project and r.project is None:
            r.project, r.evidence = old.project, "observed"
        if r.project:
            # Positive evidence of an observed former parent exiting while this process survived.
            old_parent = previous_by_pid.get(old.ppid) if old and old.born == r.born else None
            if old_parent and old_parent.born <= r.born and old_parent.pid not in active_pids and norm(old_parent.name) in TOOLS:
                r.candidate = True
            if old and old.born == r.born and old.candidate:
                r.candidate = True
            r.can_stop = norm(r.name) in TOOLS and r.pid > 4
        elif norm(r.name) in TOOLS:
            r.evidence = "unattributed"
    return [r for r in rows if r.user == own_user and r.pid not in protected and (r.project or norm(r.name) in TOOLS)]

class Monitor:
    def __init__(self):
        self.own_user = psutil.Process().username()
        self.protected = {os.getpid(), 0, 1, 4}
        self.protected.update(p.pid for p in psutil.Process().parents())
        self.rows = []
        self.cpu = {}
        self.now = 0
        self.port_error = False
    def scan(self):
        rows, cpus = [], {}
        stamp = time.monotonic()
        for p in psutil.process_iter(["pid","ppid","name","username","memory_info","create_time","cpu_times"], ad_value=None):
            try:
                i=p.info
                if i["username"] != self.own_user or not i["create_time"] or not i["name"] or not i["memory_info"]: continue
                born=i["create_time"]; key=(p.pid,born)
                c=i["cpu_times"]; total=c.user+c.system if c else None
                prev=self.cpu.get(key)
                cpu=round(max(0,(total-prev[0])/(stamp-prev[1])*100),1) if total is not None and prev and stamp>prev[1] else None
                if total is not None: cpus[key]=(total,stamp)
                cwd=None
                if norm(i["name"]) in TOOLS:
                    try: cwd=p.cwd()
                    except (psutil.Error,OSError): pass
                rows.append(Entry(p.pid,i["ppid"] or 0,i["name"],i["memory_info"].rss,cpu,born,i["username"],cwd))
            except (psutil.Error,OSError): continue
        self.cpu=cpus
        active={r.pid for r in rows}
        self.rows=group(rows,self.rows,self.own_user,self.protected,active)
        ports=defaultdict(set)
        self.port_error=False
        try:
            for c in psutil.net_connections(kind="inet"):
                if c.pid and c.laddr and (c.status==psutil.CONN_LISTEN or c.type==2):
                    ports[c.pid].add(c.laddr.port)
        except (psutil.Error,OSError): self.port_error=True
        for r in self.rows: r.ports=tuple(sorted(ports[r.pid]))
        return self.rows
    def stop(self,pid,born):
        row=next((r for r in self.rows if r.pid==pid and r.born==born and r.can_stop),None)
        if not row or pid in self.protected: raise ValueError("Selected process is no longer eligible.")
        try:
            p=psutil.Process(pid)
            # psutil also guards against PID reuse during terminate().
            if p.create_time()!=born or p.username()!=self.own_user or norm(p.name()) not in TOOLS:
                raise ValueError("Process identity changed. Refresh first.")
            p.terminate()
        except psutil.Error as e: raise ValueError(type(e).__name__) from e

class History:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS samples(t INTEGER, project TEXT, rss INTEGER, cpu REAL, count INTEGER)")
        self.db.execute("CREATE INDEX IF NOT EXISTS sample_time ON samples(t)")
    def sample(self,rows,now=None):
        t=int(now or time.time())
        groups=defaultdict(list)
        for r in rows:
            if r.project: groups[r.project].append(r)
        self.db.executemany("INSERT INTO samples VALUES(?,?,?,?,?)",[(t,k,sum(r.rss for r in v),sum(r.cpu or 0 for r in v),len(v)) for k,v in groups.items()])
        self.db.execute("DELETE FROM samples WHERE t < ?",(t-7*86400,))
        self.db.commit()
    def read(self):
        # Bucket by minute. A missing sample is not interpreted as zero.
        return [{"t":t,"project":p,"rss":rss,"cpu":cpu,"count":n} for t,p,rss,cpu,n in self.db.execute("SELECT t/60*60, project, MAX(rss), MAX(cpu), MAX(count) FROM samples WHERE t >= ? GROUP BY t/60,project ORDER BY t",(int(time.time())-86400,))]
