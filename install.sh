#!/usr/bin/env bash
# SEO.Beer Living SEO/GEO Skills Installer (Batch v2026.W50, SHA-256 verified)
# Usage:
#   curl -fsSL https://seo.beer/skills/install.sh | bash
#   curl -fsSL https://seo.beer/skills/install.sh | bash -s -- --lang zh --dir .claude/skills
set -euo pipefail

LANG_OPT="en"
TARGET_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --lang)
      [[ $# -ge 2 && -n "${2:-}" && "${2:-}" != --* ]] || { echo "Error: missing value for --lang (expected en or zh)" >&2; exit 64; }
      LANG_OPT="$2"
      shift 2
      ;;
    --dir)
      [[ $# -ge 2 && -n "${2:-}" && "${2:-}" != --* ]] || { echo "Error: missing value for --dir" >&2; exit 64; }
      TARGET_DIR="$2"
      shift 2
      ;;
    *)
      echo "Error: unknown argument '$1'" >&2
      exit 64
      ;;
  esac
done

case "$LANG_OPT" in
  en) PREFIX="" ;;
  zh|zh-cn|zh-CN) LANG_OPT="zh"; PREFIX="/zh" ;;
  *) echo "Error: unsupported --lang '$LANG_OPT' (expected en or zh)" >&2; exit 64 ;;
esac

if [[ -z "$TARGET_DIR" ]]; then
  if [[ -d ".claude" ]]; then
    TARGET_DIR=".claude/skills"
  elif [[ -d ".cursor" ]]; then
    TARGET_DIR=".cursor/skills"
  else
    TARGET_DIR=".agents/skills"
  fi
fi

compute_sha256() {
  local file="$1"
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$file" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$file" | awk '{print $1}'
  elif command -v openssl >/dev/null 2>&1; then
    openssl dgst -sha256 "$file" | awk '{print $NF}'
  else
    echo "Error: sha256sum, shasum, or openssl is required for integrity verification" >&2
    exit 1
  fi
}

verify_sha256() {
  local file="$1"
  local expected="$2"
  local label="$3"
  local actual
  actual="$(compute_sha256 "$file")"
  if [[ "$actual" != "$expected" ]]; then
    echo "Error: SHA-256 mismatch for ${label} (expected ${expected}, got ${actual})" >&2
    exit 1
  fi
}

expected_skill_sha256() {
  local slug="$1"
  if [[ "$LANG_OPT" == "zh" ]]; then
    case "$slug" in
      seobeer-seo) echo "58b339212eecfd4adf501bd1b9a2a932f1cd6cf51fcf7310bb8e16615c1af4f3" ;;
      technical-seo-live) echo "d6b34c51a4ac3d9fb03e396160b5facbdbe184f252c9292a539b8ef8114451cd" ;;
      geo-ai-search) echo "db58259656f8e3d53f057f2fc410eb8aa6251435e2853fbd0c2777da89318406" ;;
      ai-crawlers-policy) echo "59ecf52b7111a33df32a1c767cae8454923b4a00c18b01f55fe837373cb5d0a5" ;;
      search-api-playbook) echo "8315ae1a8a15657b84fe46663bc36b1b552b3ee87fcc63637a8e7886d1fdda4a" ;;
      *) return 1 ;;
    esac
  else
    case "$slug" in
      seobeer-seo) echo "27214a0293fd1b1a5704c0d359f0fafd2d568078d755b6f30b1614d16f17752a" ;;
      technical-seo-live) echo "69e63c4d979c7b752c9dc1d76180374fac32cb38106d2be05597fde028c53872" ;;
      geo-ai-search) echo "73c25945458629fb7df71b58ae8d1a6bdffb8fb8b14cdb3b2589d83e8e2110b4" ;;
      ai-crawlers-policy) echo "0b228c25d628f3aafa3585e5b285ed54254e396323bfd67e602acd23871e6d0f" ;;
      search-api-playbook) echo "8b20e16526070f12a6268239cbd5edc8ed7ff821d47f77a251daf79506ccd174" ;;
      *) return 1 ;;
    esac
  fi
}

