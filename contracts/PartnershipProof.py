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


def validate(subject,t):
    require(re.fullmatch("[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+",subject) and len(t)==3)
    require(addr(t[0]) and addr(t[1]) and t[0]<t[1] and re.fullmatch("[a-f0-9]{40}",t[2]))

def check(subject,t):
    url = "https://api.github.com/repos/"+subject+"/readme"
    doc = fetch(url)
    if doc["type"]!="file" or not doc["size"]:
        raise ValueError()
    return {"source":url,"verdict":"DOCUMENT_MATCH" if doc["sha"]==t[2] else "DOCUMENT_CHANGED"}

def evaluate(subject,terms):
    try:
        result = check(subject,terms)
    except Exception:
        result = {"verdict":"INSUFFICIENT_EVIDENCE"}
    return json.dumps(result,sort_keys=True)

class PartnershipProof(gl.contract.Contract):
    endorsements: TreeMap[str,str]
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
        sender = str(gl.message.sender_address).lower()
        require(sender in terms[:2])
        if result["verdict"]=="DOCUMENT_MATCH":
            scope = json.dumps([subject,terms])
            other = terms[1] if sender==terms[0] else terms[0]
            self.endorsements[scope+sender] = key
            if scope+other in self.endorsements:
                result["peer_case"] = self.endorsements[scope+other]
                result["verdict"] = "BOTH_ATTESTED"
            else:
                result["verdict"] = "AWAITING_PEER"
        self.records[key] = json.dumps(result)
        return result
