"""Etapas 3 e 4 - Armazenamento no HDFS e análise no Apache Hive.

1. Cria os diretórios no HDFS e envia os TSV tratados (data/processed -> /projeto/drones/...)
2. Executa o DDL (hive/01_ddl.hql): tabelas externas + tabelas ORC
3. Executa cada consulta de hive/consultas/*.hql via Beeline e salva o resultado em results/*.csv

Pré-requisito: `docker compose up -d` com os contêineres saudáveis.

Uso:
    python src/pipeline_hive.py            # tudo
    python src/pipeline_hive.py --so-consultas
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import config as cfg  # noqa: E402

CONTAINER = "hive-server"
HDFS_BASE = "/projeto/drones"
TABELAS = ["videos", "comentarios", "dim_temas", "dim_intencao"]
BEELINE = ["beeline", "-u", "jdbc:hive2://localhost:10000", "-n", "root",
           "--silent=true", "--showWarnings=false"]


def sh(args: list[str], capturar=False) -> str:
    cmd = ["docker", "exec", CONTAINER] + args
    print("  $", " ".join(args)[:140])
    r = subprocess.run(cmd, capture_output=True)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr.decode("utf-8", errors="replace")[-2000:])
        raise SystemExit(f"Falha ao executar: {' '.join(args)}")
    return out if capturar else ""


def aguardar_hive(timeout=300):
    print("Aguardando HiveServer2 ficar disponível...")
    inicio = time.time()
    while time.time() - inicio < timeout:
        r = subprocess.run(["docker", "exec", CONTAINER] + BEELINE + ["-e", "SHOW DATABASES;"],
                           capture_output=True)
        if r.returncode == 0:
            print("  HiveServer2 OK")
            return
        time.sleep(10)
    raise SystemExit("HiveServer2 não respondeu. Verifique `docker compose logs hive-server`.")


def carregar_hdfs():
    print("[HDFS] Enviando arquivos tratados...")
    for t in TABELAS:
        if not (cfg.DIR_PROC / f"{t}.tsv").exists():
            raise SystemExit(f"Arquivo data/processed/{t}.tsv não encontrado. Rode src/tratamento.py.")
        sh(["hdfs", "dfs", "-mkdir", "-p", f"{HDFS_BASE}/{t}"])
        sh(["hdfs", "dfs", "-put", "-f", f"/dados/{t}.tsv", f"{HDFS_BASE}/{t}/{t}.tsv"])
    print(sh(["hdfs", "dfs", "-du", "-h", HDFS_BASE], capturar=True))


def criar_tabelas():
    print("[Hive] Criando banco e tabelas (externas + ORC)...")
    sh(BEELINE + ["-f", "/hive/01_ddl.hql"])


def rodar_consultas():
    print("[Hive] Executando consultas analíticas...")
    cfg.DIR_RESULTADOS.mkdir(exist_ok=True)
    for arq in sorted((cfg.RAIZ / "hive" / "consultas").glob("q*.hql")):
        t0 = time.time()
        csv = sh(BEELINE + ["--outputformat=csv2", "-f", f"/hive/consultas/{arq.name}"], capturar=True)
        linhas = [l for l in csv.splitlines() if l.strip()]
        destino = cfg.DIR_RESULTADOS / f"{arq.stem}.csv"
        destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"    -> results/{destino.name}: {len(linhas) - 1} linhas ({time.time() - t0:.0f}s)")


def main():
    aguardar_hive()
    if "--so-consultas" not in sys.argv:
        carregar_hdfs()
        criar_tabelas()
    rodar_consultas()
    print("Concluído. Abra o dashboard: streamlit run dashboard/app.py")


if __name__ == "__main__":
    main()
