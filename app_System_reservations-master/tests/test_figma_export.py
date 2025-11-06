import os
from types import SimpleNamespace

import figma_export as fe


def test_sanitize_filename_basic():
    assert fe.sanitize_filename("Hola: Mundo/Prueba") == "Hola_ Mundo_Prueba"
    assert fe.sanitize_filename("") == "node"


def test_find_nodes_by_names():
    file_json = {
        "document": {
            "id": "0:0",
            "name": "root",
            "children": [
                {"id": "1:1", "name": "Home", "children": []},
                {"id": "2:2", "name": "Login", "children": []},
            ],
        }
    }
    found = dict(fe.find_nodes_by_names(file_json, {"home", "login"}))
    assert found["1:1"] == "Home"
    assert found["2:2"] == "Login"


def test_export_images_with_mocks(tmp_path, monkeypatch):
    # Mock HTTP JSON response for /images
    def fake_http_get_json(path, params=None, token="", timeout=30):
        assert path.startswith("/images/")
        return {"images": {"1:1": "http://example/1.png", "2:2": "http://example/2.png"}}

    saved = []

    def fake_download(url, dest):
        # Simula descarga escribiendo un archivo vacío
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(b"")
        saved.append(dest)

    monkeypatch.setattr(fe, "_http_get_json", fake_http_get_json)
    monkeypatch.setattr(fe, "_download_file", fake_download)

    out_dir = tmp_path / "out"
    paths = fe.export_images(
        file_key="FAKE",
        token="X",
        node_ids=["1:1", "2:2"],
        id_to_name={"1:1": "Home", "2:2": "Login"},
        out_dir=str(out_dir),
        fmt="png",
        scale=2.0,
    )

    assert len(paths) == 2
    assert any(p.endswith("Home_1-1.png") for p in paths)
    assert any(p.endswith("Login_2-2.png") for p in paths)

