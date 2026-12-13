import json
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

A,B,C = ["0x"+s*40 for s in "abc"]
TX = "0x"+"1"*64
SHA = "c"*40
ROOT = Path(__file__).resolve().parents[1]

def contract(name,fetch):
    identity=lambda fn:fn
    gl=NS(public=NS(view=identity,write=identity),contract=NS(Contract=object),
          vm=NS(UserError=ValueError),eq_principle=NS(strict_eq=lambda f:f()),
          message=NS(sender_address=A))
    env=dict(gl=gl,TreeMap=dict)
    source=(ROOT/"contracts"/(name+".py")).read_text()
    exec(source.replace("import genlayer as gl","").replace("from genlayer.storage import TreeMap",""),env)
    env["fetch"]=fetch
    instance=env[name]()
    instance.records={}
    instance.endorsements={}
    return instance,gl.message

class Tests(unittest.TestCase):
    def setUp(self):
        self.rows=[]
        self.page=dict(items=self.rows,next_page_params=None)
        self.receipt=dict(hash=TX,status="ok",block_number=21,token_transfers=self.rows,token_transfers_overflow=False)
        self.doc=dict(sha=SHA,type="file",size=150,path="audits/a.pdf")
        self.listing=dict(id="ETH-USD",base_currency="ETH",quote_currency="USD",status="online",
                          auction_mode=False,cancel_only=False,post_only=False,limit_only=False,trading_disabled=False)
    def add(self,a,b,n):
        self.rows.append({"transaction_hash":TX,"block_number":21,"token":{"address_hash":C,"type":"ERC-20"},
                          "from":{"hash":a},"to":{"hash":b},"log_index":len(self.rows),"total":{"value":str(n)}})
    def eth(self,name,terms):
        c,_=contract(name,lambda url:self.page if url.endswith("transfers") else self.receipt)
        return c.verify("x",TX,json.dumps(terms))["verdict"]
    def test_refund(self):
        self.add(A,B,20)
        self.add(B,A,5)
        self.assertEqual(self.eth("TreasuryProof",[C,A,B,"15"]),"EXACT")
    def test_wrong_sender(self):
        self.add(B,A,20)
        self.assertEqual(self.eth("TreasuryProof",[C,A,B,"20"]),"SHORT")
    def test_double_log(self):
        self.add(A,B,1)
        self.rows*=2
        self.assertEqual(self.eth("TreasuryProof",[C,A,B,"2"]),"INSUFFICIENT_EVIDENCE")
    def test_pagination(self):
        self.receipt["token_transfers_overflow"]=True
        self.page["next_page_params"]={"index":3}
        self.assertEqual(self.eth("BurnProof",[C,A,"1"]),"INSUFFICIENT_EVIDENCE")
    def test_split_sinks(self):
        self.add(A,"0x"+"0"*40,1)
        self.add(A,"0x"+"0"*36+"dead",2)
        self.assertEqual(self.eth("BurnProof",[C,A,"3"]),"SINK_MATCH")
    def test_not_sink(self):
        self.add(A,B,1)
        self.assertEqual(self.eth("BurnProof",[C,A,"1"]),"MISMATCH")
    def test_overflow(self):
        with self.assertRaises(ValueError):
            self.eth("BurnProof",[C,A,str(2**256)])
    def test_failed_tx(self):
        self.receipt["status"]="error"
        self.assertEqual(self.eth("BurnProof",[C,A,"1"]),"INSUFFICIENT_EVIDENCE")
    def test_changed_file(self):
        c,_=contract("AuditProof",lambda url:[self.doc])
        self.assertEqual(c.verify("x","a/b",json.dumps(["a.pdf","a"*40]))["verdict"],"BLOB_CHANGED")
    def test_missing_file(self):
        c,_=contract("AuditProof",lambda url:[])
        self.assertEqual(c.verify("x","a/b",json.dumps(["a.pdf",SHA]))["verdict"],"INSUFFICIENT_EVIDENCE")
    def test_limit_only(self):
        c,_=contract("ListingProof",lambda url:self.listing)
        self.listing["limit_only"]=True
        self.assertEqual(c.verify("x","ETH-USD","[]")["verdict"],"RESTRICTED")
    def test_wrong_pair(self):
        c,_=contract("ListingProof",lambda url:self.listing)
        self.assertEqual(c.verify("x","BTC-USD","[]")["verdict"],"INSUFFICIENT_EVIDENCE")
    def test_nonce_replay(self):
        c,_=contract("ListingProof",lambda url:self.listing)
        c.verify("x","ETH-USD","[]")
        with self.assertRaises(ValueError):
            c.verify("x","ETH-USD","[]")
    def test_two_parties(self):
        c,m=contract("PartnershipProof",lambda url:self.doc)
        t=json.dumps([A,B,SHA])
        for nonce in ["x","y"]:
            self.assertEqual(c.verify(nonce,"a/b",t)["verdict"],"AWAITING_PEER")
        m.sender_address=C
        with self.assertRaises(ValueError):
            c.verify("x","a/b",t)
        m.sender_address=B
        self.assertEqual(c.verify("x","a/b",t)["peer_case"],A+"-y")
        self.assertEqual(c.get_case(A+"-y")["verdict"],"AWAITING_PEER")
    def test_different_scope(self):
        c,m=contract("PartnershipProof",lambda url:self.doc)
        t=json.dumps([A,B,SHA])
        c.verify("x","a/b",t)
        m.sender_address=B
        self.assertEqual(c.verify("x","a/c",t)["verdict"],"AWAITING_PEER")
