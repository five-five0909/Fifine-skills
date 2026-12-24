#!/usr/bin/env bash
# fifine-trans-criptase 安装器：Claude Code + Codex CLI（与 install.ps1 行为一致）。
# 不复制文件，只在各客户端的 skills 目录创建指向本目录的链接。
#
# 用法：
#   ./install.sh                                   # 两个客户端都装，默认用 Mistral，密钥需自己配置
#   ./install.sh --clients claude
#   ./install.sh --baseUrl https://api.mistral.ai/v1 --apiKey sk-xxx --model mistral-embed
#   ./install.sh --provider local --model Xenova/bge-small-zh-v1.5 --localDtype q8
#   ./install.sh --skip-index                      # 不在后台建初始索引
#   ./install.sh --exact-only                      # 仅关键词，不联网
set -e
skill="$(cd "$(dirname "$0")" && pwd -P)"
name="fifine-trans-criptase"

clients="claude,codex"
skip_index=""
exact_only=""
cfg_args=()

while [ $# -gt 0 ]; do
    case "$1" in
        --skip-index) skip_index=1; shift ;;
        --exact-only) exact_only=1; shift ;;
        --clients|--provider|--baseUrl|--apiKey|--model|--rerankModel|--localDtype)
            if [ $# -lt 2 ]; then echo "$1 需要一个值" >&2; exit 2; fi
            if [ "$1" = "--clients" ]; then clients="$2"; else cfg_args+=("$1" "$2"); fi
            shift 2 ;;
        # 拼错的参数不能忽略：例如 --exact-only 写错会变成联网安装
        *) echo "未知参数: $1" >&2; exit 2 ;;
    esac
done

echo "$name 安装器 —— 共享源目录: $skill"

new_skill_link() {
    local target="$1/$name" old="$1/trans"
    mkdir -p "$1"
    # 旧版把链接命名为 trans；只清理指向本目录的那个
    if [ -L "$old" ] && [ "$old" -ef "$skill" ]; then
        rm -f "$old"
        echo "  ✓ 已移除旧名称链接: $old"
    fi
    if [ "$target" -ef "$skill" ]; then
        echo "  = 已就位: $target"
        return
    fi
    if [ -L "$target" ]; then
        echo "  ⚠ $target 指向别处 ($(readlink "$target"))，改为指向当前目录"
        rm -f "$target"
    elif [ -e "$target" ]; then
        echo "  ⚠ $target 已存在且是普通目录，跳过，不覆盖"
        return
    fi
    ln -s "$skill" "$target"
    echo "  ✓ 创建链接: $target -> $skill"
}

# 1. 配置：没有自定义参数时不写文件，直接用默认配置
if [ -n "$exact_only" ]; then
    node "$skill/scripts/write-config.mjs" --provider none
else
    node "$skill/scripts/write-config.mjs" "${cfg_args[@]}"
fi

# 2. 逐客户端创建链接
IFS=',' read -ra client_list <<< "$clients"
for c in "${client_list[@]}"; do
    case "$c" in
        claude) echo ""; echo "[Claude Code]"; new_skill_link "$HOME/.claude/skills" ;;
        codex)
            echo ""; echo "[Codex CLI]"
            new_skill_link "$HOME/.codex/skills"
            new_skill_link "$HOME/.agents/skills" # 通用 agent 目录，部分客户端从这里发现 skill
            ;;
        *) echo "未知客户端: $c（支持 claude / codex）" ;;
    esac
done

# 3. 自检并按需在后台建初始索引
bootstrap_args=("$skill/scripts/bootstrap.mjs" --clients "$clients")
if [ -n "$skip_index" ]; then bootstrap_args+=(--no-index); fi
echo ""
node "${bootstrap_args[@]}"

echo ""
echo "── 安装完成 ──"
echo "  验证 : node \"$skill/scripts/doctor.mjs\""
echo "  卸载 : bash \"$skill/uninstall.sh\"（加 --purge 连索引和配置一起删）"
