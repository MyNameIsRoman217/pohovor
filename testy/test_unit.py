# test_min.py
import os, importlib, pytest
from unittest.mock import patch

MODULE = os.getenv("APP_MODULE", "druhacast")
mod = importlib.import_module(MODULE)

@pytest.fixture()
def client():
    mod.app.testing = True
    with mod.app.test_client() as c:
        yield c

def test_search_missing_q_returns_400(client):
    r = client.get("/search")
    assert r.status_code == 400
    assert r.get_json() == {"error": "missing q"}

def test_search_cleans_and_shapes_results(client):
    google_items = [
        {"title":"  A  ","link":"  https://a  ","snippet":" x "},
        {"title":"",     "link":"https://b",     "snippet":"y"},
        {"title":"C",    "link":"",              "snippet":"z"},
        {"title":"D",    "link":"https://d",     "snippet":""},
    ]
    expected = [
        {"title":"A","link":"https://a","snippet":"x"},
        {"title":"D","link":"https://d","snippet":""},
    ]
    with patch.object(mod, "API_KEY", "key"), patch.object(mod, "CSE_ID", "cx"):
        with patch.object(mod, "fetch_google_items", return_value=google_items):
            r = client.get("/search?q=test&count=50")
            assert r.status_code == 200
            assert r.get_json() == {"results": expected}
            assert len(r.get_json()["results"]) <= 10  

def test_search_clamps_to_10_and_fetches_once(client):
    raw = [{"title":f"T{i}","link":f"https://x{i}","snippet":""} for i in range(1, 25)]
    with patch.object(mod, "API_KEY", "key"), patch.object(mod, "CSE_ID", "cx"):
        with patch.object(mod, "fetch_google_items", return_value=raw) as mf:
            r = client.get("/search?q=test&count=50&hl=sk")
            data = r.get_json()["results"]
            assert r.status_code == 200
            assert len(data) == 10                 
            assert data[0]["title"] == "T1"        
            mf.assert_called_once()                
