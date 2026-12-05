#!/bin/sh
# Учебные объекты только в отдельных Linux network namespaces в Debian VM.
set -eu
state=/run/devops-academy-net08
names='da08sw da08a da08b da08c'
require_state() {
  [ -d "$state" ] && [ -f "$state/owned" ] || { echo 'Стенд не создан этим сценарием; остановка.' >&2; exit 1; }
}
case ${1:-} in
  setup)
    [ "$(uname -s)" = Linux ] && [ "$(id -u)" = 0 ] || { echo 'Требуется root внутри Debian VM.' >&2; exit 1; }
    command -v ip >/dev/null && command -v bridge >/dev/null && command -v ping >/dev/null || { echo 'Нужны ip, bridge и ping.' >&2; exit 1; }
    for ns in $names; do
      if ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then echo "Уже существует $ns; ничего не меняем." >&2; exit 1; fi
    done
    if ! mkdir -m 700 "$state"; then echo 'Уже существует каталог состояния; ничего не меняем.' >&2; exit 1; fi
    : > "$state/owned"
    echo 'При сбое: выполнить cleanup этого же сценария только в учебной VM.'
    for ns in $names; do ip netns add "$ns"; ip -n "$ns" link set lo up; done
    ip -n da08sw link add br08 type bridge vlan_filtering 1 vlan_default_pvid 0
    ip -n da08sw link set br08 up
    for host in a b c; do
      ip -n da08sw link add "p$host" type veth peer name "e$host"
      ip -n da08sw link set "e$host" netns "da08$host"
      ip -n da08sw link set "p$host" master br08
      ip -n da08sw link set "p$host" up
      ip -n "da08$host" link set "e$host" up
    done
    ip -n da08a addr add 192.0.2.11/24 dev ea
    ip -n da08b addr add 192.0.2.12/24 dev eb
    ip -n da08c addr add 192.0.2.13/24 dev ec
    ip netns exec da08sw bridge vlan add dev pa vid 10 pvid untagged
    ip netns exec da08sw bridge vlan add dev pb vid 10 pvid untagged
    ip netns exec da08sw bridge vlan add dev pc vid 20 pvid untagged
    echo 'Готово: A/B — VLAN 10, C — VLAN 20.'
    ;;
  inspect)
    require_state
    ip -n da08sw -d link show br08
    ip netns exec da08sw bridge vlan show
    for ns in da08a da08b da08c; do ip -n "$ns" -br address; done
    ;;
  break)
    require_state
    ip netns exec da08sw bridge vlan del dev pb vid 10
    ip netns exec da08sw bridge vlan add dev pb vid 20 pvid untagged
    echo 'Учебная неисправность включена: pb теперь VLAN 20.'
    ;;
  fix)
    require_state
    ip netns exec da08sw bridge vlan del dev pb vid 20
    ip netns exec da08sw bridge vlan add dev pb vid 10 pvid untagged
    echo 'pb восстановлен в VLAN 10.'
    ;;
  cleanup)
    require_state
    for ns in $names; do
      if ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then ip netns del "$ns"; fi
    done
    rm -f "$state/owned"
    rmdir "$state"
    echo 'Учебные namespaces удалены.'
    ;;
  *) echo "Использование: sudo sh $0 {setup|inspect|break|fix|cleanup}" >&2; exit 2 ;;
esac
