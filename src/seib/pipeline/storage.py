"""Silver somente-acréscimo em Parquet, com atomicidade de grupo no Windows.

Layout (ajuste ao contrato §8, justificado em docs/phase-2/03_CONTRACT_REVIEW.md):

    data/silver/<tabela>/part-<run_id>.parquet   partes imutáveis, nunca reescritas
    data/silver/_commits.jsonl                   log de commits (uma linha por execução)
    data/silver/_writer.lock                     trava de escritor único

Protocolo de commit:
1. cada parte é gravada em `*.tmp` e renomeada com `os.replace` (atômico no mesmo volume);
2. só depois uma linha JSON é acrescentada a `_commits.jsonl` (flush + fsync);
3. leitores consideram apenas partes listadas em linhas de commit válidas.
Uma queda entre (1) e (2) deixa partes órfãs, que são ignoradas: o grupo inteiro de
tabelas de uma execução entra ou não entra. Nenhuma linha é atualizada ou apagada; uma
chave primária já existente é recusada.
"""

from __future__ import annotations

import json
import os
from contextlib import contextmanager
from pathlib import Path

import polars as pl

from seib.pipeline import schemas
from seib.pipeline.ids import utcnow

COMMIT_LOG = "_commits.jsonl"
LOCK_FILE = "_writer.lock"


class StorageError(Exception):
    pass


class SilverStore:
    def __init__(self, root: Path):
        self.root = Path(root)
        self._locked = False

    # ------------------------------------------------------------------ leitura
    def commits(self) -> list[dict]:
        path = self.root / COMMIT_LOG
        if not path.is_file():
            return []
        out = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue  # linha truncada por queda: commit não ocorreu
            if isinstance(rec, dict) and isinstance(rec.get("parts"), dict):
                out.append(rec)
        return out

    def parts(self, table: str) -> list[Path]:
        paths = []
        for rec in self.commits():
            rel = rec["parts"].get(table)
            if rel:
                p = self.root / rel
                if not p.is_file():
                    raise StorageError(f"parte comprometida ausente: {p}")
                paths.append(p)
        return paths

    def read(self, table: str) -> pl.DataFrame:
        paths = self.parts(table)
        if not paths:
            return schemas.empty(table)
        df = pl.concat([pl.read_parquet(p) for p in paths], how="vertical")
        return df.select(list(schemas.SCHEMAS[table]))

    # ------------------------------------------------------------------ escrita
    @contextmanager
    def lock(self):
        self.root.mkdir(parents=True, exist_ok=True)
        path = self.root / LOCK_FILE
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError as exc:
            raise StorageError(
                f"Silver está travado por outro escritor ({path}). Se nenhum processo "
                "seib-data estiver rodando, a trava é residual de uma queda: confira e remova."
            ) from exc
        try:
            os.write(fd, f"pid={os.getpid()} at={utcnow().isoformat()}".encode())
            os.close(fd)
            self._locked = True
            yield self
        finally:
            self._locked = False
            path.unlink(missing_ok=True)

    def commit(self, run_id: str, kind: str, frames: dict[str, pl.DataFrame], summary: dict | None = None) -> dict:
        """Valida (Pandera + chaves) e grava atomicamente as partes de uma execução."""
        if not self._locked:
            raise StorageError("commit exige a trava de escritor (use `with store.lock():`)")
        frames = {t: df for t, df in frames.items() if df.height > 0}
        if not frames:
            return {"run_id": run_id, "kind": kind, "parts": {}, "counts": {}}
        for table, df in frames.items():
            if table not in schemas.SCHEMAS:
                raise StorageError(f"tabela desconhecida: {table}")
            frames[table] = schemas.validate(table, df.select(list(schemas.SCHEMAS[table])))
            keys = list(schemas.PRIMARY_KEYS[table])
            existing = self.read(table).select(keys)
            clash = frames[table].select(keys).join(existing, on=keys, how="semi")
            if clash.height:
                raise StorageError(
                    f"{table}: {clash.height} chave(s) já existem em Silver; somente acréscimo "
                    f"(ex.: {clash.row(0)})"
                )
        written: dict[str, str] = {}
        for table, df in frames.items():
            directory = self.root / table
            directory.mkdir(parents=True, exist_ok=True)
            final = directory / f"part-{run_id}.parquet"
            if final.exists():
                raise StorageError(f"parte já existe: {final}")
            tmp = directory / f".part-{run_id}.parquet.tmp"
            df.write_parquet(tmp)
            os.replace(tmp, final)
            written[table] = final.relative_to(self.root).as_posix()
        record = {
            "run_id": run_id,
            "kind": kind,
            "committed_at": utcnow().isoformat(),
            "parts": written,
            "counts": {t: df.height for t, df in frames.items()},
            "summary": summary or {},
        }
        with (self.root / COMMIT_LOG).open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return record


def write_atomic_parquet(df: pl.DataFrame, path: Path) -> None:
    """Gold é recriável: substituição atômica do arquivo inteiro."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    df.write_parquet(tmp)
    try:
        os.replace(tmp, path)
    except PermissionError as exc:  # Windows: destino aberto por outro programa
        tmp.unlink(missing_ok=True)
        raise StorageError(f"não foi possível substituir {path} (arquivo aberto?)") from exc


def write_atomic_csv(df: pl.DataFrame, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    df.write_csv(tmp)
    try:
        os.replace(tmp, path)
    except PermissionError as exc:
        tmp.unlink(missing_ok=True)
        raise StorageError(f"não foi possível substituir {path} (arquivo aberto?)") from exc
