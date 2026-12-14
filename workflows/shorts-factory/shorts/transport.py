"""Explicit, approval-bound YouTube delivery with a durable resumable upload."""
import http.client
import json
import os
from pathlib import Path
from urllib.parse import urlencode,urlsplit


API="https://www.googleapis.com"


class YouTube:
    def request(self,method,url,headers=None,body=None):
        u=urlsplit(url)
        if u.scheme!="https" or u.hostname not in ("www.googleapis.com","youtube.googleapis.com") or u.port not in (443,None):
            raise ValueError("Unexpected YouTube upload host.")
        c=http.client.HTTPSConnection(u.hostname,timeout=120)
        try:
            c.request(method,u.path+("?"+u.query if u.query else ""),body=body,
                      headers={"Authorization":"Bearer "+self.token,**(headers or {})})
            r=c.getresponse()
            raw=r.read()
            if r.status not in (200,201,308):
                raise ValueError(f"YouTube returned HTTP {r.status}. Keep the existing session and reconcile before retry.")
            return r.status,r.headers,json.loads(raw) if raw else {}
        finally: c.close()

    def channel(self):
        items=self.request("GET",API+"/youtube/v3/channels?part=id&mine=true")[2]["items"]
        if len(items)!=1: raise ValueError("Cannot identify a single authorized channel.")
        return items[0]["id"]

    def transfer(self,url,headers,body):
        code,h,obj=self.request("PUT",url,headers,body)
        if code!=308: return None,obj["id"]
        last=h.get("Range")
        return (int(last.split("-")[-1])+1 if last else 0),None

    def progress(self,url,size):
        return self.transfer(url,{"Content-Length":"0","Content-Range":f"bytes */{size}"},b"")

    def put(self,url,path,start):
        size=path.stat().st_size
        if not 0<=start<size: raise ValueError("Unexpected upload offset. Check session state.")
        with path.open("rb") as f:
            f.seek(start)
            return self.transfer(url,{"Content-Type":"video/mp4","Content-Length":str(size-start),
                "Content-Range":f"bytes {start}-{size-1}/{size}"},f)

