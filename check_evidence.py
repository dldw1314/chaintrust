"""Cross-check committed evidence locally without sending transactions."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
reports = sorted((root/"evidence").glob("*.json"))
assert len(reports)==5
for path in reports:
    r=json.loads(path.read_text())
    assert hashlib.sha256((root/"contracts"/(path.stem+".py")).read_bytes()).hexdigest()==r["sha256"]
    stages=["deploy","write"]
    if path.stem=="PartnershipProof":
        stages.append("first")
        assert r["first"]["key"]==r["write"]["result"]["peer_case"]
        assert r["first"]["key"][:42]!=r["write"]["key"][:42]
        assert r["first"]["result"]["terms"]==r["write"]["result"]["terms"]
    for stage in stages:
        tx=r[stage]
        assert tx["lifecycle"]["state"]=="finalized" and tx["lifecycle"]["outcome"]=="accepted"
        assert tx["execution"]=="FINISHED_WITH_RETURN"
        if stage!="deploy":
            assert tx["passed"] and tx["expected"]==tx["result"]["verdict"]
    print(path.stem,r["write"]["result"]["verdict"])
