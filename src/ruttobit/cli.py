"""Comando `ruttobit`."""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path.cwd()


def main() -> None:
    p = argparse.ArgumentParser(prog="ruttobit")
    sub = p.add_subparsers(required=True)

    ig = sub.add_parser("ingest", help="da uno o più file su Drive (uno per capitolo): scarica, unisce e trascrive, "
                                       "prepara videos/corso/video (nome: corso/video)")
    ig.add_argument("slug"); ig.add_argument("links", nargs="+", help="link o ID Drive, in ordine")
    ig.set_defaults(fn=lambda a: print(__import__("ruttobit.ingest", fromlist=["ingest"]).ingest(
        a.slug, " ".join(a.links), ROOT)))

    fe = sub.add_parser("fetch", help="scarica da Drive i file di video.yaml (drive_video) e li unisce in 'source'")
    fe.add_argument("folder")

    def fetch(a: argparse.Namespace) -> None:
        from . import drive
        from .project import VideoConfig
        folder = Path(a.folder)
        cfg = VideoConfig.load(folder)
        if not cfg.drive_ids:
            raise SystemExit(f"{folder}/video.yaml non ha drive_video")
        print(drive.fetch(cfg.drive_ids, folder / cfg.source))
    fe.set_defaults(fn=fetch)

    dg = sub.add_parser("drive-get", help="scarica un file Drive condiviso con 'chiunque abbia il link'")
    dg.add_argument("link"); dg.add_argument("dest")

    def drive_get(a: argparse.Namespace) -> None:
        from . import drive
        print(drive.download(drive.extract_file_id(a.link), Path(a.dest)))
    dg.set_defaults(fn=drive_get)

    pr = sub.add_parser("prepare", help="trascrive il video: videos/<slug>/words.json e transcript.txt")
    pr.add_argument("folder"); pr.add_argument("--force", action="store_true", help="rifà la trascrizione")

    def prepare(a: argparse.Namespace) -> None:
        from .build import prepare_video
        print(*prepare_video(Path(a.folder), a.force), sep="\n")
    pr.set_defaults(fn=prepare)

    pl = sub.add_parser("plan", help="riepilogo di animazioni e segmenti con i loro istanti, senza render")
    pl.add_argument("folder")

    def plan(a: argparse.Namespace) -> None:
        from .build import plan_video
        print("\n".join(plan_video(Path(a.folder))))
    pl.set_defaults(fn=plan)

    b = sub.add_parser("build", help="renderizza le scene e monta in build/<slug>/")
    b.add_argument("folder"); b.add_argument("--quality", choices=["l", "m", "h", "k"], default="h")
    b.add_argument("--no-render", action="store_true", help="salta le scene Manim (usa solo le clip)")

    def build(a: argparse.Namespace) -> None:
        from .build import build_video
        print(*build_video(Path(a.folder), ROOT / "build", a.quality, render=not a.no_render), sep="\n")
    b.set_defaults(fn=build)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
