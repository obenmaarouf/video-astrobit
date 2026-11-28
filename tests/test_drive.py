from pathlib import Path

import pytest

from ruttobit.drive import extract_file_id
from ruttobit.ingest import ingest
from ruttobit.project import VideoConfig

FID = "1AbCdEfGhIjKlMnOpQrStUvWxYz_-0123"


@pytest.mark.parametrize("s", [
    f"https://drive.google.com/file/d/{FID}/view?usp=sharing",
    f"https://drive.google.com/open?id={FID}",
    f"https://drive.google.com/drive/folders/{FID}?usp=sharing",
    FID,
])
def test_extract_file_id(s):
    assert extract_file_id(s) == FID


def test_extract_file_id_non_valido():
    with pytest.raises(ValueError):
        extract_file_id("non un link!")


def test_ingest(tmp_path: Path):
    def finto_download(file_id: str, dest: Path) -> Path:
        assert file_id == FID
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"x")
        return dest

    preparati = []

    def finto_prepare(folder: Path, force: bool = False):
        preparati.append((folder.name, force))
        return folder / "words.json", folder / "transcript.txt"

    folder = ingest("corso/prova", f"https://drive.google.com/file/d/{FID}/view", tmp_path,
                    download=finto_download, prepare=finto_prepare, detect_video=lambda p: False)
    assert (folder / "raw" / "source").exists() and (folder / "scenes.py").exists()
    assert folder == tmp_path / "videos" / "corso" / "prova"
    assert preparati == [("prova", True)]
    cfg = VideoConfig.load(folder)
    assert cfg.drive_video == FID and cfg.source == "raw/source" and cfg.presenter is False
    assert cfg.animations == [] and cfg.segments == []


def test_download_con_gdown(tmp_path: Path, monkeypatch):
    import sys
    import types

    import ruttobit.drive as d

    chiamate = []

    def finto(id, output, quiet):
        chiamate.append((id, output))
        Path(output).write_bytes(b"x")
        return output

    monkeypatch.setitem(sys.modules, "gdown", types.SimpleNamespace(download=finto))
    dest = d.download(FID, tmp_path / "raw" / "v.mp4")
    assert dest.exists() and chiamate == [(FID, str(dest))]


def test_download_fallito(tmp_path: Path, monkeypatch):
    import sys
    import types

    import ruttobit.drive as d

    monkeypatch.setitem(sys.modules, "gdown", types.SimpleNamespace(download=lambda **k: None))
    with pytest.raises(SystemExit):
        d.download(FID, tmp_path / "v.mp4")


@pytest.mark.parametrize("nome", ["prova", "a/b/c", "../x", "corso/ "])
def test_ingest_nome_non_valido(nome, tmp_path: Path):
    with pytest.raises(ValueError):
        ingest(nome, FID, tmp_path, download=lambda *a: None, prepare=lambda *a, **k: None,
               detect_video=lambda p: True)


FID2 = "1ZyXwVuTsRqPoNmLkJiHgFeDcBa_-9876"


def test_extract_file_ids_piu_link():
    from ruttobit.drive import extract_file_ids
    testo = f"https://drive.google.com/file/d/{FID}/view?usp=sharing, {FID2}\n"
    assert extract_file_ids(testo) == [FID, FID2]
    assert extract_file_ids(FID) == [FID]
    with pytest.raises(ValueError):
        extract_file_ids("  ")


def test_fetch_un_solo_file_non_unisce(tmp_path: Path):
    from ruttobit.drive import fetch
    scaricati = []

    def finto(fid: str, dest: Path) -> Path:
        scaricati.append((fid, dest))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"x")
        return dest

    dest = tmp_path / "raw" / "source"
    assert fetch([FID], dest, download=finto) == dest
    assert scaricati == [(FID, dest)] and not (tmp_path / "raw" / "parts").exists()


def test_ingest_piu_capitoli(tmp_path: Path):
    chiamate = []

    def finto_fetch(ids, dest, download):
        chiamate.append(ids)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"x")
        return dest

    kw = dict(prepare=lambda f, force=False: None, detect_video=lambda p: False, fetch=finto_fetch)
    folder = ingest("corso/prova", f"{FID} https://drive.google.com/file/d/{FID2}/view", tmp_path, **kw)
    cfg = VideoConfig.load(folder)
    assert chiamate == [[FID, FID2]] and cfg.drive_ids == [FID, FID2]
    # nuovo ingest dello stesso video con un solo file: aggiorna drive_video, conserva il resto
    (folder / "video.yaml").write_text((folder / "video.yaml").read_text().replace("animations: []",
                                       "animations:\n  - {scene: A, at: 1}"))
    ingest("corso/prova", FID2, tmp_path, **kw)
    cfg = VideoConfig.load(folder)
    assert cfg.drive_video == FID2 and cfg.drive_ids == [FID2] and len(cfg.animations) == 1
