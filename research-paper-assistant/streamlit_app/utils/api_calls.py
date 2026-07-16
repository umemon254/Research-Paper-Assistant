import requests

API_BASE = "http://localhost:8000"


def upload_paper(file_bytes, filename):
    files = {"file": (filename, file_bytes, "application/pdf")}
    resp = requests.post(f"{API_BASE}/upload/", files=files, timeout=60)
    resp.raise_for_status()
    return resp.json()


def list_papers():
    resp = requests.get(f"{API_BASE}/papers/", timeout=30)
    resp.raise_for_status()
    return resp.json()


def get_paper_detail(paper_id):
    resp = requests.get(f"{API_BASE}/papers/{paper_id}", timeout=30)
    resp.raise_for_status()
    return resp.json()


def compare_papers(paper_ids):
    resp = requests.post(f"{API_BASE}/compare/", json={"paper_ids": paper_ids}, timeout=120)
    resp.raise_for_status()
    return resp.json()


def find_gaps(paper_ids):
    resp = requests.post(f"{API_BASE}/gaps/", json={"paper_ids": paper_ids}, timeout=120)
    resp.raise_for_status()
    return resp.json()


def export_word(paper_ids):
    resp = requests.post(f"{API_BASE}/export/word", json={"paper_ids": paper_ids}, timeout=120)
    resp.raise_for_status()
    return resp.content


def export_excel(paper_ids):
    resp = requests.post(f"{API_BASE}/export/excel", json={"paper_ids": paper_ids}, timeout=120)
    resp.raise_for_status()
    return resp.content
