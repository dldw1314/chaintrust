# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
import json
import re

import genlayer as gl
from genlayer.storage import TreeMap

def require(condition):
    if not condition:
        raise gl.vm.UserError("Invalid commitment")

def fetch(url):
    r = gl.nondet.web.get(url)
    if r.status != 200 or not r.body:
        raise ValueError("No evidence")
    return json.loads(r.body.decode("utf-8"))


def addr(a):
    return bool(re.fullmatch("0x[a-f0-9]{40}",a))

def amount(n):
    return bool(re.fullmatch("[1-9][0-9]{0,77}",n)) and int(n)<2**256


def transfers(tx,token):
    url = "https://eth.blockscout.com/api/v2/transactions/"+tx
    receipt = fetch(url)
    if receipt["hash"].lower()!=tx or receipt["status"]!="ok" or not receipt["block_number"]:
        raise ValueError()
    page = fetch(url+"/token-transfers") if receipt["token_transfers_overflow"] else {"items":receipt["token_transfers"],"next_page_params":None}
    if page["next_page_params"] is not None:
        raise ValueError()
    seen = set()
    rows = []
    for item in page["items"]:
        if item["transaction_hash"].lower()!=tx or item["block_number"]!=receipt["block_number"]:
            raise ValueError()
        if item["token"]["address_hash"].lower()!=token:
            continue
        index = item["log_index"]
        if item["token"]["type"]!="ERC-20" or index in seen:
            raise ValueError()
        seen.add(index)
        raw = item["total"]["value"]
        if raw!="0" and not amount(raw):
            raise ValueError()
        rows.append((item["from"]["hash"].lower(),item["to"]["hash"].lower(),int(raw)))
    return {"source":url,"block":receipt["block_number"]},rows


def validate(tx,t):
    require(re.fullmatch("0x[a-f0-9]{64}",tx) and len(t)==4 and all(addr(a) for a in t[:3]) and t[1]!=t[2] and amount(t[3]))

def check(tx,t):
    record,rows = transfers(tx,t[0])
    sent = sum(n for a,b,n in rows if a==t[1] and b==t[2])
    returned = sum(n for a,b,n in rows if b==t[1] and a==t[2])
    net = sent-returned
    verdict = "EXACT" if net==int(t[3]) else "SHORT" if net<int(t[3]) else "EXCESS"
    return {**record,"sent":str(sent),"returned":str(returned),"net":str(net),"verdict":verdict}

def evaluate(subject,terms):
    try:
        result = check(subject,terms)
    except Exception:
        result = {"verdict":"INSUFFICIENT_EVIDENCE"}
    return json.dumps(result,sort_keys=True)

class TreasuryProof(gl.contract.Contract):
    records: TreeMap[str,str]

    def __init__(self):
        pass

    @gl.public.view
    def get_case(self, key: str) -> dict:
        return json.loads(self.records[key]) if key in self.records else {}

    @gl.public.write
    def verify(self, nonce: str, subject: str, terms_json: str) -> dict:
        require(re.fullmatch("[a-z0-9]{1,32}",nonce))
        require(0<len(subject)<=120)
        require(len(terms_json)<=1024)
        terms = json.loads(terms_json)
        require(isinstance(terms,list) and all(isinstance(x,str) for x in terms))
        validate(subject,terms)
        key = str(gl.message.sender_address).lower()+"-"+nonce
        if key in self.records:
            raise gl.vm.UserError("Duplicate case")
        evidence = gl.eq_principle.strict_eq(lambda: evaluate(subject,terms))
        result = {"subject":subject,"terms":terms,**json.loads(evidence)}
        self.records[key] = json.dumps(result)
        return result
