import json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
from genlayer_py import create_client,create_account
from genlayer_py.chains import studionet


txid="0xe8c8d8b2dc4f56835f4a088568b3e79a99744917f8253bd75cd6e081ff877796"
repo="aave/aave-v3-core"
cases={
 "BurnProof":(txid,["0x12d9fe4c9494dc363c6290bfdbb2bd9ed6358c13","0x000000000004444c5dc75cb358380d2e3de08a90","15007346230116176611"],"SINK_MATCH"),
 "TreasuryProof":(txid,["0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2","0xab36d391160e5dc36d229d35a69e8e4d37e55a7c","0xc435b22e07d4e5bc75b0adf10ead3241e5292cf9","3668843229687379"],"EXACT"),
 "AuditProof":(repo,["01-11-2021_OpenZeppelin_AaveV3.pdf","82ec1625bb598a690eb94795ffab391d6d14cf8d"],"BLOB_MATCH"),
 "ListingProof":("ETH-USD",[],"ONLINE"),
 "PartnershipProof":(repo,["025e22ca9044b89fa68354ffc43da7a29494f822"],"BOTH_ATTESTED")
}

def fees(estimate):
    return {k:estimate[k] for k in ("distribution","feeValue","messageAllocations") if k in estimate}

def run(name):
    source = Path("contracts/"+name+".py").read_bytes()
    p = Path("evidence/"+name+".json")
    sha = hashlib.sha256(source).hexdigest()
    data = json.loads(p.read_text()) if p.exists() else {}
    if data.get("sha256")!=sha:
        data = {"sha256":sha}
    def save():
        p.write_text(json.dumps(data,indent=2)+"\n")
    account = create_account()
    c = create_client(chain=studionet,account=account)
    def confirm(stage):
        entry = data[stage]
        r = c.wait_for_transaction_receipt(entry["hash"],interval=3500,retries=110,wait_until="finalized")
        entry.update(lifecycle=r["lifecycle"],execution=r["txExecutionResultName"])
        save()
        if entry["lifecycle"]["state"]!="finalized" or entry["lifecycle"]["outcome"]!="accepted" or entry["execution"]!="FINISHED_WITH_RETURN":
            raise RuntimeError(entry)
        return r
    if "deploy" not in data:
        data["deploy"]={"hash":c.deploy_contract(code=source,args=[],fees=fees(c.estimate_transaction_fees()))}
        save()
    if not data.get("address"):
        data["address"]=confirm("deploy")["data"]["contract_address"]
        save()
    print(name,data["address"])
    subject,terms,expected=cases[name]
    if name=="PartnershipProof":
        peer=create_account()
        terms=sorted([account.address.lower(),peer.address.lower()])+terms
        stages=[("first",account,"AWAITING_PEER"),("write",peer,expected)]
    else:
        stages=[("write",account,expected)]
    for stage,signer,want in stages:
        c=create_client(chain=studionet,account=signer)
        if stage not in data:
            nonce=uuid4().hex
            call=dict(address=data["address"],function_name="verify",args=[nonce,subject,json.dumps(terms)])
            tx=c.write_contract(**call,fees=fees(c.estimate_transaction_fees_for_write(**call)))
            data[stage]={"hash":tx,"key":signer.address.lower()+"-"+nonce}
            save()
        confirm(stage)
        result=c.read_contract(address=data["address"],function_name="get_case",args=[data[stage]["key"]])
        data[stage].update(result=result,expected=want,passed=result.get("verdict")==want)
        save()
        print(name,result.get("verdict"))
        if not data[stage]["passed"]:
            raise RuntimeError("Unexpected verdict")

if __name__=="__main__":
    with ThreadPoolExecutor(5) as pool:
        jobs={name:pool.submit(run,name) for name in cases}
        errors=[]
        for name,job in jobs.items():
            try:
                job.result()
            except Exception as exc:
                errors.append(name)
                print(name,str(exc)[:450])
        if errors:
            raise SystemExit(str(errors))