expected_ref_sha256() {
  case "$1" in
    algo-updates-and-gsc-telemetry.md) echo "b046d0eea4ad1c66cb111d1638086c1b282bef9c2d180a1287893692853ecb04" ;;
    crawlers-waf-and-agentic.md) echo "1c81f4c468377c9e4eb609bffecbbb303df8fddc94e14838cfb221304df3a907" ;;
    launch-and-pseo-guardrails.md) echo "4d8c1423353bbf3ded6218d8a70dddaf07ea2736124602a30c78410918d10657" ;;
    technical-schema-and-feeds.md) echo "ff7c8986bc3e69f5c131f7b664bc414eb025588fc600a82faa6363fc486e01c1" ;;
    *) return 1 ;;
  esac
}

expected_script_sha256() {
  case "$1" in
    seo_preflight.py) echo "c631ae66e6504c9f71a31e190f053d54536c870d57bad02624def41d128ee6f1" ;;
    *) return 1 ;;
  esac
}

STAGE_DIR="$(mktemp -d)"
trap 'rm -rf -- "$STAGE_DIR"' EXIT

echo "Brewing SEO.Beer Living Skills (batch v2026.W50, lang=${LANG_OPT}) into ${TARGET_DIR}..."
for slug in seobeer-seo technical-seo-live geo-ai-search ai-crawlers-policy search-api-playbook; do
  mkdir -p "${STAGE_DIR}/${slug}"
  curl -fsSL "https://seo.beer${PREFIX}/skills/${slug}/SKILL.md" -o "${STAGE_DIR}/${slug}/SKILL.md"
  verify_sha256 "${STAGE_DIR}/${slug}/SKILL.md" "$(expected_skill_sha256 "$slug")" "${slug}/SKILL.md"
done

mkdir -p "${STAGE_DIR}/seobeer-seo/references" "${STAGE_DIR}/seobeer-seo/scripts"
for ref in algo-updates-and-gsc-telemetry.md crawlers-waf-and-agentic.md launch-and-pseo-guardrails.md technical-schema-and-feeds.md; do
  curl -fsSL "https://seo.beer/skills/seobeer-seo/references/${ref}" -o "${STAGE_DIR}/seobeer-seo/references/${ref}"
  verify_sha256 "${STAGE_DIR}/seobeer-seo/references/${ref}" "$(expected_ref_sha256 "$ref")" "seobeer-seo/references/${ref}"
done
for sc in seo_preflight.py; do
  curl -fsSL "https://seo.beer/skills/seobeer-seo/scripts/${sc}" -o "${STAGE_DIR}/seobeer-seo/scripts/${sc}"
  verify_sha256 "${STAGE_DIR}/seobeer-seo/scripts/${sc}" "$(expected_script_sha256 "$sc")" "seobeer-seo/scripts/${sc}"
  chmod +x "${STAGE_DIR}/seobeer-seo/scripts/${sc}"
done

for slug in seobeer-seo technical-seo-live geo-ai-search ai-crawlers-policy search-api-playbook; do
  mkdir -p "${TARGET_DIR}/${slug}"
  mv "${STAGE_DIR}/${slug}/SKILL.md" "${TARGET_DIR}/${slug}/SKILL.md"
  echo "  ✓ ${TARGET_DIR}/${slug}/SKILL.md (SHA-256 verified)"
done
mkdir -p "${TARGET_DIR}/seobeer-seo/references" "${TARGET_DIR}/seobeer-seo/scripts"
for ref in algo-updates-and-gsc-telemetry.md crawlers-waf-and-agentic.md launch-and-pseo-guardrails.md technical-schema-and-feeds.md; do
  mv "${STAGE_DIR}/seobeer-seo/references/${ref}" "${TARGET_DIR}/seobeer-seo/references/${ref}"
  echo "  ✓ ${TARGET_DIR}/seobeer-seo/references/${ref} (SHA-256 verified)"
done
for sc in seo_preflight.py; do
  mv "${STAGE_DIR}/seobeer-seo/scripts/${sc}" "${TARGET_DIR}/seobeer-seo/scripts/${sc}"
  echo "  ✓ ${TARGET_DIR}/seobeer-seo/scripts/${sc} (SHA-256 verified)"
done

echo ""
echo "Done! Connect the companion Diagnostic MCP server at:"
echo "  https://seo.beer/api/mcp"
echo "Or install via CLI: npx skills add yeagoo/seo-beer-skills"
