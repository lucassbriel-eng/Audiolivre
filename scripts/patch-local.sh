#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 6 ]]; then
  echo "Uso: bash $0 youtube.apk patches.rvp patches.asc public-key.asc attestation.json owner/repo" >&2
  exit 2
fi
apk="$1"; patches="$2"; signature="$3"; key="$4"; attestation="$5"; repository="$6"
for f in "$apk" "$patches" "$signature" "$key" "$attestation"; do
  [[ -s "$f" ]] || { echo "Arquivo ausente: $f" >&2; exit 2; }
done
[[ "$repository" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || exit 2
for cmd in java curl sha256sum apksigner; do
  command -v "$cmd" >/dev/null || { echo "Instale $cmd antes de continuar." >&2; exit 2; }
done
mkdir -p .tools dist
cli=".tools/revanced-cli-6.0.0-all.jar"
if [[ ! -f "$cli" ]]; then
  curl --fail --location --retry 3 'https://github.com/ReVanced/revanced-cli/releases/download/v6.0.0/revanced-cli-6.0.0-all.jar' -o "$cli.tmp"
  mv "$cli.tmp" "$cli"
fi
echo "c25549bc17d59d2eb94fa5f86e60e9b77a02772ca88f7050f8f1276f923a9958  $cli" | sha256sum -c -
args=(-p "$patches" -s "$signature" -k "$key" -a "$attestation" -r "$repository")
java -jar "$cli" list-patches "${args[@]}" --filter-package-name com.google.android.youtube --packages --versions --options
echo "Confira a lista e a compatibilidade antes de prosseguir."
read -r -p "Aplicar seleção padrão de patches compatíveis? [s/N] " answer
[[ "$answer" == s || "$answer" == S ]] || exit 0
output="dist/AudioLivre-ReVanced.apk"
[[ ! -e "$output" ]] || { echo "Mova o APK anterior antes de gerar outro." >&2; exit 2; }
java -jar "$cli" patch "$apk" "${args[@]}" -o "$output" --keystore dist/audiolivre.keystore 2>&1 | tee dist/patch.log
if grep -Eiq 'SEVERE:| failed:|incompatible with com.google.android.youtube' dist/patch.log; then
  rm -f "$output"
  echo "Falha ou incompatibilidade; confira dist/patch.log." >&2
  exit 1
fi
test -s "$output"
apksigner verify --verbose "$output"
sha256sum "$output"
echo "APK local gerado; testes em aparelho ainda são necessários."
