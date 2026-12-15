# Áudio Livre — edição ReVanced (experimental)

Objetivo: preservar a interface Android nativa do YouTube, com login, reprodução em segundo plano e janela flutuante, conforme os patches compatíveis disponíveis. Esta edição não usa GeckoView nem NewPipe.

## Instalação local recomendada

1. Baixe o ReVanced Manager somente em https://revanced.app/download ou https://github.com/ReVanced/revanced-manager/releases.
2. No Manager, selecione YouTube e a versão de APK recomendada pelo conjunto de patches. Use um APK original compatível.
3. Confira a seleção de patches: suporte a GmsCore (para instalação sem root e login), reprodução em segundo plano, anúncios e reprodução de vídeo, conforme disponibilidade. Se houver opção de nome do aplicativo, use Áudio Livre.
4. Aplique os patches e instale o resultado no aparelho. Instale o GmsCore oficial quando solicitado: https://github.com/ReVanced/GmsCore/releases.
5. Teste login, reprodução, Shorts, comentários, tela desligada e Picture-in-Picture. Permita PiP nas configurações do Android.

## Compilação local opcional por CLI

O script `scripts/patch-local.sh` usa a CLI 6.0.0 com hash fixado. Exige APK original, conjunto RVP compatível e seus arquivos de assinatura, chave pública e atestação de procedência GitHub. Não desativa verificações nem força versões incompatíveis. A origem atual do conjunto oficial de patches pode não fornecer esse formato de atestação; nesse caso, utilize o Manager oficial.

```sh
bash scripts/patch-local.sh youtube.apk patches.rvp patches.asc public-key.asc attestation.json owner/repo
```

O resultado local, se a compilação for bem-sucedida, fica em `dist/AudioLivre-ReVanced.apk`. Guarde a chave de assinatura local para atualizações futuras. Não publique APKs proprietários, chaves ou credenciais.

## Situação

O repositório ReVanced/revanced-patches no GitHub respondeu HTTP 451 (DMCA). Não foi possível verificar um conjunto compatível por esse canal, gerar um APK ou testar o aplicativo. A edição é uma preparação para instalação local, não uma release pronta. O nome do arquivo não garante alteração do rótulo ou pacote interno. Não é um aplicativo oficial do YouTube nem uma distribuição oficial do ReVanced.

As versões anteriores permanecem nas respectivas branches/releases até a validação de uma substituta. TV Livre é um projeto separado.
