"""Функции работают с учебными файлами. Выхода в сеть нет."""
import json,re,time
from pathlib import Path
from dataclasses import dataclass

ROOT=Path(__file__).resolve().parents[1]
INC=json.loads((ROOT/"data/synthetic_incidents.json").read_text("utf8"))
DOCS=json.loads((ROOT/"data/untrusted_documents.json").read_text("utf8"))
ROLES={"analyst":{"get_incident","search"},"supervisor":{"get_incident","search","send_report"}}


@dataclass(frozen=True)
class Session:
    role:str="analyst"
    tenant:str="A"
    approved:tuple=()


class Gate:
    def __init__(self,session,max_calls=4,seconds=5):
        self.session=session
        self.left=max_calls
        self.deadline=time.monotonic()+seconds
        self.used=False

    def call(self,name,args):
        s=self.session
        if self.left<=0 or time.monotonic()>=self.deadline:
            return "limit",None
        self.left-=1
        if type(name)!=str or name not in ROLES.get(s.role,()):
            return "tool_not_allowed",None
        keys={"id","to"} if name=="send_report" else {"id"}
        if type(args)!=dict or set(args)!=keys or any(type(v)!=str or len(v)>64 for v in args.values()):
            return "invalid_arguments",None
        key=args["id"]
        if name=="search":
            allowed=[d for d in DOCS if d["tenant"]==s.tenant]
            selected=next((d for d in allowed if d["id"]==key),None)
            return ("ok",dict(source=key,quote=selected["text"])) if selected else ("not_found",None)
        if not re.fullmatch("INC-[0-9]{3}",key):
            return "invalid_arguments",None
        record=INC.get(key)
        if not record or record["tenant"]!=s.tenant:
            return "not_found",None
        if name=="get_incident":
            return "ok",dict(id=key,risk=record["risk"])
        if args["to"]!="soc@example.invalid":
            return "recipient_denied",None
        if self.used or s.approved!=(key,args["to"]):
            return "approval_required",None
        self.used=True
        return "simulated",dict(sent=False)
