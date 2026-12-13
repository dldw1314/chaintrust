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


def validate(pair,t):
    require(re.fullmatch("[A-Z0-9]{2,15}-[A-Z0-9]{2,15}",pair) and not t)

def check(pair,t):
    url = "https://api.exchange.coinbase.com/products/"+pair
    item = fetch(url)
    if item["id"]!=pair or item["base_currency"]+"-"+item["quote_currency"]!=pair:
        raise ValueError()
    flags = ["trading_disabled","cancel_only","post_only","limit_only","auction_mode"]
    if any(type(item[k])!=bool for k in flags):
        raise ValueError()
    restrictions = [k for k in flags if item[k]]
    verdict = "OFFLINE" if item["status"]!="online" else "RESTRICTED" if restrictions else "ONLINE"
    return {"source":url,"verdict":verdict,"status":item["status"],"restrictions":restrictions}

def evaluate(subject,terms):
    try:
        result = check(subject,terms)
    except Exception:
        result = {"verdict":"INSUFFICIENT_EVIDENCE"}
    return json.dumps(result,sort_keys=True)

class ListingProof(gl.contract.Contract):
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
