"""Verify or deploy the aquarium package using the device's existing HTTP APIs.

Only the explicit runtime manifest is uploaded. User settings/logs and other
apps are untouched. Downloads backups before replacing changed files.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request,urlopen

from build_package import ROOT,REQUIRED


class Device:
    def __init__(self,host):
        self.base='http://'+host.removeprefix('http://').rstrip('/')

    def request(self,path,method='GET',data=None):
        with urlopen(Request(self.base+path,data=data,method=method,
                             headers={'Content-Type':'application/octet-stream'}),timeout=30) as response:
            return response.read()

    def api(self,path):
        return json.loads(self.request(path,'POST',b''))

    def read(self,name):
        return self.request('/api/system/fs/file?'+urlencode({'path':'/sd/apps/aquarium/'+name}))

    def upload(self,name,data):
        assert name in REQUIRED
        result=json.loads(self.request('/api/system/fs/upload?'+urlencode({'path':'/sd/apps/aquarium/'+name}),'PUT',data))
        assert result.get('ok'),result
        assert self.read(name)==data,'Device readback mismatch: '+name

    def verify(self):
        manifest=json.loads((ROOT / 'dist/manifest.json').read_text())
        for name in REQUIRED:
            actual=hashlib.sha256(self.read(name)).hexdigest()
            assert actual==manifest['runtime'][name]['sha256'],'Device mismatch: '+name
        print('Verified all',len(REQUIRED),'runtime files by SHA-256',flush=True)

    def restart(self):
        assert self.api('/api/system/launch?id=aquarium').get('ok')
        time.sleep(1)
        for _ in range(20):
            log=self.read('startup.log').decode()
            if 'mode=ready' in log:
                print(log,flush=True)
                return log
            if 'mode=error' in log or 'mode=static' in log:
                raise RuntimeError(log)
            time.sleep(.5)
        raise RuntimeError('Startup did not become ready: '+log)

    def deploy(self):
        manifest=json.loads((ROOT / 'dist/manifest.json').read_text())
        changes=[]
        for name in REQUIRED:
            data=(ROOT / 'package' / name).read_bytes()
            assert hashlib.sha256(data).hexdigest()==manifest['runtime'][name]['sha256'],'Rebuild package first'
            try:previous=self.read(name)
            except HTTPError as e:
                if e.code!=404:raise
                previous=None
            if previous!=data:changes.append((name,data,previous))
        backup=ROOT / 'diagnostics' / time.strftime('device-backup-%Y%m%d-%H%M%S')
        for name,_,previous in changes:
            if previous is not None:
                path=backup/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(previous)
        assert self.api('/api/system/exit').get('ok')
        time.sleep(1)
        # Assets first, entry and metadata last; application stays stopped.
        changes.sort(key=lambda item:(item[0]=='app.info',item[0]=='main.lua',item[0]))
        for name,data,_ in changes:
            self.upload(name,data)
            print('Updated and read back:',name,flush=True)
        assert self.api('/devtools/api/apps/rescan').get('ok')
        self.verify()
        log=self.restart()
        state=json.loads(self.request('/api/system/state'))
        report={'host':self.base,'current_app':state['current_app'],
                'files_verified':len(REQUIRED),'startup_log':log,'updated':[n for n,_,_ in changes]}
        (ROOT / 'diagnostics/device-deployment.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host',required=True)
    parser.add_argument('action',choices=('verify','restart','deploy'))
    args=parser.parse_args()
    getattr(Device(args.host),args.action)()
