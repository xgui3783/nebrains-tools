import requests

def iter_paginate(url: str, *args, **kwargs):
    page = 1
    size = 50

    sess = requests.Session()

    while True:
        resp = sess.get(url, params={
            "page": str(page),
            "size": str(size)
        })
        resp.raise_for_status()
        resp_json = resp.json()
        items = resp_json["items"]
        if len(items) == 0:
            break
        yield from items
        page += 1
    