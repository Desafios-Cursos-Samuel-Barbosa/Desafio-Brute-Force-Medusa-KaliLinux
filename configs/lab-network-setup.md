# Configuração de Rede do Laboratório (VirtualBox Host-Only)

Este guia detalha o isolamento da rede de laboratório no VirtualBox utilizando o modo **Host-Only (Rede Exclusiva de Hospedeiro)**, garantindo que nenhum tráfego de ataque simulado saia para a rede local real ou para a internet.

## 1. Criar/Verificar a Rede Host-Only no VirtualBox

1. Abra o **Oracle VM VirtualBox**.
2. Acesse **Arquivo > Ferramentas > Gerenciador de Rede** (ou **Host Network Manager**).
3. Crie ou selecione o adaptador `vboxnet0` (ou `VirtualBox Host-Only Ethernet Adapter` no Windows).
4. Configure o endereço IPv4 estático do adaptador do host:
   - **Endereço IPv4**: `192.168.56.1`
   - **Máscara de Sub-rede**: `255.255.255.0`
5. Na aba **Servidor DHCP**, você pode deixar desativado (para usar IPs fixos nas VMs) ou configurar o range `192.168.56.100` a `192.168.56.200`.

## 2. Configurar as Interfaces das VMs

Para ambas as VMs (**Kali Linux** e **Metasploitable 2**):
1. Clique com o botão direito na VM > **Configurações > Rede**.
2. **Adaptador 1**:
   - Marque **Habilitar Placa de Rede**.
   - **Conectado a**: `Placa exclusiva de hospedeiro (Host-Only Adapter)`.
   - **Nome**: `vboxnet0` (ou `VirtualBox Host-Only Ethernet Adapter`).
   - **Modo Promíscuo**: `Recusar` (ou `Permitir VMs` apenas se precisar capturar tráfego entre VMs).
3. Desative quaisquer outros adaptadores NAT/Bridge durante a execução dos testes ofensivos.

## 3. Endereçamento IP das VMs

| Máquina Virtual | Sistema | IP Estático | Máscara | Função |
| :--- | :--- | :--- | :--- | :--- |
| Atacante | Kali Linux | `192.168.56.101` | `255.255.255.0` | Execução do Nmap, Medusa, enum4linux e scripts |
| Alvo | Metasploitable 2 | `192.168.56.102` | `255.255.255.0` | Serviços vulneráveis (FTP, SMB, Apache + DVWA) |

### Exemplo no Kali Linux (`/etc/network/interfaces` ou `nmcli`)

Usando `nmcli` (NetworkManager):

```bash
sudo nmcli con mod "Wired connection 1" ipv4.addresses 192.168.56.101/24 ipv4.method manual
sudo nmcli con up "Wired connection 1"
```

### Exemplo no Metasploitable 2 (`/etc/network/interfaces`)

```text
auto eth0
iface eth0 inet static
    address 192.168.56.102
    netmask 255.255.255.0
    network 192.168.56.0
    broadcast 192.168.56.255
```

Reinicie a interface de rede no Metasploitable 2:

```bash
sudo /etc/init.d/networking restart
```

## 4. Teste de Conectividade

A partir do Kali Linux:

```bash
ping -c 4 192.168.56.102
```
