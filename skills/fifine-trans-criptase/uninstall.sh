#!/usr/bin/env bash
# fifine-trans-criptase 卸载器（与 uninstall.ps1 行为一致）。
# 默认只移除 skill 链接（包括旧名称 trans），保留配置与索引；--purge 会列出配置和索引路径，确认后删除。
#
# 用法：
#   ./uninstall.sh [--clients claude,codex] [--purge]
set -e
skill="$(cd "$(dirname "$0")" && pwd -P)"
name="fifine-trans-criptase"
clients="claude,codex"
purge=""

while [ $# -gt 0 ]; do
    case "$1" in
        --clients)
            if [ $# -lt 2 ]; then echo "$1 需要一个值" >&2; exit 2; fi
            clients="$2"; shift 2 ;;
        --purge) purge=1; shift ;;
        *) echo "未知参数: $1" >&2; exit 2 ;;
    esac
done

# 链接是否属于本 skill：指向本目录、目标的 SKILL.md 同名，或目标目录名是本 skill 的新旧目录名（目标可能已被删除）
is_ours() {
    [ "$1" -ef "$skill" ] && return 0
    grep -Eqs "^name: *$name *$" "$1/SKILL.md" && return 0
    case "$(basename "$(readlink "$1")")" in "$name"|trans-criptase) return 0 ;; esac
    return 1
}

remove_skill_link() {
    local target
    for target in "$1/$name" "$1/trans"; do
        if [ -L "$target" ]; then
            if is_ours "$target"; then
                rm -f "$target"
                echo "  ✓ 已移除链接: $target"
            else
                echo "  ⚠ $target 指向其他内容，跳过"
            fi
        elif [ "$target" = "$1/trans" ]; then
            : # 没有旧名称链接，无需提示
        elif [ -e "$target" ]; then
            echo "  ⚠ $target 是普通目录，不是链接，跳过，不删除"
        else
            echo "  = 不存在，跳过: $target"
        fi
    done
}

IFS=',' read -ra client_list <<< "$clients"
for c in "${client_list[@]}"; do
    case "$c" in
        claude) echo ""; echo "[Claude Code]"; remove_skill_link "$HOME/.claude/skills" ;;
        codex)
            echo ""; echo "[Codex CLI]"
            remove_skill_link "$HOME/.codex/skills"
            remove_skill_link "$HOME/.agents/skills"
            ;;
        *) echo "未知客户端: $c（支持 claude / codex）" ;;
    esac
done

echo ""
if [ -z "$purge" ]; then
    echo "配置与索引数据已保留。如需一起删除，加 --purge。"
    exit 0
fi

targets=()
for p in "$HOME/.config/fifine-skills/trans-criptase.json" "$skill/embed-config.json" "$skill/config/config.json" "$skill/index" "$skill/data"; do
    if [ -e "$p" ]; then targets+=("$p"); fi
done
if [ ${#targets[@]} -eq 0 ]; then
    echo "--purge：没有发现配置或索引数据，无需清理"
    exit 0
fi
echo "--purge：将删除以下路径（配置和索引数据）："
for t in "${targets[@]}"; do echo "  - $t"; done
read -r -p "确认删除？输入 yes 继续: " confirm || confirm=""
if [ "$confirm" = "yes" ]; then
    rm -rf "${targets[@]}"
    echo "  ✓ 已清理"
else
    echo "  已取消，未删除任何数据"
fi
