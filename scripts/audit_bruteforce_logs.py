#!/usr/bin/env python3
"""
Auditor defensivo de logs para detecção de tentativas de força bruta e password spraying.
Analisa arquivos de log simulados ou reais (ex.: auth.log, vsftpd.log, samba) e gera
um resumo de IPs suspeitos e usuários visados.
"""

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path

FAILED_PATTERNS = [
    # Padrão vsftpd: [usuario] FAIL LOGIN: Client "IP"
    re.compile(r"\[(?P<user>[\w.-]+)\]\s+FAIL LOGIN:\s+Client\s+\"(?P<ip>\d{1,3}(?:\.\d{1,3}){3})\"", re.IGNORECASE),
    # Padrão PAM / Samba / SSH com campo user=<usuario> e IP
    re.compile(r"(?:authentication failure|Failed password).*?user[=:\s]+(?P<user>[\w.-]+).*?(?P<ip>\d{1,3}(?:\.\d{1,3}){3})", re.IGNORECASE),
    # Padrão genérico com falha e IP
    re.compile(r"(?:Failed password|FAIL LOGIN|authentication failure).*?(?P<ip>\d{1,3}(?:\.\d{1,3}){3})", re.IGNORECASE),
]


def analyze_log(log_path: Path, threshold: int) -> None:
    if not log_path.exists():
        print(f"[ERRO] Arquivo não encontrado: {log_path}")
        return

    ip_failures: Counter[str] = Counter()
    ip_targeted_users: defaultdict[str, set[str]] = defaultdict(set)

    with log_path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            for pattern in FAILED_PATTERNS:
                match = pattern.search(line)
                if match:
                    ip = match.group("ip")
                    user = match.groupdict().get("user") or "desconhecido"
                    ip_failures[ip] += 1
                    ip_targeted_users[ip].add(user)
                    break

    print(f"=== Relatório de Auditoria: {log_path.name} ===")
    if not ip_failures:
        print("Nenhuma falha de autenticação suspeita encontrada.")
        return

    for ip, count in ip_failures.most_common():
        users = sorted(ip_targeted_users[ip])
        # Heurística simples: muitos usuários distintos sugere password spraying;
        # muitas falhas em poucos usuários sugere força bruta direcionada.
        if len(users) >= 4 and count >= threshold:
            classification = "POSSÍVEL PASSWORD SPRAYING"
        elif count >= threshold:
            classification = "POSSÍVEL FORÇA BRUTA"
        else:
            classification = "Abaixo do limiar"

        print(f"- IP: {ip} | Falhas: {count} | Usuários únicos: {len(users)} ({', '.join(users[:5])}) | Status: {classification}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analisa logs de autenticação em busca de força bruta e password spraying."
    )
    parser.add_argument("logfile", type=Path, help="Caminho para o arquivo de log a auditar")
    parser.add_argument(
        "--threshold",
        type=int,
        default=5,
        help="Quantidade mínima de falhas por IP para sinalizar alerta (padrão: 5)",
    )
    args = parser.parse_args()
    analyze_log(args.logfile, args.threshold)


if __name__ == "__main__":
    main()
