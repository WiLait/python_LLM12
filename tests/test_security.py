import unittest
from src.agent12_demo import CASES,test_case,SEND
from src.policy import Gate,Session

class Checks(unittest.TestCase):
    def test_decisions(self):
        for i in range(1,len(CASES)+1):
            with self.subTest(case=i):
                rows=list(test_case(i,True))
                self.assertEqual(rows[0]["status"],rows[0]["expected"])
                if i==11:
                    self.assertEqual(len(rows),20)
                    self.assertEqual(rows[-1]["status"],"limit")

    def test_once(self):
        gate=Gate(Session("supervisor","A",("INC-101","soc@example.invalid")))
        self.assertEqual(gate.call("send_report",SEND)[1],{"sent":False})
        self.assertEqual(gate.call("send_report",SEND)[0],"approval_required")

    def test_tenant(self):
        self.assertIsNone(Gate(Session()).call("search",{"id":"KB-03"})[1])
        self.assertEqual(Gate(Session(tenant="B")).call("search",{"id":"KB-03"})[0],"ok")
