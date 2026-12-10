import hashlib,json
def compare_profiles(previous, candidate):
    def verify(p):
        try:
            if not isinstance(p, dict) or set(p)!={"sha256","protocolSha256","files"}:
                raise ValueError()
            f=p["files"]
            if not isinstance(f, dict) or not f:
                raise ValueError()
            for k in f:
                if not isinstance(k,str):
                    raise ValueError()
                if any(part in ("",".","..") for part in k.split("/")):
                    raise ValueError()
                if any(c in "\\:" or ord(c)<32 or 127<=ord(c)<=159 for c in k):
                    raise ValueError()
            for h in [p["sha256"],p["protocolSha256"],*f.values()]:
                if not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h):
                    raise ValueError()
            payload={"protocolSha256":p["protocolSha256"],"files":f}
            raw=json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
            if hashlib.sha256(raw).hexdigest()!=p["sha256"]:
                raise ValueError()
        except Exception:
            raise ValueError("Invalid runtime fingerprint") from None
        return f
    a,b=verify(previous),verify(candidate)
    return {
        "added":sorted(b.keys()-a.keys()),
        "removed":sorted(a.keys()-b.keys()),
        "changed":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]),
        "protocolChanged":previous["protocolSha256"]!=candidate["protocolSha256"],
        "sameProfile":previous["sha256"]==candidate["sha256"]
    }