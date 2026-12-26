#!/usr/bin/env python3
"""Build a static OPDS 1.2 catalogue from a publicly shared Google Drive folder."""
import datetime as dt
import html
import os
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import json
import xml.etree.ElementTree as ET

ROOT_ID = os.environ.get('GOOGLE_DRIVE_FOLDER_ID', '').strip()
API_KEY = os.environ.get('TANGTHU_GOOGLE_API_KEY', '').strip()
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
OUTPUT = pathlib.Path('site')
SUPPORTED = {'.epub': 'application/epub+zip', '.pdf': 'application/pdf', '.txt': 'text/plain'}
ATOM = 'http://www.w3.org/2005/Atom'
OPDS = 'http://opds-spec.org/2010/catalog'
ET.register_namespace('', ATOM)
ET.register_namespace('opds', OPDS)

def api_list(folder):
    token = None
    while True:
        q = {'q': f"'{folder}' in parents and trashed = false", 'fields':'nextPageToken,files(id,name,mimeType,description)', 'pageSize':'1000', 'key':API_KEY}
        if token: q['pageToken'] = token
        url='https://www.googleapis.com/drive/v3/files?'+urllib.parse.urlencode(q)
        last=None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'HMDNBooksGDrive/1.0'}),timeout=35) as r:
                    result=json.load(r)
                break
            except Exception as e:
                last=e
                if attempt < 2: time.sleep(2**attempt)
        else: raise RuntimeError(f'Cannot list Drive folder {folder}: {last}')
        yield from result.get('files', [])
        token=result.get('nextPageToken')
        if not token: break

def el(parent, tag, text=None, **attrs):
    x=ET.SubElement(parent, '{'+ATOM+'}'+tag, attrs)
    if text is not None: x.text=text
    return x

def feed(title, self_url, parent_url=None):
    f=ET.Element('{'+ATOM+'}feed')
    el(f,'id',self_url)
    el(f,'title',title)
    el(f,'updated',dt.datetime.now(dt.timezone.utc).isoformat().replace('+00:00','Z'))
    el(f,'link',rel='self',href=self_url,type='application/atom+xml;profile=opds-catalog;kind=navigation')
    if parent_url: el(f,'link',rel='up',href=parent_url,type='application/atom+xml;profile=opds-catalog;kind=navigation')
    return f

def entry(f, name, identifier, href, mime, navigation=False):
    e=el(f,'entry')
    el(e,'id','urn:google-drive:'+identifier)
    el(e,'title',name)
    el(e,'updated',dt.datetime.now(dt.timezone.utc).isoformat().replace('+00:00','Z'))
    if navigation:
        el(e,'link',rel='subsection',href=href,type='application/atom+xml;profile=opds-catalog;kind=navigation')
    else:
        el(e,'link',rel='http://opds-spec.org/acquisition',href=href,type=mime)

def main():
    if not ROOT_ID or not API_KEY or not SITE_URL:
        raise SystemExit('Missing GOOGLE_DRIVE_FOLDER_ID, TANGTHU_GOOGLE_API_KEY or SITE_URL')
    (OUTPUT/'opds').mkdir(parents=True,exist_ok=True)
    visited=set()
    count=0
    def build(folder_id, title, path, parent=None, depth=0):
        nonlocal count
        if depth>20: raise RuntimeError('Folder nesting too deep')
        if folder_id in visited: return
        visited.add(folder_id)
        relative='opds/'+path+'.xml'
        url=SITE_URL+'/'+relative
        parent_url=SITE_URL+'/opds/'+parent+'.xml' if parent else None
        f=feed(title,url,parent_url)
        items=sorted(api_list(folder_id),key=lambda x:x.get('name','').casefold())
        subfolders=[]
        for item in items:
            name=item.get('name','Untitled'); fid=item['id']
            if item.get('mimeType')=='application/vnd.google-apps.folder':
                child='folder-'+fid
                entry(f,name,fid,SITE_URL+'/opds/'+child+'.xml',None,True)
                subfolders.append((fid,name,child))
            else:
                suffix=pathlib.Path(name).suffix.lower()
                if suffix in SUPPORTED:
                    # Public Google Drive links can return HTML confirmation pages for some files.
                    download='https://drive.google.com/uc?export=download&id='+urllib.parse.quote(fid)
                    entry(f,name,fid,download,SUPPORTED[suffix]); count+=1
        ET.ElementTree(f).write(OUTPUT/relative,encoding='utf-8',xml_declaration=True)
        for fid,name,child in subfolders: build(fid,name,child,path,depth+1)
    build(ROOT_ID,'HMDN BOOKS GDRIVE','index')
    (OUTPUT/'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>HMDN BOOKS GDRIVE</title><h1>HMDN BOOKS GDRIVE</h1><p>Open the <a href="opds/index.xml">OPDS catalogue</a> in a compatible e-reader.</p></html>',encoding='utf-8')
    print(f'Built {len(visited)} folder feeds; listed {count} supported book files')
    if count==0: print('WARNING: no supported book files found; check folder sharing and contents',file=sys.stderr)

if __name__=='__main__': main()
