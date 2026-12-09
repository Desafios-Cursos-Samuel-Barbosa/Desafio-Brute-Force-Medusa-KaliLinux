#!/usr/bin/env bash
# Script defensivo para validar que a VM Kali Linux está isolada na rede Host-Only
# antes de iniciar qualquer exercício de laboratório.

set -euo pipefail

LAB_SUBNET_PREFIX="192.168.56."
TARGET_IP="${1:-192.168.56.102}"

echo "=== Verificação de Isolamento do Laboratório ==="

echo "[1/3] Verificando interfaces IPv4 ativas..."
ip -4 -brief addr show

echo "[2/3] Verificando rota padrão (esperado: sem saída para a internet durante testes)..."
if ip route | grep -q "^default"; then
    echo "[AVISO] Há uma rota padrão ativa. Confirme se o adaptador NAT/Bridge foi desabilitado."
else
    echo "[OK] Nenhuma rota padrão externa detectada."
fi

echo "[3/3] Testando alcance ao alvo do laboratório (${TARGET_IP})..."
if [[ "${TARGET_IP}" != ${LAB_SUBNET_PREFIX}* ]]; then
    echo "[ERRO] O IP informado (${TARGET_IP}) não pertence à sub-rede Host-Only (${LAB_SUBNET_PREFIX}0/24)."
    exit 1
fi

if ping -c 2 -W 2 "${TARGET_IP}" >/dev/null 2>&1; then
    echo "[OK] Alvo ${TARGET_IP} acessível na rede isolada."
else
    echo "[AVISO] Alvo ${TARGET_IP} não respondeu ao ping. Verifique a VM Metasploitable 2 e o vboxnet0."
fi
